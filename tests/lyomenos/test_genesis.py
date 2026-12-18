import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


class OfflineTurn(unittest.TestCase):
    def test_turn_survives_reopen_and_is_idempotent(self):
        from lyomenos.bootstrap import offline
        from lyomenos.contracts import Task

        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "journal.db"
            task = Task("alpha", "一二 three", "stats")
            with offline(path) as app:
                first = app.run(task)
                self.assertEqual(first.status, "completed")
                self.assertEqual(first.answer, "characters=8 words=2 bytes=12")
                self.assertEqual(first.calls, 1)
            with offline(path) as app:
                self.assertEqual(app.run(task), first)
                self.assertEqual(app.inspect("alpha"), first)
                with self.assertRaises(ValueError):
                    app.run(Task("alpha", "different", "stats"))
