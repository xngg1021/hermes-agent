//! One connection per owner. Journal format shared with the Python reference.
use lyomenos_contracts::{Call, Error, Event, Proposal, Result, State, Task};
use lyomenos_ports::{Journal, Planner, Tools};
use rusqlite::{Connection, OpenFlags, OptionalExtension, params};
use sha2::{Digest, Sha256};
use std::path::{Component, Path};
use std::time::Duration;

pub struct Sqlite(Connection);
fn storage(_: rusqlite::Error) -> Error {
    Error::Storage
}
impl Sqlite {
    pub fn open(path: &Path) -> Result<Self> {
        // Reject special names before touching SQLite. Do not enable URI mode.
        let first = path
            .components()
            .find(|p| *p != Component::CurDir)
            .ok_or(Error::Storage)?;
        let name = first.as_os_str().to_str().ok_or(Error::Storage)?;
        if name == ":memory:" || name.to_ascii_lowercase().starts_with("file:") {
            return Err(Error::Storage);
        }
        let db = Connection::open_with_flags(
            path,
            OpenFlags::SQLITE_OPEN_READ_WRITE | OpenFlags::SQLITE_OPEN_CREATE,
        )
        .map_err(storage)?;
        db.busy_timeout(Duration::from_secs(5)).map_err(storage)?;
        db.execute_batch("PRAGMA foreign_keys=ON; PRAGMA synchronous=FULL;
            CREATE TABLE IF NOT EXISTS genesis_tasks (
                task_key TEXT PRIMARY KEY, text TEXT NOT NULL, goal TEXT NOT NULL, budget INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS genesis_events (
                task_key TEXT NOT NULL REFERENCES genesis_tasks(task_key), revision INTEGER NOT NULL,
                kind TEXT NOT NULL, value TEXT NOT NULL, tool TEXT NOT NULL, PRIMARY KEY(task_key,revision));").map_err(storage)?;
        Ok(Self(db))
    }
    fn task(&self, key: &str) -> Result<Task> {
        let t = self
            .0
            .query_row(
                "SELECT text,goal,budget FROM genesis_tasks WHERE task_key=?1",
                [key],
                |r| {
                    Ok(Task {
                        key: key.into(),
                        text: r.get(0)?,
                        goal: r.get(1)?,
                        budget: r.get(2)?,
                    })
                },
            )
            .optional()
            .map_err(storage)?
            .ok_or(Error::NotFound)?;
        t.validate()?;
        Ok(t)
    }
}
impl Journal for Sqlite {
    fn start(&self, t: &Task) -> Result<()> {
        t.validate()?;
        self.0.execute("INSERT INTO genesis_tasks(task_key,text,goal,budget) VALUES (?1,?2,?3,?4) ON CONFLICT(task_key) DO NOTHING",params![t.key,t.text,t.goal,t.budget]).map_err(storage)?;
        if self.task(&t.key)? != *t {
            return Err(Error::Invalid);
        }
        Ok(())
    }
    fn read(&self, key: &str) -> Result<(Task, Vec<Event>)> {
        let task = self.task(key)?;
        let mut stmt=self.0.prepare("SELECT revision,kind,value,tool FROM genesis_events WHERE task_key=?1 ORDER BY revision").map_err(storage)?;
        let mut rows = stmt.query([key]).map_err(storage)?;
        let mut events = Vec::new();
        while let Some(row) = rows.next().map_err(storage)? {
            let revision: i64 = row.get(0).map_err(storage)?;
            if revision != events.len() as i64 + 1 || events.len() > 2 * usize::from(task.budget) {
                return Err(Error::Invalid);
            }
            events.push(Event {
                kind: row.get(1).map_err(storage)?,
                value: row.get(2).map_err(storage)?,
                tool: row.get(3).map_err(storage)?,
            });
        }
        Ok((task, events))
    }
    fn append(&self, key: &str, expected: u64, e: &Event) -> Result<()> {
        let next = expected.checked_add(1).ok_or(Error::Invalid)?;
        // The version check and insertion share one autocommitted write statement.
        let changed = self
            .0
            .execute(
                "INSERT INTO genesis_events(task_key,revision,kind,value,tool)
            SELECT ?1,?2,?3,?4,?5 WHERE EXISTS (SELECT 1 FROM genesis_tasks WHERE task_key=?1)
            AND (SELECT coalesce(max(revision),0) FROM genesis_events WHERE task_key=?1)=?6",
                params![key, next, e.kind, e.value, e.tool, expected],
            )
            .map_err(storage)?;
        if changed != 1 {
            return Err(Error::Conflict);
        }
        Ok(())
    }
}

pub struct Offline;
impl Planner for Offline {
    fn propose(&self, s: &State) -> Result<Proposal> {
        let tool = match (s.task.goal.as_str(), s.results.len()) {
            ("report", 0) => "stats",
            ("report", 1) => "sha256",
            (goal, 0) => goal,
            _ => return Ok(Proposal::Finish(s.results.join("\n"))),
        };
        Ok(Proposal::Invoke(Call {
            tool: tool.into(),
            argument: s.task.text.clone(),
        }))
    }
}
impl Tools for Offline {
    fn allows(&self, tool: &str) -> bool {
        matches!(tool, "stats" | "sha256")
    }
    fn invoke(&self, call: &Call) -> Result<String> {
        let text = &call.argument;
        match call.tool.as_str() {
            "stats" => {
                // Python str.split() includes four ASCII information separators.
                let words = text
                    .split(|c: char| c.is_whitespace() || matches!(c, '\u{1c}'..='\u{1f}'))
                    .filter(|s| !s.is_empty())
                    .count();
                Ok(format!(
                    "characters={} words={words} bytes={}",
                    text.chars().count(),
                    text.len()
                ))
            }
            "sha256" => Ok(format!("{:x}", Sha256::digest(text.as_bytes()))),
            _ => Err(Error::Invalid),
        }
    }
}
