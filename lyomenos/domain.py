"""Pure transitions. Recovery never dispatches a recorded request again."""
from dataclasses import replace

from .contracts import Call, Event, Finish, State


def decide(state: State, proposal: Call | Finish, allowed: frozenset[str]) -> Event:
    if state.status != "ready":
        raise ValueError("task cannot accept a decision")
    if type(proposal) is Finish:
        return Event("completed", proposal.answer)
    if type(proposal) is not Call:
        raise ValueError("invalid proposal")
    if proposal.tool not in allowed:
        return Event("denied", "tool not permitted")
    if state.calls >= state.task.budget:
        return Event("exhausted", "tool budget reached")
    return Event("requested", proposal.argument, proposal.tool)


def advance(state: State, event: Event) -> State:
    next_revision = state.revision + 1
    if state.status == "ready":
        if event.kind == "requested" and state.calls < state.task.budget:
            return replace(state, status="pending", revision=next_revision,
                           pending=Call(event.tool, event.value))
        if event.kind in ("completed", "denied", "exhausted", "cancelled") and not event.tool:
            return replace(state, status=event.kind, revision=next_revision, answer=event.value)
    if state.status == "pending" and state.pending is not None:
        if event.kind == "observed" and event.tool == state.pending.tool:
            return replace(state, status="ready", revision=next_revision, pending=None,
                           results=state.results + (event.value,))
    raise ValueError("illegal journal transition")
