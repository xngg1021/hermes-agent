"""Check Genesis CLI and SQLite handoffs in fresh processes without host imports."""
import hashlib
import json
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRACE = json.loads((HERE / "genesis-trace.json").read_bytes())


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def invoke(engine, work, db, *args, data=b"", code=0):
    result = subprocess.run([*engine, "--db", db, *args], cwd=work, input=data,
                            timeout=30, capture_output=True)
    require(result.returncode == code and not result.stderr,
            (args, result.returncode, code, result.stderr[:200]))
    return json.loads(result.stdout)


def rows(path):
    require(path.is_file(), "missing journal")
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as conn:
        require(conn.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "integrity")
        require(not conn.execute("PRAGMA foreign_key_check").fetchall(), "foreign keys")
        return [list(row) for row in conn.execute(
            "SELECT revision,kind,tool,value FROM genesis_events ORDER BY revision")]


def exchange(work, first, second):
    db = work / "handoff.db"
    key = TRACE["key"]
    result = invoke(first, work, db, "step", key, TRACE["goal"], data=TRACE["input"].encode())
    require(result["revision"] == 2 and rows(db) == TRACE["events"][:2], "partial report")
    for engine, action in ((second, "resume"), (first, "show"), (first, "resume")):
        require(invoke(engine, work, db, action, key) == TRACE["final"], action)
    require(invoke(second, work, db, "run", key, "report", data=b"changed", code=2)
            == {"error": "invalid_request"}, "identity")
    require(rows(db) == TRACE["events"], "completed report")

    db = work / "cancel.db"
    invoke(first, work, db, "step", key, "report", data=b"cancel")
    require(invoke(second, work, db, "cancel", key, "0", code=4) == {"error": "conflict"}, "stale")
    stop = invoke(second, work, db, "cancel", key, "2")
    require(stop["status"] == "cancelled" and invoke(first, work, db, "resume", key) == stop,
            "cancel must stay terminal")

    for index, mutation in enumerate(("DELETE FROM genesis_events WHERE revision=1",
                                      "UPDATE genesis_events SET tool='wrong' WHERE revision=2")):
        db = work / f"invalid-{index}.db"
        invoke(first, work, db, "step", key, "report", data=b"test")
        with closing(sqlite3.connect(db)) as conn:
            conn.execute(mutation)
            conn.commit()
        before = rows(db)
        require(invoke(second, work, db, "resume", key, code=2) == {"error": "invalid_request"},
                "bad history accepted")
        require(rows(db) == before, "recovery altered invalid history")


def interrupted_exchange(work, first, second):
    # Reject only the observation commit, after a successful tool invocation.
    db = work / "uncertain.db"
    key = "lost"
    require(invoke(first, work, db, "show", key, code=2) == {"error": "not_found"}, "bootstrap")
    with closing(sqlite3.connect(db)) as conn:
        conn.execute("CREATE TRIGGER interrupt BEFORE INSERT ON genesis_events "
                     "WHEN NEW.kind='observed' BEGIN SELECT RAISE(ABORT,'write lost'); END")
        conn.commit()
    require(invoke(first, work, db, "run", key, "stats", data=b"packet", code=5)
            == {"error": "io_error"}, "observation failure")
    request = [[1, "requested", "stats", "packet"]]
    require(rows(db) == request, "request missing before recovery")
    pending = invoke(second, work, db, "resume", key, code=3)
    require(pending == {"key": key, "status": "pending", "pending": "stats", "calls": 1,
                        "revision": 1, "answer": ""}, "uncertain operation was retried")
    require(invoke(second, work, db, "cancel", key, "1", code=2) == {"error": "invalid_request"},
            "cancelled a pending effect")
    require(invoke(second, work, db, "confirm", key, "0", data=b"wrong", code=4)
            == {"error": "conflict"}, "stale confirmation")
    require(rows(db) == request, "pending journal changed")
    with closing(sqlite3.connect(db)) as conn:
        conn.execute("DROP TRIGGER interrupt")
        conn.commit()
    ready = invoke(second, work, db, "confirm", key, "1", data=b"verified")
    require(ready["status"] == "ready" and ready["revision"] == 2, "confirmation")
    done = invoke(first, work, db, "resume", key)
    require(done["answer"] == "verified" and done["calls"] == 1 and done["status"] == "completed",
            "completion after recovery")
    require(rows(db) == request + [[2, "observed", "stats", "verified"],
                                   [3, "completed", "", "verified"]], "effect replayed")


def differential(work, engines):
    cases = [
        ("stats", 0, b"zero", 3), ("report", 1, b"short", 3),
        ("report", 2, "a\x1cb\x1fc\0 🎨\r\n".encode(), 0),
        ("sha256", 32, b"", 0), ("stats", 33, b"over", 2),
        ("stats", 4, b"\xff", 2), ("stats", 4, b"a" * (1 << 20), 0),
        ("stats", 4, b"a" * ((1 << 20) + 1), 2),
    ]
    for i, (goal, budget, data, code) in enumerate(cases):
        results = []
        for j, engine in enumerate(engines):
            db = work / f"diff-{i}-{j}.db"
            response = invoke(engine, work, db, "run", "diff", goal, "--budget", str(budget),
                              data=data, code=code)
            history = rows(db) if db.exists() else []
            if code == 2:
                require(not history and response == {"error": "invalid_request"}, "invalid payload")
            else:
                require(response["status"] == ("completed" if not code else "exhausted"), goal)
                require(len(history) == response["revision"], "revision count")
            results.append((response, history))
        require(results[0] == results[1], f"different result or history for case {i}")
    return len(cases)


def main():
    native = Path(sys.argv[1]).resolve(strict=True)
    with tempfile.TemporaryDirectory() as area:
        work = Path(area).resolve()
        archive = work / "reference.pyz"
        subprocess.run([sys.executable, "-ISB", HERE / "build_genesis.py", archive],
                       cwd=work, timeout=30, check=True, capture_output=True)
        require(hashlib.sha256(archive.read_bytes()).hexdigest() ==
                (HERE / "genesis.sha256").read_text(encoding="ascii").strip(), "reference digest")
        engines = ([sys.executable, "-ISB", archive], [native])
        for i, engine in enumerate(engines):
            place = work / str(i)
            place.mkdir()
            for special in (":memory:", "./:memory:", "file::memory:?cache=shared", "file:db?mode=memory"):
                response = invoke(engine, place, special, "step", "id", "report", data=b"x", code=5)
                require(response == {"error": "io_error"} and not list(place.iterdir()), special)
            exchange(place, engine, engines[1 - i])
            interrupted_exchange(place, engine, engines[1 - i])
        count = differential(work, engines)
        print(f"HANDOFF_OK directions={len(engines)} paired_inputs={count}")


if __name__ == "__main__":
    main()
