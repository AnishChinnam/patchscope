"""Paired changed-line screening, never execute third-party code."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import quote
from review import review
import sys, json, re, difflib, ast, time


def value(path, key):
    return re.search(key + '="([^"]+)"', path.read_text())[1]


def evaluate(path, extra=None):
    try:
        repo = (
            value(path.parents[2] / "project.info", "github_url")
            .split("github.com/")[-1]
            .removesuffix(".git")
        )
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
            return
        names = re.findall(r"^--- a/(.*?\.py)$", path.read_text(errors="replace"), re.M)
        name = next(n for n in names if "test" not in n.lower())

        def fetch(k):
            rev = value(path.parent / "bug.info", k + "_commit_id")
            url = (
                "https://raw.githubusercontent.com/"
                + repo
                + "/"
                + rev
                + "/"
                + quote(name)
            )
            with urlopen(url, timeout=10) as res:
                source = res.read(900000).decode()
            ast.parse(source)
            return source

        old, new = fetch("buggy"), fetch("fixed")
        if old == new:
            return
        left = set()
        right = set()
        for tag, i, j, k, l in difflib.SequenceMatcher(
            None, old.splitlines(), new.splitlines()
        ).get_opcodes():
            if tag != "equal":
                left.update(range(i + 1, j + 1))
                right.update(range(k + 1, l + 1))
        if not left or not right:
            return

        def check(src, lines):
            r = review({name: src}, {name: lines}, False)
            if extra:
                start = time.perf_counter()
                codes = [n["rule"] for n in extra(name, src, lines)]
                return dict(
                    flags=len(r["findings"]) + len(codes),
                    codes=codes,
                    ms=round(r["elapsed_ms"] + 1000 * (time.perf_counter() - start), 2),
                )
            return dict(flags=len(r["findings"]), ms=r["elapsed_ms"])

        return dict(
            project=repo,
            bug=path.parent.name,
            path=name,
            before=check(old, left),
            after=check(new, right),
        )
    except Exception:
        if extra:
            raise
        return


if __name__ == "__main__":
    root = Path(sys.argv[1])
    paths = sorted(
        root.glob("*/bugs/*/bug_patch.txt"), key=lambda p: (int(p.parent.name), str(p))
    )
    rows = []
    with ThreadPoolExecutor(5) as pool:
        for i in range(0, len(paths), 20):
            rows.extend(filter(None, pool.map(evaluate, paths[i : i + 20])))
            print(i, len(rows), flush=True)
            Path("paired.json").write_text(json.dumps(rows, indent=2))
            if len(rows) >= 105:
                break
