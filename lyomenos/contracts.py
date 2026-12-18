"""Value objects shared across the Genesis boundary."""
from dataclasses import dataclass
import re


def check_text(value: str, limit: int = 1_048_576) -> None:
    if type(value) is not str or len(value.encode("utf-8")) > limit:
        raise ValueError("expected bounded UTF-8 text")


def check_name(value: str) -> None:
    if type(value) is not str or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,95}", value):
        raise ValueError("invalid identifier")


@dataclass(frozen=True, slots=True)
class Task:
    key: str
    text: str
    goal: str
    budget: int = 4

    def __post_init__(self) -> None:
        check_name(self.key)
        check_name(self.goal)
        check_text(self.text)
        if type(self.budget) is not int or not 0 <= self.budget <= 32:
            raise ValueError("budget must be an integer in [0, 32]")


@dataclass(frozen=True, slots=True)
class Call:
    tool: str
    argument: str

    def __post_init__(self) -> None:
        check_name(self.tool)
        check_text(self.argument)


@dataclass(frozen=True, slots=True)
class Finish:
    answer: str

    def __post_init__(self) -> None:
        check_text(self.answer)


@dataclass(frozen=True, slots=True)
class Event:
    kind: str
    value: str
    tool: str = ""

    def __post_init__(self) -> None:
        check_name(self.kind)
        check_text(self.value)
        if self.tool != "":
            check_name(self.tool)


@dataclass(frozen=True, slots=True)
class State:
    task: Task
    status: str = "ready"
    revision: int = 0
    results: tuple[str, ...] = ()
    pending: Call | None = None
    answer: str = ""

    @property
    def calls(self) -> int:
        return len(self.results) + int(self.pending is not None)


class Conflict(RuntimeError):
    """A concurrent operation won the expected revision."""
