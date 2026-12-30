"""Optional ranking only. Scores are not calibrated bug probabilities."""

import json, re, keyword, math
from collections import Counter
from functools import lru_cache
from pathlib import Path


@lru_cache
def load():
    return json.loads(Path(__file__).with_name("hunk_model.json").read_text())


def features(text):
    terms = re.findall(r"[a-zA-Z_]\w*|\d+|==|!=|<=|>=|[^\s\w]", text)
    seq = [t if t in keyword.kwlist or not t.isidentifier() else "NAME" for t in terms]
    return seq + [
        " ".join(seq[i : i + n]) for n in [2, 3] for i in range(len(seq) - n + 1)
    ]


def risk(text, weights=None):
    weights = weights or load()
    total = 0
    norm = 0
    for t, n in Counter(features(text)).items():
        if t in weights["terms"]:
            idf, w = weights["terms"][t]
            val = (1 + math.log(n)) * idf
            total += val * w
            norm += val**2
    return round(
        1 / (1 + math.exp(-(weights["bias"] + total / (math.sqrt(norm) or 1)))), 5
    )


def prioritize(files, changes):
    rows = []
    for name, changed in changes.items():
        if not name.endswith(".py"):
            continue
        lines = files[name].splitlines()
        prev = -1
        for i in sorted(changed):
            if i > prev + 1:
                text = "\n".join(lines[max(i - 4, 0) : i + 5])[:700]
                rows.append(dict(path=name, line=i, score=risk(text)))
            prev = i
    return sorted(rows, key=lambda x: -x["score"])[:10]
