"""Local GitHub manifest handoff. Restrict installation to one repository."""

from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from urllib.request import Request, urlopen
import json, html, webbrowser, secrets, os, sys, time
from github import Auth
from installation import scoped_client

home = Path.home() / ".config" / "patchscope"


def register(account, project):
    os.umask(0o077)
    home.mkdir(parents=True, exist_ok=True, mode=0o700)
    dest = home / "installation.json"
    key = home / "app.pem"
    state = secrets.token_urlsafe(24)
    done = False

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def page(self, content):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Frame-Options", "DENY")
            self.end_headers()
            self.wfile.write(
                (
                    "<title>Patchscope setup</title><style>body{margin:12vh auto;max-width:620px;font:20px/1.6 system-ui;color:#102726;background:#ecfff5}button,a{font:inherit;color:white;background:#10372a;border:0;border-radius:12px;display:inline-block;padding:12px 18px;cursor:pointer}</style><h1>Patchscope</h1>"
                    + content
                ).encode()
            )

        def do_GET(self):
            nonlocal done
            if self.headers.get("Host") != host:
                return self.send_error(403)
            u = urlsplit(self.path)
            params = parse_qs(u.query)
            if u.path == "/start/" + state:
                if dest.exists():
                    return self.install_page()
                manifest = dict(
                    name=f"Patchscope-{secrets.token_hex(5)}",
                    url=f"https://{account.lower()}.github.io/{project}/",
                    public=False,
                    hook_attributes=dict(
                        url=f"https://{account.lower()}.github.io/{project}/events",
                        active=False,
                    ),
                    redirect_url=base + "/finish",
                    default_permissions=dict(contents="read", pull_requests="read"),
                )
                return self.page(
                    f"""<p>Register a private, read-only GitHub App on {account}. It reads source and pull requests. No code changes or comments.</p><form method="post" action="https://github.com/settings/apps/new?state={state}"><input type="hidden" name="manifest" value="{html.escape(json.dumps(manifest), quote=True)}"><button>Create on GitHub →</button></form>"""
                )
            if (
                u.path == "/finish"
                and params.get("state") == [state]
                and not dest.exists()
            ):
                code = params.get("code", [""])[0]
                if not code.isalnum():
                    return self.send_error(400)
                with urlopen(
                    Request(
                        "https://api.github.com/app-manifests/" + code + "/conversions",
                        method="POST",
                        headers={"Accept": "application/vnd.github+json"},
                    ),
                    timeout=15,
                ) as r:
                    data = json.load(r)
                if data["owner"]["login"].lower() != account.lower():
                    return self.page("Wrong GitHub account. Stop setup.")
                with key.open("x") as f:
                    f.write(data["pem"])
                dest.write_text(
                    json.dumps(
                        dict(
                            app=data["id"],
                            slug=data["slug"],
                            repo=account + "/" + project,
                        )
                    )
                )
                return self.install_page()
            if u.path == "/installed/" + state and dest.exists():
                if verify():
                    return self.page("Connected. You can close this window.")
                return self.page(
                    "Check the repository selection on GitHub. Grant access to Patchscope only and refresh."
                )
            self.send_error(404)

        def install_page(self):
            slug = json.loads(dest.read_text())["slug"]
            return self.page(
                f'<p>Select <b>Only select repositories</b>, choose <b>{account}/{project}</b>, then click Install.</p><a href="https://github.com/apps/{slug}/installations/new">Install on GitHub →</a>'
            )

    def verify():
        nonlocal done
        info = json.loads(dest.read_text())
        from github import GithubIntegration

        auth = Auth.AppAuth(info["app"], key.read_text())
        with GithubIntegration(auth=auth) as api:
            try:
                inst = api.get_repo_installation(account, project)
            except Exception:
                return False
        with scoped_client(auth, inst.id, info["repo"]) as g:
            if g.get_repo(info["repo"]).full_name.lower() != info["repo"].lower():
                return False
        info["installation"] = inst.id
        dest.write_text(json.dumps(info))
        done = True
        print("Verified installation", flush=True)
        return True

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        host = "127.0.0.1:" + str(server.server_port)
        base = "http://" + host
        if dest.exists() and verify():
            return
        webbrowser.open(base + "/start/" + state)
        server.timeout = 5
        deadline = time.monotonic() + 1200
        nextcheck = 0
        while not done and time.monotonic() < deadline:
            server.handle_request()
            if not done and dest.exists() and time.monotonic() > nextcheck:
                nextcheck = time.monotonic() + 20
                verify()


if __name__ == "__main__":
    import re

    if len(sys.argv) != 3 or not all(
        re.fullmatch("[A-Za-z0-9_.-]+", v) for v in sys.argv[1:]
    ):
        raise SystemExit("Usage: python install_app.py OWNER REPO")
    register(*sys.argv[1:])
