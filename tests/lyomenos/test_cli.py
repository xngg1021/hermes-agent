import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class CommandLine(unittest.TestCase):
    def setUp(self):
        area = tempfile.TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.work = Path(area.name)
        self.path: Path | str = self.work / "genesis.db"

    def invoke(self, *args, data="", expected=0):
        child = subprocess.run(
            [sys.executable, "-ISB", "-c",
             "import runpy,sys; sys.path.insert(0,sys.argv.pop(1)); "
             "runpy.run_module('lyomenos',run_name='__main__',alter_sys=True)",
             str(Path(__file__).resolve().parents[2]), "--db", str(self.path), *args],
            input=data.encode(), capture_output=True, timeout=15, cwd=self.work,
        )
        self.assertEqual(child.returncode, expected, child.stderr.decode())
        return json.loads(child.stdout)

    def test_volatile_journals_cannot_dispatch(self):
        for path in (":memory:", "./:memory:", "file::memory:?cache=shared",
                     "file:genesis?mode=memory&cache=shared"):
            with self.subTest(path=path):
                self.path = path
                result = self.invoke("step", "volatile", "report", data="payload", expected=5)
                self.assertEqual(result, {"error": "io_error"})
                self.assertEqual(list(self.work.iterdir()), [])

    def test_resume_from_a_different_process(self):
        text = "行星 orbit\n"
        first = self.invoke("step", "case1", "report", data=text)
        self.assertEqual((first["status"], first["calls"]), ("ready", 1))
        done = self.invoke("resume", "case1")
        self.assertEqual(done["calls"], 2)
        self.assertEqual(done["answer"].splitlines()[-1], hashlib.sha256(text.encode()).hexdigest())
        self.assertEqual(self.invoke("show", "case1"), done)
        self.assertEqual(self.invoke("resume", "case1"), done)

    def test_budget_and_bad_identity(self):
        out = self.invoke("run", "id2", "report", "--budget", "1", data="text", expected=3)
        self.assertEqual(out["status"], "exhausted")
        self.assertEqual(self.invoke("show", "absent", expected=2)["error"], "not_found")
        self.assertEqual(self.invoke("run", "id2", "stats", data="other", expected=2)["error"],
                         "invalid_request")

    def test_cancel_between_steps(self):
        first = self.invoke("step", "cancel", "report", data="payload")
        self.assertNotIn("payload", json.dumps(first))
        self.assertEqual(self.invoke("cancel", "cancel", "0", expected=4)["error"], "conflict")
        stop = self.invoke("cancel", "cancel", str(first["revision"]))
        self.assertEqual(self.invoke("resume", "cancel"), stop)
        self.assertEqual(stop["status"], "cancelled")
