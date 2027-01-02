"""Measure shared-default findings on manually labeled lines of merged fixes."""

import json
from pathlib import Path
from urllib.request import urlopen
from replay_pr import replay


def main():
    rows = []
    for case in json.loads(Path("docs/pr-labels.json").read_text()):
        repo = case["repo"]
        for path, labels in case["labels"].items():

            def read(key):
                url = f"https://raw.githubusercontent.com/{repo}/{case[key]}/{path}"
                with urlopen(url, timeout=30) as response:
                    return response.read().decode()

            findings = replay(read("base"), read("merged"), path)
            before, after = [
                {r["line"] for r in findings[phase] if r["rule"] == "Shared default"}
                for phase in ("before", "after")
            ]
            gold = set(labels)
            rows.append(
                dict(
                    pr=f"https://github.com/{repo}/pull/{case['pr']}",
                    path=path,
                    tp=sorted(before & gold),
                    fp_before=sorted(before - gold),
                    fp_after=sorted(after),
                    fn=sorted(gold - before),
                )
            )
    tp = sum(len(r["tp"]) for r in rows)
    fp = sum(len(r["fp_before"]) + len(r["fp_after"]) for r in rows)
    fn = sum(len(r["fn"]) for r in rows)
    report = dict(
        tp=tp,
        fp=fp,
        fn=fn,
        precision=tp / (tp + fp) if tp + fp else None,
        recall=tp / (tp + fn),
        files=rows,
    )
    Path("docs/pr-results.json").write_text(json.dumps(report, indent=2) + "\n")
    print(tp, fp, fn)


if __name__ == "__main__":
    main()
