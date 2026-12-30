import unittest, tempfile, subprocess, os
from pathlib import Path
from contextlib import chdir
from bench import run
from review import compare


class ReviewTests(unittest.TestCase):
    def test_metrics(self):
        rows = run()
        for mode, expected in [("diff", 3), ("repo", 6)]:
            flags = [r["expected"] for r in rows if r[mode]["findings"]]
            self.assertEqual((flags.count(1), flags.count(0)), (expected, 1))

    def test_git(self):
        with tempfile.TemporaryDirectory() as d, chdir(d):

            def git(*args):
                subprocess.run(
                    [
                        "git",
                        "-c",
                        "user.name=Test",
                        "-c",
                        "user.email=test@example.org",
                        *args,
                    ],
                    check=True,
                )

            git("init", "-q")
            Path("ledger.py").write_text("def charge(amount, currency): pass\n")
            p = Path("app.py")
            p.write_text(
                "from ledger import charge\ndef old(x=[]): pass\nraise Exception()\n"
            )
            git("add", ".")
            git("commit", "-qm", "base")
            p.write_text(p.read_text() + "charge(1)\n")
            git("commit", "-qam", "head")
            self.assertEqual(compare("HEAD~", "HEAD", False)["findings"], [])
            self.assertEqual(
                [n["line"] for n in compare("HEAD~", "HEAD")["findings"]], [4]
            )
