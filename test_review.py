import unittest, tempfile, subprocess, os
from pathlib import Path
from contextlib import chdir
from bench import run
from review import compare


class ReviewTests(unittest.TestCase):
    def test_metrics(self):
        rows = run()
        for mode, expected in [("diff", 5), ("repo", 8)]:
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


class ScriptTests(unittest.TestCase):
    def test_changed(self):
        from review import review

        self.assertEqual(
            len(
                review({"a.ts": "x === NaN\nxs.forEach(async x=>x)"}, {"a.ts": {2}})[
                    "findings"
                ]
            ),
            1,
        )


class AppTest(unittest.TestCase):
    def test_duplicate(self):
        from unittest.mock import Mock
        import json
        from app import once

        with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
            repo = Mock(full_name="example/sample")
            pr = Mock(number=1)
            pr.base.sha = "a" * 40
            pr.head.sha = "b" * 40
            repo.get_pulls.return_value = [pr]
            repo.get_pull.return_value = pr
            pr.get_reviews.return_value = []
            dest = (
                Path("reports/example/sample") / f"1-{pr.base.sha}-{pr.head.sha}.json"
            )
            dest.parent.mkdir(parents=True)
            dest.write_text(
                json.dumps(dict(findings=[dict(note="test", path="x.py", line=1)]))
            )
            once(repo)
            pr.create_review.assert_not_called()
            once(repo, True)
            pr.create_review.assert_called_once()
            pr.get_reviews.return_value = [
                Mock(body=pr.create_review.call_args.kwargs["body"])
            ]
            once(repo, True)
            pr.create_review.assert_called_once()


class CorrectnessTests(unittest.TestCase):
    def test_new_rules(self):
        from review import review

        src = "def func(a=set()):\n    return 10 // 0\nlabel='%d' % 0\n"
        self.assertEqual(
            [r["line"] for r in review({"f.py": src}, {"f.py": {1, 2, 3}})["findings"]],
            [1, 2],
        )

    def test_triage(self):
        from risk import prioritize

        rows = prioritize({"f.py": "a=0\nx=1\ny=2"}, {"f.py": {1, 2}})
        self.assertEqual(len(rows), 1)
        self.assertTrue(0 <= rows[0]["score"] <= 1)

    @unittest.skipUnless(__import__("shutil").which("ruff"), "requires ruff")
    def test_external_linter(self):
        from diagnostics import diagnose

        text = "def f(path):\n    return open(other)\n"
        self.assertEqual(
            [r["rule"] for r in diagnose("a.py", text, {2}, strict=True)], ["F821"]
        )
        self.assertFalse(diagnose("a.py", text, {1}, strict=True))


class ScopeTest(unittest.TestCase):
    def test_read_only(self):
        from installation import access_request

        data = access_request("example/sample")
        self.assertEqual(data["repositories"], ["sample"])
        self.assertEqual(
            data["permissions"], {"contents": "read", "pull_requests": "read"}
        )
        with self.assertRaises(ValueError):
            access_request("**")
