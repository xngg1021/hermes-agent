//! Capability contracts, with no storage or transport dependencies.
use lyomenos_contracts::{Call, Event, Proposal, Result, State, Task};

pub trait Journal {
    fn start(&self, task: &Task) -> Result<()>;
    fn read(&self, key: &str) -> Result<(Task, Vec<Event>)>;
    /// On success the event is committed; only one writer can claim this revision.
    fn append(&self, key: &str, expected: u64, event: &Event) -> Result<()>;
}
pub trait Planner {
    fn propose(&self, state: &State) -> Result<Proposal>;
}
pub trait Tools {
    fn allows(&self, tool: &str) -> bool;
    fn invoke(&self, call: &Call) -> Result<String>;
}
pub trait Agent {
    fn inspect(&self, key: &str) -> Result<State>;
    fn step(&self, task: &Task) -> Result<State>;
    fn run(&self, task: &Task) -> Result<State>;
    fn cancel(&self, key: &str, expected: u64) -> Result<State>;
    fn confirm(&self, key: &str, expected: u64, value: &str) -> Result<State>;
}
