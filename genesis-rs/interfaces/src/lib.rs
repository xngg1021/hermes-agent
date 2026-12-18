//! A small, UTF-8, stdin/JSON CLI. Only the Agent port is visible here.
use lyomenos_contracts::{Error, LIMIT, Phase, Result, State, Task};
use lyomenos_ports::Agent;
use serde_json::{Value, json};
use std::io::{self, Read, Write};
use std::path::PathBuf;

pub enum Command {
    Start { task: Task, step: bool },
    Show(String),
    Resume(String),
    Cancel(String, u64),
    Confirm(String, u64, String),
}
fn payload() -> Result<String> {
    let mut bytes = Vec::new();
    io::stdin()
        .lock()
        .take((LIMIT + 1) as u64)
        .read_to_end(&mut bytes)
        .map_err(|_| Error::Storage)?;
    if bytes.len() > LIMIT {
        return Err(Error::Invalid);
    }
    String::from_utf8(bytes).map_err(|_| Error::Invalid)
}
pub fn parse() -> Result<(PathBuf, Command)> {
    let mut args = std::env::args_os().skip(1);
    if args.next().as_deref() != Some(std::ffi::OsStr::new("--db")) {
        return Err(Error::Invalid);
    }
    let db = PathBuf::from(args.next().ok_or(Error::Invalid)?);
    let words = args
        .map(|s| s.into_string().map_err(|_| Error::Invalid))
        .collect::<Result<Vec<_>>>()?;
    let [op, key, rest @ ..] = words.as_slice() else {
        return Err(Error::Invalid);
    };
    let cmd = match (op.as_str(), rest) {
        ("step" | "run", args) => {
            let (goal, budget) = match args {
                [goal] => (goal, 4),
                [goal, opt, n] if opt == "--budget" => {
                    (goal, n.parse().map_err(|_| Error::Invalid)?)
                }
                _ => return Err(Error::Invalid),
            };
            if !matches!(goal.as_str(), "stats" | "report" | "sha256") {
                return Err(Error::Invalid);
            }
            Command::Start {
                task: Task::new(key, &payload()?, goal, budget)?,
                step: op == "step",
            }
        }
        ("show", []) => Command::Show(key.clone()),
        ("resume", []) => Command::Resume(key.clone()),
        ("cancel", [rev]) => Command::Cancel(key.clone(), rev.parse().map_err(|_| Error::Invalid)?),
        ("confirm", [rev]) => Command::Confirm(
            key.clone(),
            rev.parse().map_err(|_| Error::Invalid)?,
            payload()?,
        ),
        _ => return Err(Error::Invalid),
    };
    Ok((db, cmd))
}
pub fn dispatch(agent: &dyn Agent, cmd: Command) -> Result<State> {
    match cmd {
        Command::Start { task, step: true } => agent.step(&task),
        Command::Start { task, step: false } => agent.run(&task),
        Command::Show(key) => agent.inspect(&key),
        Command::Resume(key) => agent.run(&agent.inspect(&key)?.task),
        Command::Cancel(key, rev) => agent.cancel(&key, rev),
        Command::Confirm(key, rev, val) => agent.confirm(&key, rev, &val),
    }
}
fn output(result: Result<State>) -> (u8, Value) {
    match result {
        Ok(s) => {
            let (code, status) = match s.phase {
                Phase::Ready => (0, "ready"),
                Phase::Completed => (0, "completed"),
                Phase::Cancelled => (0, "cancelled"),
                Phase::Pending => (3, "pending"),
                Phase::Denied => (3, "denied"),
                Phase::Exhausted => (3, "exhausted"),
            };
            (
                code,
                json!({"key":s.task.key,"revision":s.revision,"calls":s.calls(),"status":status,
                "pending":s.pending.as_ref().map(|p|p.tool.as_str()),"answer":s.answer}),
            )
        }
        Err(e) => {
            let (code, reason) = match e {
                Error::Invalid => (2, "invalid_request"),
                Error::NotFound => (2, "not_found"),
                Error::Uncertain => (3, "uncertain"),
                Error::Conflict => (4, "conflict"),
                Error::Storage => (5, "io_error"),
            };
            (code, json!({"error":reason}))
        }
    }
}
pub fn respond(result: Result<State>) -> u8 {
    let (code, body) = output(result);
    let mut out = io::stdout().lock();
    if writeln!(out, "{body}").and_then(|_| out.flush()).is_err() {
        5
    } else {
        code
    }
}
