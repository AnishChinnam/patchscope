"""Replay a merged API fix using pinned public files, without executing them."""
import difflib
import json
from urllib.request import urlopen

from review import review

PATH = "apisync/__init__.py"
BASE = "6e8a7a082fb61aef2eec566c4dbd3ec994d20d2f"
MERGED = "ce9c50f855a82482c45ba720172c78baea1b9d03"


def source(ref):
    with urlopen(f"https://raw.githubusercontent.com/rv-solomasov/apisync/{ref}/{PATH}", timeout=20) as response:
        return response.read().decode()


def replay(before, after, path=PATH):
    old, new = before.splitlines(), after.splitlines()
    rows = [set(), set()]
    for tag, a, b, c, d in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if tag != "equal":
            rows[0].update(range(a + 1, b + 1))
            rows[1].update(range(c + 1, d + 1))
    return {name: review({path: text}, {path: lines})["findings"]
            for name, text, lines in zip(("before", "after"), (before, after), rows)}


if __name__ == "__main__":
    result = replay(source(BASE), source(MERGED))
    print(json.dumps(result, indent=2))
