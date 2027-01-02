import unittest
from architecture import audit


class Architecture(unittest.TestCase):
    def test_impact(self):
        files = {
            "pkg/a.py": "from . import b",
            "pkg/b.py": "import pkg.a",
            "client.py": "from pkg.a import main",
            "bad.py": "(",
        }
        a = audit(files, ["pkg/b.py"], {"client.py": "web", "pkg/a.py": "core"})
        self.assertEqual(a["cycles"], [["pkg/a.py", "pkg/b.py"]])
        self.assertIn("client.py", a["affected"])
        self.assertEqual(a["skipped"], ["bad.py"])
        self.assertEqual(a["crossings"], [["client.py", "pkg/a.py"]])

    def test_deleted(self):
        a = audit({"x.py": "import gone"}, ["gone.py"])
        self.assertEqual(a["affected"], ["x.py"])

    def test_deep_chain(self):
        files = {f'm{i}.py': f'import m{i+1}' for i in range(2000)}
        files['m2000.py'] = 'import m1999'
        report = audit(files, ['m2000.py'])
        self.assertEqual(len(report['affected']), 2000)
        self.assertEqual(report['cycles'], [['m1999.py', 'm2000.py']])
