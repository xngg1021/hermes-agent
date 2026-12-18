"""Local SQLite journal and a deterministic offline planner."""
import hashlib
from pathlib import Path
import sqlite3

from .contracts import Call, Conflict, Event, Finish, State, Task


class SQLiteJournal:
    def __init__(self, path: Path):
        # Path normalizes ./:memory: to :memory:. SQLite URI handling also
        # varies across builds; accept plain filenames only, before opening.
        filename = str(Path(path))
        if filename in (".", ":memory:") or filename.lower().startswith("file:"):
            raise sqlite3.OperationalError("a persistent journal file is required")
        self._db = sqlite3.connect(filename, isolation_level=None, timeout=5)
        try:
            self._db.execute("PRAGMA foreign_keys=ON")
            self._db.execute("PRAGMA synchronous=FULL")
            self._db.executescript("""
                CREATE TABLE IF NOT EXISTS genesis_tasks (
                    task_key TEXT PRIMARY KEY, text TEXT NOT NULL,
                    goal TEXT NOT NULL, budget INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS genesis_events (
                    task_key TEXT NOT NULL REFERENCES genesis_tasks(task_key),
                    revision INTEGER NOT NULL, kind TEXT NOT NULL,
                    value TEXT NOT NULL, tool TEXT NOT NULL,
                    PRIMARY KEY (task_key, revision)
                );
            """)
        except BaseException:
            self.close()
            raise

    def close(self) -> None:
        self._db.close()

    def start(self, task: Task) -> None:
        values = (task.key, task.text, task.goal, task.budget)
        self._db.execute(
            "INSERT INTO genesis_tasks VALUES (?, ?, ?, ?) ON CONFLICT(task_key) DO NOTHING",
            values,
        )
        if self._task(task.key) != task:
            raise ValueError("key already bound to a different task")

    def _task(self, key: str) -> Task:
        row = self._db.execute(
            "SELECT text, goal, budget FROM genesis_tasks WHERE task_key=?", (key,)
        ).fetchone()
        if row is None:
            raise KeyError(key)
        return Task(key, *row)

    def read(self, key: str) -> tuple[Task, tuple[Event, ...]]:
        task = self._task(key)
        history = []
        rows = self._db.execute(
            "SELECT revision, kind, value, tool FROM genesis_events "
            "WHERE task_key=? ORDER BY revision", (key,)
        )
        for expected, (revision, kind, value, tool) in enumerate(rows, 1):
            if revision != expected:
                raise ValueError("noncontiguous journal")
            history.append(Event(kind, value, tool))
        return task, tuple(history)

    def append(self, key: str, expected: int, event: Event) -> None:
        if type(expected) is not int or expected < 0:
            raise ValueError("invalid revision")
        # One autocommit statement owns the revision check and the durable write.
        cur = self._db.execute(
            "INSERT INTO genesis_events (task_key, revision, kind, value, tool) "
            "SELECT ?, ?, ?, ?, ? WHERE EXISTS "
            "(SELECT 1 FROM genesis_tasks WHERE task_key=?) "
            "AND (SELECT coalesce(max(revision), 0) FROM genesis_events WHERE task_key=?)=?",
            (key, expected + 1, event.kind, event.value, event.tool, key, key, expected),
        )
        if cur.rowcount != 1:
            raise Conflict("stale revision or unknown task")


class LocalPlanner:
    def propose(self, state: State) -> Call | Finish:
        recipe = ("stats", "sha256") if state.task.goal == "report" else (state.task.goal,)
        if len(state.results) < len(recipe):
            return Call(recipe[len(state.results)], state.task.text)
        return Finish("\n".join(state.results))


def stats(text: str) -> str:
    return f"characters={len(text)} words={len(text.split())} bytes={len(text.encode('utf-8'))}"


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
