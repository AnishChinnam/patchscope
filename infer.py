import os
from review import review


def respond(body):
    code = body["code"]
    if not isinstance(code, str) or len(code) > 8000:
        raise ValueError()
    return review(
        {
            "change.py": code,
            "ledger.py": "def charge(amount, currency): return amount, currency",
        },
        {"change.py": set(range(1, len(code.splitlines()) + 1))},
        bool(body["context"]),
        os.getenv("PATCHSCOPE_MODEL"),
    )
