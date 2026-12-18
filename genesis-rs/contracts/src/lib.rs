//! Values shared by the kernel, its ports and adapters.
pub const LIMIT: usize = 1 << 20;
#[derive(Debug, PartialEq, Eq, Clone, Copy)]
pub enum Error {
    Invalid,
    NotFound,
    Conflict,
    Storage,
    Uncertain,
}
pub type Result<T> = std::result::Result<T, Error>;

pub fn name(s: &str) -> Result<()> {
    if s.len() <= 96
        && s.as_bytes().first().is_some_and(u8::is_ascii_alphanumeric)
        && s.bytes()
            .all(|b| b.is_ascii_alphanumeric() || b"_.-".contains(&b))
    {
        Ok(())
    } else {
        Err(Error::Invalid)
    }
}
#[derive(Debug, PartialEq, Eq, Clone)]
pub struct Task {
    pub key: String,
    pub text: String,
    pub goal: String,
    pub budget: u8,
}
impl Task {
    pub fn new(key: &str, text: &str, goal: &str, budget: u8) -> Result<Self> {
        let t = Self {
            key: key.into(),
            text: text.into(),
            goal: goal.into(),
            budget,
        };
        t.validate()?;
        Ok(t)
    }
    pub fn validate(&self) -> Result<()> {
        name(&self.key)?;
        name(&self.goal)?;
        if self.text.len() > LIMIT || self.budget > 32 {
            return Err(Error::Invalid);
        }
        Ok(())
    }
}
#[derive(Debug, PartialEq, Eq, Clone)]
pub struct Event {
    pub kind: String,
    pub value: String,
    pub tool: String,
}
impl Event {
    pub fn new(kind: &str, value: &str, tool: &str) -> Self {
        Self {
            kind: kind.into(),
            value: value.into(),
            tool: tool.into(),
        }
    }
}
#[derive(Debug, PartialEq, Eq, Clone, Copy)]
pub enum Phase {
    Ready,
    Pending,
    Completed,
    Denied,
    Exhausted,
    Cancelled,
}
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Call {
    pub tool: String,
    pub argument: String,
}
pub enum Proposal {
    Invoke(Call),
    Finish(String),
}
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct State {
    pub task: Task,
    pub revision: u64,
    pub phase: Phase,
    pub pending: Option<Call>,
    pub results: Vec<String>,
    pub answer: String,
}
impl State {
    pub fn new(task: Task) -> Self {
        Self {
            task,
            revision: 0,
            phase: Phase::Ready,
            pending: None,
            results: vec![],
            answer: String::new(),
        }
    }
    pub fn calls(&self) -> usize {
        self.results.len() + usize::from(self.pending.is_some())
    }
}
