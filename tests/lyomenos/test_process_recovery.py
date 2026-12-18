"""Real process loss after a tool has written its external receipt."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


WORKER = """
import os
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from lyomenos.contracts import Task
from lyomenos.drivers import LocalPlanner, SQLiteJournal
from lyomenos.runtime import Engine

def deliver(text):
    with Path('receipts').open('ab') as stream:
        stream.write(text.encode())
        stream.flush()
        os.fsync(stream.fileno())
    os._exit(71)

journal = SQLiteJournal(Path('runs.db'))
engine = Engine(journal, LocalPlanner(), {'stats': deliver})
state = engine.run(Task('fire', 'packet', 'stats'))
print(state.status)
journal.close()
"""


class ProcessRecovery(unittest.TestCase):
    def test_confirmed_effect_is_not_redispatched_on_restart(self):
        from lyomenos.bootstrap import offline

        root = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory() as work:
            args = [sys.executable, "-ISB", "-c", WORKER, str(root)]
            crashed = subprocess.run(args, cwd=work, timeout=15, capture_output=True)
            self.assertEqual(crashed.returncode, 71, crashed.stderr)
            resumed = subprocess.run(args, cwd=work, timeout=15, capture_output=True)
            self.assertEqual(resumed.returncode, 0, resumed.stderr)
            self.assertEqual(resumed.stdout.strip(), b"pending")
            self.assertEqual((Path(work) / "receipts").read_bytes(), b"packet")
            with offline(Path(work) / "runs.db") as app:
                pending = app.inspect("fire")
                app.confirm("fire", pending.revision, "verified")
                final = app.run(pending.task)
                self.assertEqual((final.status, final.calls, final.answer),
                                 ("completed", 1, "verified"))
            self.assertEqual((Path(work) / "receipts").read_bytes(), b"packet")
