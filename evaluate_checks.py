"""Compare rule sets on exactly the previously frozen pairs, never importing project files."""

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json, sys
from real_cases import evaluate, value
from diagnostics import diagnose


def run(root):
    projects = {
        value(p, "github_url").split("github.com/")[-1].removesuffix(".git"): p.parent
        for p in Path(root).glob("*/project.info")
    }

    def trial(row):
        p = projects[row["project"]] / "bugs" / row["bug"] / "bug_patch.txt"
        r = evaluate(p, lambda *a: diagnose(*a, strict=True))
        if not r or r["path"] != row["path"]:
            raise ValueError(str(p))
        return r

    with ThreadPoolExecutor(max_workers=5) as pool:
        rows = list(pool.map(trial, json.loads(Path("paired.json").read_text())))
    Path("strict_checks.json").write_text(json.dumps(rows, indent=2))
    print(
        len(rows), [sum(bool(r[k]["flags"]) for r in rows) for k in ("before", "after")]
    )


if __name__ == "__main__":
    run(sys.argv[1])
