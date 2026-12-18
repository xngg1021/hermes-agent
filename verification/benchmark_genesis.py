"""ABBA comparison of two CLI packages. Timings include process launch and SQLite."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import hashlib
import json
from pathlib import Path
import platform
import sqlite3
from statistics import median
import subprocess
import sys
import tempfile
from time import perf_counter_ns

HERE = Path(__file__).resolve().parent
CASE = json.loads((HERE / "genesis-trace.json").read_bytes())


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def run(engine, db, key, show=False):
    args = ["show", key] if show else ["run", key, "report"]
    process = subprocess.run([*engine, "--db", db, *args], cwd=db.parent,
                             input=b"" if show else CASE["input"].encode(),
                             capture_output=True, timeout=30, check=True)
    check(not process.stderr, "unexpected CLI diagnostics")
    return json.loads(process.stdout)


def seed(engine, db):
    check(run(engine, db, "seed") == dict(CASE["final"], key="seed"), "seed")
    with closing(sqlite3.connect(db)) as conn:
        conn.execute("INSERT INTO genesis_tasks VALUES ('history','x','stats',32)")
        conn.executemany("INSERT INTO genesis_events VALUES ('history',?,?,?,?)", [
            (i + 1, "observed" if i % 2 else "requested", "x" * 1024, "stats")
            for i in range(64)])
        conn.execute("INSERT INTO genesis_events VALUES ('history',65,'completed','ok','')")
        conn.commit()


def measure(engine, db, workload, pool):
    keys = [f"writer{i}" for i in range(4)] if workload == "four_writers" else ["example"]
    if workload == "show65":
        keys = ["history"]
    start = perf_counter_ns()
    if len(keys) == 1:
        values = [run(engine, db, keys[0], workload == "show65")]
    else:
        values = list(pool.map(lambda key: run(engine, db, key), keys))
    elapsed = (perf_counter_ns() - start) / 1e6
    with closing(sqlite3.connect(db)) as conn:
        for key, value in zip(keys, values):
            expected = dict(CASE["final"], key=key)
            if workload == "show65":
                expected.update(answer="ok", revision=65, calls=32)
            check(value == expected, (workload, key, value))
            events = conn.execute("SELECT revision,kind,tool,value FROM genesis_events "
                                  "WHERE task_key=? ORDER BY revision", (key,)).fetchall()
            if workload == "show65":
                check(len(events) == 65, "unexpected replay size")
            else:
                check([list(row) for row in events] == CASE["events"], "wrong event stream")
    return elapsed


def main():
    native = Path(sys.argv[1]).resolve(strict=True)
    blocks = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    check(1 <= blocks <= 25, "expected 1..25 blocks")
    with tempfile.TemporaryDirectory() as area, ThreadPoolExecutor(max_workers=4) as pool:
        work = Path(area).resolve()
        ref = work / "reference.pyz"
        subprocess.run([sys.executable, "-ISB", HERE / "build_genesis.py", ref], cwd=work,
                       timeout=30, check=True, capture_output=True)
        digest = hashlib.sha256(ref.read_bytes()).hexdigest()
        check(digest == (HERE / "genesis.sha256").read_text(encoding="ascii").strip(), "reference")
        engines = {"python": [sys.executable, "-ISB", ref], "rust": [native]}
        template = work / "base.db"
        seed(engines["python"], template)
        image = template.read_bytes()
        output = {}
        for workload in ("fresh_report", "show65", "four_writers"):
            samples = {name: [] for name in engines}
            order = ["python", "rust"] + ["python", "rust", "rust", "python"] * blocks
            for number, name in enumerate(order):
                db = work / f"{workload}-{number}.db"
                if workload != "fresh_report":
                    db.write_bytes(image)
                duration = measure(engines[name], db, workload, pool)
                if number >= 2:
                    samples[name].append(duration)
            output[workload] = {k: {"median_ms": median(v), "samples_ms": v}
                                for k, v in samples.items()}
        print(json.dumps({"host": [platform.system(), platform.machine()],
                          "python": platform.python_version(), "reference_sha256": digest,
                          "native_sha256": hashlib.sha256(native.read_bytes()).hexdigest(),
                          "blocks": blocks, "measurements": output}, sort_keys=True))


if __name__ == "__main__":
    main()
