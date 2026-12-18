//! Persist intent before dispatch. Never retry an uncertain action.
use lyomenos_contracts::{Error, Event, Phase, Proposal, Result, State, Task, name};
use lyomenos_domain::{advance, decide};
use lyomenos_ports::{Agent, Journal, Planner, Tools};

pub struct Engine<'a> {
    journal: &'a dyn Journal,
    planner: &'a dyn Planner,
    tools: &'a dyn Tools,
}
impl<'a> Engine<'a> {
    pub fn new(journal: &'a dyn Journal, planner: &'a dyn Planner, tools: &'a dyn Tools) -> Self {
        Self {
            journal,
            planner,
            tools,
        }
    }
    fn record(&self, mut s: State, e: Event) -> Result<State> {
        let revision = s.revision;
        advance(&mut s, &e)?;
        self.journal.append(&s.task.key, revision, &e)?;
        Ok(s)
    }
    fn current(&self, key: &str, expected: u64) -> Result<State> {
        let s = self.inspect(key)?;
        if s.revision != expected {
            return Err(Error::Conflict);
        }
        Ok(s)
    }
}
impl Agent for Engine<'_> {
    fn inspect(&self, key: &str) -> Result<State> {
        name(key)?;
        let (task, rows) = self.journal.read(key)?;
        task.validate()?;
        if task.key != key {
            return Err(Error::Invalid);
        }
        let mut state = State::new(task);
        for event in rows {
            advance(&mut state, &event)?;
        }
        Ok(state)
    }
    fn step(&self, task: &Task) -> Result<State> {
        task.validate()?;
        self.journal.start(task)?;
        let state = self.inspect(&task.key)?;
        if &state.task != task {
            return Err(Error::Invalid);
        }
        if state.phase != Phase::Ready {
            return Ok(state);
        }
        let proposal = self.planner.propose(&state)?;
        let allowed = match &proposal {
            Proposal::Invoke(c) => self.tools.allows(&c.tool),
            Proposal::Finish(_) => true,
        };
        let event = decide(&state, proposal, allowed)?;
        let intent = self.record(state, event)?;
        let Some(call) = &intent.pending else {
            return Ok(intent);
        };
        let result = self.tools.invoke(call).map_err(|_| Error::Uncertain)?;
        let observed = Event::new("observed", &result, &call.tool);
        self.record(intent, observed)
    }
    fn run(&self, task: &Task) -> Result<State> {
        loop {
            let state = self.step(task)?;
            if state.phase != Phase::Ready {
                return Ok(state);
            }
        }
    }
    fn cancel(&self, key: &str, expected: u64) -> Result<State> {
        self.record(
            self.current(key, expected)?,
            Event::new("cancelled", "cancelled by operator", ""),
        )
    }
    fn confirm(&self, key: &str, expected: u64, value: &str) -> Result<State> {
        let state = self.current(key, expected)?;
        let call = state.pending.as_ref().ok_or(Error::Invalid)?;
        let observed = Event::new("observed", value, &call.tool);
        self.record(state, observed)
    }
}
