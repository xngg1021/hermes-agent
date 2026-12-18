"""Exercise the persistence boundary with real connections and an effect counter."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from threading import Barrier, Lock
import unittest

from lyomenos.contracts import Conflict, Task
from lyomenos.drivers import LocalPlanner, SQLiteJournal
from lyomenos.runtime import Engine


class JournalContract(unittest.TestCase):
    def test_same_revision_race_dispatches_once(self):
        # Both planners must reach the same decision before either may append.
        barrier = Barrier(2, timeout=15)
        receipts = []
        lock = Lock()
        task = Task("race", "one", "stats")

        class Synchronized(LocalPlanner):
            def propose(self, state):
                proposal = super().propose(state)
                barrier.wait()
                return proposal

        def deliver(text):
            with lock:
                receipts.append(text)
            return "verified"

        def worker():
            with closing(SQLiteJournal(path)) as journal:
                engine = Engine(journal, Synchronized(), {"stats": deliver})
                try:
                    return engine.step(task).status
                except Conflict:
                    return "conflict"

        with tempfile.TemporaryDirectory() as area:
            path = Path(area) / "race.db"
            with closing(SQLiteJournal(path)) as journal:
                journal.start(task)
            with ThreadPoolExecutor(max_workers=2) as pool:
                futures = [pool.submit(worker) for _ in range(2)]
                self.assertCountEqual([f.result(timeout=25) for f in futures], ["conflict", "ready"])
            with closing(SQLiteJournal(path)) as journal:
                state = Engine(journal, LocalPlanner(), {"stats": deliver}).run(task)
                self.assertEqual((state.status, state.revision, state.answer), ("completed", 3, "verified"))
            self.assertEqual(receipts, ["one"])

    def test_volatile_paths_are_rejected_before_open(self):
        # Check the driver rather than only the CLI's exit code. Use a child
        # so even a regression that creates a literal URI cannot touch the repo.
        root = Path(__file__).resolve().parents[2]
        code = """
import sqlite3, sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, sys.argv[1])
from lyomenos.drivers import SQLiteJournal
with patch.object(sqlite3, 'connect', side_effect=AssertionError('opened database')) as connection:
    for raw in (':memory:', './:memory:', 'file::memory:?cache=shared', 'file:db?mode=memory'):
        try:
            SQLiteJournal(Path(raw))
        except sqlite3.OperationalError:
            continue
        raise AssertionError('accepted volatile journal')
    connection.assert_not_called()
print('rejected before open')
"""
        with tempfile.TemporaryDirectory() as work:
            p = subprocess.run([sys.executable, "-ISB", "-c", code, str(root)], cwd=work,
                               timeout=20, capture_output=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(p.stdout.strip(), b"rejected before open")
            self.assertEqual(list(Path(work).iterdir()), [])

    def test_illegal_history_cannot_dispatch(self):
        task = Task("invalid", "x", "stats")
        receipts = []
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "journal.db"
            with closing(SQLiteJournal(path)) as journal:
                journal.start(task)
            with closing(sqlite3.connect(path)) as db:
                db.execute("INSERT INTO genesis_events VALUES ('invalid', 1, 'observed', 'x', 'stats')")
                db.commit()

            def deliver(text: str) -> str:
                receipts.append(text)
                return "unexpected"

            with closing(SQLiteJournal(path)) as journal:
                engine = Engine(journal, LocalPlanner(), {"stats": deliver})
                with self.assertRaisesRegex(ValueError, "illegal journal transition"):
                    engine.run(task)
            self.assertEqual(receipts, [])
