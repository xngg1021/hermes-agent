import hashlib
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from lyomenos.bootstrap import offline
from lyomenos.contracts import Call, Conflict, Event, Finish, Task
from lyomenos.drivers import SQLiteJournal
from lyomenos.runtime import Engine


class Faults(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "test.db"

    def test_resume_between_tools(self):
        task = Task("turn", "hello", "report")
        with offline(self.path) as app:
            middle = app.step(task)
            self.assertEqual((middle.status, middle.calls, middle.revision), ("ready", 1, 2))
        with offline(self.path) as app:
            result = app.run(task)
            self.assertEqual(result.results[0], middle.results[0])
            self.assertEqual(result.results[1], hashlib.sha256(b"hello").hexdigest())
            self.assertEqual((result.status, result.calls, result.revision), ("completed", 2, 5))

    def test_tool_failure_blocks_redispatch_until_confirmed(self):
        task = Task("durable", "text", "stats")
        calls = []

        def uncertain(arg):
            calls.append(arg)
            raise TimeoutError("lost response")

        from lyomenos.drivers import LocalPlanner
        db = SQLiteJournal(self.path)
        try:
            with self.assertRaises(TimeoutError):
                Engine(db, LocalPlanner(), {"stats": uncertain}).run(task)
        finally:
            db.close()
        with offline(self.path) as app:
            pending = app.run(task)
            self.assertEqual(pending.status, "pending")
            self.assertEqual(pending.pending, Call("stats", "text"))
            with self.assertRaises(Conflict):
                app.confirm(task.key, pending.revision + 1, "invalid")
            with self.assertRaises(ValueError):
                app.cancel(task.key, pending.revision)
            app.confirm(task.key, pending.revision, "verified response")
            with self.assertRaises(Conflict):
                app.confirm(task.key, pending.revision, "stale")
            self.assertEqual(app.run(task).answer, "verified response")
            self.assertEqual(calls, ["text"])

    def test_cancellation_stays_terminal(self):
        task = Task("cancel", "hello", "report")
        with offline(self.path) as app:
            state = app.step(task)
            with self.assertRaises(Conflict):
                app.cancel(task.key, 0)
            app.cancel(task.key, state.revision)
        with offline(self.path) as app:
            end = app.run(task)
            self.assertEqual((end.status, end.calls), ("cancelled", 1))

    def test_revoked_and_exhausted_tools_do_not_execute(self):
        with offline(self.path) as app:
            denied = app.run(Task("deny", "no", "not_registered"))
            self.assertEqual((denied.status, denied.calls), ("denied", 0))
            limited = app.run(Task("limit", "data", "report", budget=1))
            self.assertEqual((limited.status, limited.calls), ("exhausted", 1))
            self.assertEqual(app.run(Task("zero", "", "sha256", budget=0)).calls, 0)

    def test_revisions_reject_boolean_inputs(self):
        with self.assertRaises(ValueError):
            Task("key", "", "stats", True)
        with offline(self.path) as app:
            app.step(Task("key", "", "report"))
            with self.assertRaises(ValueError):
                app.cancel("key", True)

    def test_two_writers_cannot_claim_one_revision(self):
        task = Task("race", "abc", "stats")
        left, right = SQLiteJournal(self.path), SQLiteJournal(self.path)
        self.addCleanup(left.close)
        self.addCleanup(right.close)
        left.start(task)
        right.start(task)
        event = Event("requested", task.text, "stats")
        right.append(task.key, 0, event)
        with self.assertRaises(Conflict):
            left.append(task.key, 0, event)
        self.assertEqual(left.read(task.key), (task, (event,)))

    def test_bad_history_fails_closed(self):
        task = Task("gap", "abc", "report")
        with offline(self.path) as app:
            app.step(task)
        with sqlite3.connect(self.path) as db:
            db.execute("DELETE FROM genesis_events WHERE revision=1")
        db.close()
        with offline(self.path) as app:
            with self.assertRaises(ValueError):
                app.run(task)

    def test_alternate_planner_uses_observation(self):
        class Planner:
            def propose(self, state):
                if not state.results:
                    return Call("upper", state.task.text)
                return Finish("result:" + state.results[0])

        db = SQLiteJournal(self.path)
        self.addCleanup(db.close)
        app = Engine(db, Planner(), {"upper": str.upper})
        self.assertEqual(app.run(Task("custom", "hello", "custom")).answer, "result:HELLO")
