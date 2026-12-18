"""CLI transport for the Agent port. Task payloads arrive on stdin."""
import argparse
import json
from pathlib import Path
import sys

from .contracts import Conflict, State, Task
from .ports import Agent


def parse(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="lyomenos", description="Genesis offline runtime")
    parser.add_argument("--db", type=Path, required=True, help="dedicated local journal")
    actions = parser.add_subparsers(dest="command", required=True)
    for name in ("run", "step", "resume", "show", "cancel", "confirm"):
        cmd = actions.add_parser(name)
        cmd.add_argument("key")
        if name in ("run", "step"):
            cmd.add_argument("goal", choices=("stats", "sha256", "report"))
            cmd.add_argument("--budget", type=int, default=4)
        if name in ("cancel", "confirm"):
            cmd.add_argument("revision", type=int)
    return parser.parse_args(argv)


def _input() -> str:
    raw = sys.stdin.buffer.read(1_048_577)
    if len(raw) > 1_048_576:
        raise ValueError("input too large")
    return raw.decode("utf-8")


def _dispatch(agent: Agent, args: argparse.Namespace) -> State:
    key = args.key
    if args.command in ("step", "run"):
        task = Task(key, _input(), args.goal, args.budget)
        return agent.step(task) if args.command == "step" else agent.run(task)
    if args.command == "show":
        return agent.inspect(key)
    if args.command == "resume":
        return agent.run(agent.inspect(key).task)
    if args.command == "cancel":
        return agent.cancel(key, args.revision)
    if args.command == "confirm":
        return agent.confirm(key, args.revision, _input())
    raise ValueError("unknown command")


def failure(reason: str, code: int) -> int:
    print(json.dumps({"error": reason}))
    return code


def serve(agent: Agent, args: argparse.Namespace) -> int:
    try:
        state = _dispatch(agent, args)
    except Conflict:
        return failure("conflict", 4)
    except KeyError:
        return failure("not_found", 2)
    except ValueError:
        return failure("invalid_request", 2)
    print(json.dumps({
        "key": state.task.key, "status": state.status, "revision": state.revision,
        "calls": state.calls, "answer": state.answer,
        "pending": state.pending.tool if state.pending else None,
    }, sort_keys=True))
    return 0 if state.status in ("ready", "completed", "cancelled") else 3
