"""Run one decision per step; persist intent before invoking a capability."""
from collections.abc import Callable, Mapping

from .contracts import Conflict, Event, State, Task, check_name
from .domain import advance, decide
from .ports import Journal, Planner


class Engine:
    def __init__(self, journal: Journal, planner: Planner,
                 tools: Mapping[str, Callable[[str], str]]):
        self._journal = journal
        self._planner = planner
        self._tools = dict(tools)
        for name, handler in self._tools.items():
            check_name(name)
            if not callable(handler):
                raise TypeError("expected tool handler")

    def inspect(self, key: str) -> State:
        check_name(key)
        task, history = self._journal.read(key)
        state = State(task)
        for event in history:
            state = advance(state, event)
        return state

    def _record(self, state: State, event: Event) -> State:
        result = advance(state, event)
        self._journal.append(state.task.key, state.revision, event)
        return result

    def _current(self, key: str, expected: int) -> State:
        if type(expected) is not int or expected < 0:
            raise ValueError("invalid revision")
        state = self.inspect(key)
        if state.revision != expected:
            raise Conflict("stale revision")
        return state

    def confirm(self, key: str, expected: int, result: str) -> State:
        """Record a verified result after an interrupted call; never retry here."""
        state = self._current(key, expected)
        if state.pending is None:
            raise ValueError("no pending action")
        return self._record(state, Event("observed", result, state.pending.tool))

    def cancel(self, key: str, expected: int) -> State:
        state = self._current(key, expected)
        return self._record(state, Event("cancelled", "cancelled by operator"))

    def step(self, task: Task) -> State:
        self._journal.start(task)
        state = self.inspect(task.key)
        if state.status != "ready":
            return state
        proposal = self._planner.propose(state)
        event = decide(state, proposal, frozenset(self._tools))
        state = self._record(state, event)
        if state.pending is None:
            return state
        call = state.pending
        value = self._tools[call.tool](call.argument)
        return self._record(state, Event("observed", value, call.tool))

    def run(self, task: Task) -> State:
        while True:
            state = self.step(task)
            if state.status != "ready":
                return state
