import os, time
from review import review


def respond(body):
    start = time.perf_counter()
    code = body["code"]
    if not isinstance(code, str) or len(code) > 8000:
        raise ValueError()
    report = review(
        {
            "change.py": code,
            "ledger.py": "def charge(amount, currency): return amount, currency",
        },
        {"change.py": set(range(1, len(code.splitlines()) + 1))},
        bool(body["context"]),
        os.getenv("PATCHSCOPE_MODEL"),
    )

    if body.get("explain") and report["model"] and report["findings"]:
        from assistant_review import suggest

        note = report["findings"][0]
        note["suggestion"] = suggest(os.environ["PATCHSCOPE_MODEL"], code, note)
    report["elapsed_ms"] = round((time.perf_counter() - start) * 1000, 2)
    return report
