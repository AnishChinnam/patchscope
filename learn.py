"""Learn a changed-hunk ranking signal, with paired pre/post examples kept together."""

from pathlib import Path
from collections import Counter
import json, sys, re, math, keyword
from real_cases import value


def hunks(path):
    s = path.read_text(errors="replace")
    names = re.findall(r"^--- a/(.*?\.py)$", s, re.M)
    file = next((n for n in names if "test" not in n.lower()), None)
    if not file:
        return
    pieces = re.split(
        r"^@@.*?@@.*?$|^diff --git.*?$",
        s.split("--- a/" + file + "\n", 1)[1],
        flags=re.M,
    )
    if len(pieces) < 2:
        return

    def side(mark):
        return "\n".join(
            line[1:] for line in pieces[1].splitlines() if line.startswith((" ", mark))
        )[:700]

    a, b = side("-"), side("+")
    if a.strip() and b.strip() and a != b:
        return a, b


def train(root):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from risk import features, risk

    held = {(row["project"], row["bug"]) for row in json.load(open("paired.json"))}
    test = []
    train = []
    seen = set()
    for p in sorted(root.glob("*/bugs/*/bug_patch.txt")):
        repo = (
            value(p.parents[2] / "project.info", "github_url")
            .split("github.com/")[-1]
            .removesuffix(".git")
        )
        pair = hunks(p)
        if not pair:
            continue
        row = (repo, p.parent.name, pair)
        if row[:2] in held:
            test.append(row)
            seen.update(pair)
        else:
            train.append(row)
    train = [r for r in train if not set(r[2]) & seen]
    fit = [s for _, _, pair in train for s in pair]
    vec = TfidfVectorizer(analyzer=features, sublinear_tf=True, min_df=6)
    x = vec.fit_transform(fit)
    model = LogisticRegression(C=6, random_state=41).fit(x, [1, 0] * len(train))
    weights = dict(
        bias=float(model.intercept_[0]),
        terms={
            t: [float(i), float(w)]
            for t, i, w in zip(vec.get_feature_names_out(), vec.idf_, model.coef_[0])
        },
    )
    Path("hunk_model.json").write_text(json.dumps(weights, sort_keys=True))
    assert len(test) == len(held)
    results = [
        dict(project=repo, bug=n, before=risk(a, weights), after=risk(b, weights))
        for repo, n, (a, b) in test
    ]
    print(
        len(train),
        len(test),
        sum(x["before"] > x["after"] for x in results),
        [
            (
                threshold,
                sum(x["before"] >= threshold for x in results),
                sum(x["after"] >= threshold for x in results),
            )
            for threshold in [0.5, 0.55, 0.6, 0.65]
        ],
    )
    Path("hunk_scores.json").write_text(
        json.dumps(dict(train_pairs=len(train), results=results), indent=2)
    )


if __name__ == "__main__":
    train(Path(sys.argv[1]))
