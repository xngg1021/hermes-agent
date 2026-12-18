//! Pure policy and journal projection. Invalid events leave the state untouched.
use lyomenos_contracts::{Call, Error, Event, LIMIT, Phase, Proposal, Result, State, name};

pub fn decide(s: &State, proposal: Proposal, allowed: bool) -> Result<Event> {
    if s.phase != Phase::Ready {
        return Err(Error::Invalid);
    }
    Ok(match proposal {
        Proposal::Finish(answer) => Event::new("completed", &answer, ""),
        Proposal::Invoke(call) => {
            name(&call.tool)?;
            if call.argument.len() > LIMIT {
                return Err(Error::Invalid);
            }
            if !allowed {
                Event::new("denied", "tool not permitted", "")
            } else if s.calls() >= usize::from(s.task.budget) {
                Event::new("exhausted", "tool budget reached", "")
            } else {
                Event::new("requested", &call.argument, &call.tool)
            }
        }
    })
}

pub fn advance(s: &mut State, e: &Event) -> Result<()> {
    let next = s.revision.checked_add(1).ok_or(Error::Invalid)?;
    if e.value.len() > LIMIT {
        return Err(Error::Invalid);
    }
    match (s.phase, e.kind.as_str()) {
        (Phase::Ready, "requested") if s.calls() < usize::from(s.task.budget) => {
            name(&e.tool)?;
            s.pending = Some(Call {
                tool: e.tool.clone(),
                argument: e.value.clone(),
            });
            s.phase = Phase::Pending;
        }
        (Phase::Pending, "observed")
            if s.pending.as_ref().is_some_and(|call| call.tool == e.tool) =>
        {
            s.results.push(e.value.clone());
            s.pending = None;
            s.phase = Phase::Ready;
        }
        (Phase::Ready, kind) if e.tool.is_empty() => {
            s.phase = match kind {
                "completed" => Phase::Completed,
                "denied" => Phase::Denied,
                "exhausted" => Phase::Exhausted,
                "cancelled" => Phase::Cancelled,
                _ => return Err(Error::Invalid),
            };
            s.answer = e.value.clone();
        }
        _ => return Err(Error::Invalid),
    }
    s.revision = next;
    Ok(())
}
