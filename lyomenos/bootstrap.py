"""Composition root. Legacy code is deliberately absent."""
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
import sqlite3

from .drivers import LocalPlanner, SQLiteJournal, digest, stats
from .interfaces import failure, parse, serve
from .runtime import Engine


@contextmanager
def offline(path: Path) -> Iterator[Engine]:
    journal = SQLiteJournal(path)
    try:
        yield Engine(journal, LocalPlanner(), {"stats": stats, "sha256": digest})
    finally:
        journal.close()


def main(argv: list[str] | None = None) -> int:
    args = parse(argv)
    try:
        with offline(args.db) as app:
            return serve(app, args)
    except (OSError, sqlite3.Error):
        return failure("io_error", 5)
