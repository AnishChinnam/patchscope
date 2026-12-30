"""GitHub App polling worker for one configured repository. Read-only default."""

import os, sys, json, subprocess, re, tempfile
from pathlib import Path
from review import compare


def once(repo, post=False):
    root = Path.cwd()
    for pr in repo.get_pulls(state="open"):
        head = pr.head.sha
        base = pr.base.sha
        if not all(re.fullmatch("[0-9a-f]{40}", s) for s in (head, base)):
            continue
        dest = root / "reports" / repo.full_name / f"{pr.number}-{base}-{head}.json"
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            with tempfile.TemporaryDirectory() as tmp:
                try:
                    os.chdir(tmp)
                    subprocess.run(["git", "init", "-q"], check=True)
                    subprocess.run(
                        [
                            "git",
                            "fetch",
                            "--quiet",
                            "--no-tags",
                            repo.clone_url,
                            base,
                            f"refs/pull/{pr.number}/head",
                        ],
                        check=True,
                        timeout=100,
                    )
                    report = compare(base, head, checks=True, triage=True)
                finally:
                    os.chdir(root)
            dest.write_text(json.dumps(report, indent=2))
        report = json.loads(dest.read_text())
        marker = f"<!-- patchscope-{base}-{head} -->"
        if (
            post
            and report["findings"]
            and not any(marker in (r.body or "") for r in pr.get_reviews())
        ):
            latest = repo.get_pull(pr.number)
            if (latest.head.sha, latest.base.sha) != (head, base):
                continue
            comments = [
                dict(
                    path=f["path"],
                    line=f["line"],
                    side="RIGHT",
                    body="    " + f["note"].replace("\n", " "),
                )
                for f in report["findings"][:15]
            ]
            latest.create_review(
                commit=repo.get_commit(head),
                event="COMMENT",
                body=marker + "\nPatchscope checks",
                comments=comments,
            )


if __name__ == "__main__":
    from github import Auth
    from installation import scoped_client

    config = Path.home() / ".config" / "patchscope" / "installation.json"
    if config.is_file() and "APP_ID" not in os.environ:
        info = json.loads(config.read_text())
        if "installation" not in info:
            raise SystemExit("Finish GitHub installation first.")
        os.environ.update(
            APP_ID=str(info["app"]),
            INSTALLATION_ID=str(info["installation"]),
            APP_KEY_FILE=str(config.with_name("app.pem")),
            GITHUB_REPOSITORY=info["repo"],
        )
    auth = Auth.AppAuth(
        int(os.environ["APP_ID"]), Path(os.environ["APP_KEY_FILE"]).read_text()
    )
    with scoped_client(
        auth,
        os.environ["INSTALLATION_ID"],
        os.environ["GITHUB_REPOSITORY"],
        "--post" in sys.argv,
    ) as client:
        repo = client.get_repo(os.environ["GITHUB_REPOSITORY"])
        once(repo, "--post" in sys.argv)
        print("Review scan complete for", repo.full_name)
