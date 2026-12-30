import json, sys
from pathlib import Path
from review import review

cases = [
    ("Mutable list", "def collect(items=[]):\n    return items", 1),
    (
        "Fresh list",
        "def collect(items=None):\n    return [] if items is None else items",
        0,
    ),
    ("String identity", 'ready = status is "ready"', 1),
    ("Value comparison", 'ready = status == "ready"', 0),
    ("Hidden exception", "try:\n    load()\nexcept Exception:\n    pass", 1),
    ("Narrow handler", "try:\n    load()\nexcept KeyError:\n    pass", 0),
    ("Missing currency", "from ledger import charge\ncharge(15)", 1),
    ("Explicit currency", 'from ledger import charge\ncharge(15, "USD")', 0),
    ("Aliased call", "from ledger import charge as pay\npay(25)", 1),
    ("Excess arguments", 'from ledger import charge\ncharge(1, "EUR", 3)', 1),
    ("Keyword call", 'from ledger import charge\ncharge(1,currency="JPY")', 0),
    ("Unknown dependency", "from vendor import charge\ncharge(1)", 0),
    ("Zero divisor", "total = amount / 0", 1),
    ("Mutable constructor", "def save(cache=dict()):\n    return cache", 1),
    (
        "Deliberate suppression",
        "try:\n    optional_cleanup()\nexcept Exception:\n    pass  # approved best effort",
        0,
    ),
    ("Comparison to None", "absent = current is None", 0),
]


def run(weights=None):
    rows = []
    for name, code, expected in cases:
        files = {
            "change.py": code,
            "ledger.py": "def charge(amount, currency):\n    return amount, currency",
        }
        row = dict(name=name, code=code, expected=expected)
        for key in ["diff", "repo"]:
            row[key] = review(
                files, {"change.py": set(range(1, 10))}, key == "repo", weights
            )
        rows.append(row)
    return rows


if __name__ == "__main__":
    rows = run(sys.argv[1] if len(sys.argv) > 1 else None)
    Path("cases.json").write_text(json.dumps(rows, indent=2))
    Path("public/run.js").write_text("window.cases=" + json.dumps(rows) + ";")
    for mode in ["diff", "repo"]:
        print(
            mode,
            [
                (i, sum(bool(r[mode]["findings"]) for r in rows if r["expected"] == i))
                for i in [1, 0]
            ],
        )
