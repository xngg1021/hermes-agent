"""Offline Genesis CI. Run with python -ISB -X utf8 -W error verification/ci_genesis.py."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import platform
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PYTHON = [sys.executable, "-ISB", "-X", "utf8", "-W", "error"]
NOTICES = (
    "LICENSE", "LICENSE-APPLICATION.md", "LICENSE-HISTORY.md", "SOURCE-LINEAGE.md",
    "SLL-APPLICATION.json", "LICENSES/MIT-NousResearch.txt",
)


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


class SuccessfulTests(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.passed = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed.append(test.id())


def suite():
    expected = (HERE / "genesis-tests.txt").read_text(encoding="utf-8").splitlines()
    require(expected and expected == sorted(set(expected)), "empty or duplicate test inventory")
    sys.path.insert(0, str(ROOT))
    cases = unittest.defaultTestLoader.discover(str(ROOT / "tests/lyomenos"))
    result = unittest.TextTestRunner(verbosity=2, resultclass=SuccessfulTests).run(cases)
    if not isinstance(result, SuccessfulTests):
        raise RuntimeError("test runner lost its result inventory")
    require(result.wasSuccessful() and not result.skipped and not result.expectedFailures,
            "failed, skipped or quarantined tests")
    require(result.testsRun == len(expected) and sorted(result.passed) == expected,
            f"test inventory mismatch: {set(result.passed) ^ set(expected)}")
    return result.testsRun


def build(work):
    expected = (HERE / "genesis.sha256").read_text(encoding="ascii").strip()
    outputs = []
    for name in ("one.pyz", "two.pyz"):
        path = work / name
        reported = subprocess.check_output(
            [*PYTHON, HERE / "build_genesis.py", path], cwd=work, timeout=30, text=True,
        ).strip()
        data = path.read_bytes()
        require(hashlib.sha256(data).hexdigest() == reported == expected, "unexpected build digest")
        outputs.append(data)
    require(outputs[0] == outputs[1], "non-reproducible build")
    binary = work / "one.pyz"
    files = {p.relative_to(ROOT).as_posix() for p in (ROOT / "lyomenos").glob("*.py")}
    files.update(NOTICES)
    with ZipFile(binary) as archive:
        require(sorted(archive.namelist()) == sorted(files | {"__main__.py"}), "archive inventory")
        for name in files:
            require(archive.read(name) == (ROOT / name).read_bytes(), f"archive mismatch: {name}")
    print(f"Genesis archive sha256={expected}", flush=True)
    return binary


def replay(binary, work):
    case = json.loads((HERE / "genesis-trace.json").read_bytes())
    require(case["format"] == "genesis.report.v1", "unexpected trace version")
    key = case["key"]
    db = work / "example.db"

    def cli(*args, payload="", code=0, journal=db):
        p = subprocess.run([*PYTHON, binary, "--db", journal, *args], input=payload.encode(),
                           cwd=work, capture_output=True, timeout=30)
        require(p.returncode == code and not p.stderr, f"{args}: exit {p.returncode}: {p.stderr!r}")
        return json.loads(p.stdout)

    for path in (":memory:", "./:memory:", "file::memory:?cache=shared", "file:db?mode=memory"):
        response = cli("step", key, case["goal"], payload=case["input"], code=5, journal=path)
        require(response == {"error": "io_error"} and not list(work.iterdir()), "volatile journal")
    first = cli("step", key, case["goal"], payload=case["input"])
    require(first == {"key": key, "revision": 2, "calls": 1, "status": "ready",
                      "answer": "", "pending": None} and db.is_file(), "first decision")
    for command in ("resume", "show", "resume"):
        require(cli(command, key) == case["final"], f"unexpected {command} result")
    require(cli("run", key, case["goal"], payload="other", code=2) == {"error": "invalid_request"},
            "task identity changed")
    with closing(sqlite3.connect(db)) as conn:
        rows = conn.execute("SELECT revision,kind,tool,value FROM genesis_events "
                            "WHERE task_key=? ORDER BY revision", (key,))
        require([list(row) for row in rows] == case["events"], "journal trace mismatch")
        require(conn.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "SQLite integrity")
        require(not conn.execute("PRAGMA foreign_key_check").fetchall(), "SQLite foreign keys")


def main():
    version = f"{sys.version_info.major}.{sys.version_info.minor}"
    if sys.argv[1:]:
        require(sys.argv[1:] == [version, "9"], "wrong Python or matrix size")
    print(platform.system(), platform.machine(), sys.version, "SQLite", sqlite3.sqlite_version, flush=True)
    subprocess.run([*PYTHON, ROOT / "architecture/check_genesis.py"], check=True, timeout=30)
    count = suite()
    with tempfile.TemporaryDirectory() as area:
        work = Path(area) / "standalone"
        work.mkdir()
        replay(build(Path(area)), work)
    print(f"GENESIS_OK python={version} tests={count} builds=2 trace=genesis.report.v1", flush=True)


if __name__ == "__main__":
    main()
