"""Run deterministic correctness checks on text, ignoring repository configuration."""

import json, subprocess, sys
from pathlib import Path

CHECKS = "F,B,E711,E712,E713,E714,E721,E722,E731,PLE,PLW,RET,ASYNC,RUF005,RUF006,RUF008,RUF009,RUF012,RUF013,RUF015,RUF016,RUF017,RUF018,RUF019,RUF020,RUF021,RUF022,RUF023"


def diagnose(path, src, lines, strict=False):
    if not lines or not path.endswith(".py"):
        return []
    bundled = Path(sys.executable).with_name("ruff")
    result = subprocess.run(
        [
            str(bundled) if bundled.is_file() else "ruff",
            "check",
            "--isolated",
            "--no-cache",
            "--output-format=json",
            "--select",
            (
                "F621,F622,F631,F632,F634,F701,F702,F706,F707,F821,F823,B012,B015,B016,B023,B025,B030,PLE"
                if strict
                else CHECKS
            ),
            "--ignore",
            "F401,F403,F405,F841,B008,B905,E731,PLW0603,PLW2901,PLW0120",
            "--stdin-filename",
            "change.py",
            "-",
        ],
        text=True,
        input=src,
        capture_output=True,
        timeout=12,
    )
    if result.returncode not in (0, 1):
        raise RuntimeError(result.stderr[:250])
    return [
        dict(path=path, line=r["location"]["row"], rule=r["code"], note=r["message"])
        for r in json.loads(result.stdout)
        if r["location"]["row"] in lines and r["code"] != "invalid-syntax"
    ]
