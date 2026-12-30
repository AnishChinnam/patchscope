"""Mint a short-lived token for one public repository, then revoke it on exit."""

from contextlib import contextmanager
import re


def access_request(repo, post=False):
    if not re.fullmatch(r"[a-zA-Z0-9.-]+/[a-zA-Z0-9_.-]+", repo):
        raise ValueError("Expected OWNER/REPO")
    return {
        "repositories": [repo.split("/")[1]],
        "permissions": {
            "contents": "read",
            "pull_requests": "write" if post else "read",
        },
    }


@contextmanager
def scoped_client(auth, install_id, repo, post=False):
    import requests
    from github import Github, Auth

    response = requests.post(
        f"https://api.github.com/app/installations/{int(install_id)}/access_tokens",
        headers={
            "Authorization": "Bearer " + auth.create_jwt(),
            "Accept": "application/vnd.github+json",
        },
        json=access_request(repo, post),
        timeout=20,
        allow_redirects=False,
    )
    response.raise_for_status()
    token = response.json()["token"]
    headers = {"Authorization": "Bearer " + token}
    try:
        res = requests.get(
            "https://api.github.com/installation/repositories",
            headers=headers,
            timeout=15,
        )
        res.raise_for_status()
        body = res.json()
        if (
            body["total_count"] != 1
            or body["repositories"][0]["full_name"].lower() != repo.lower()
            or body["repositories"][0]["private"]
        ):
            raise ValueError("Require a single public repository")
        with Github(auth=Auth.Token(token)) as client:
            yield client
    finally:
        requests.delete(
            "https://api.github.com/installation/token", headers=headers, timeout=10
        ).raise_for_status()
