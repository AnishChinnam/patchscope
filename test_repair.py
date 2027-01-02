import unittest
from repair import propose
from replay_pr import replay


class Repair(unittest.TestCase):
    def test_behavior(self):
        # Only run this fixed, local unit-test fixture.
        src = 'def record(x, items=[]):\n    """Record x."""\n    items.append(x)\n    return items\n'
        fixed = propose(src, 1)
        scope = {}
        exec(fixed, scope)
        record = scope["record"]
        self.assertEqual(record.__doc__, "Record x.")
        self.assertEqual(record(1), [1])
        self.assertEqual(record(2), [2])
        items = []
        self.assertIs(record(3, items), items)
        report = replay(src, fixed)
        self.assertEqual(len(report["before"]), 1)
        self.assertFalse(report["after"])

    def test_abstain(self):
        for src in ("def f(x=[1]):\n    pass", "def f(x=[]): pass", "def f(x: list=[]):\n    pass"):
            with self.assertRaises(ValueError):
                propose(src, 1)
