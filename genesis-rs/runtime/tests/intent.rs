use lyomenos_contracts::{Call, Error, Event, Phase, Proposal, Result, State, Task};
use lyomenos_ports::{Agent, Journal, Planner, Tools};
use lyomenos_runtime::Engine;
use std::cell::{Cell, RefCell};

struct Log {
    task: Task,
    rows: RefCell<Vec<Event>>,
    blocked: Cell<bool>,
}
impl Journal for Log {
    fn start(&self, t: &Task) -> Result<()> {
        if &self.task == t {
            Ok(())
        } else {
            Err(Error::Invalid)
        }
    }
    fn read(&self, _: &str) -> Result<(Task, Vec<Event>)> {
        Ok((self.task.clone(), self.rows.borrow().clone()))
    }
    fn append(&self, _: &str, rev: u64, e: &Event) -> Result<()> {
        if self.blocked.get() || rev != self.rows.borrow().len() as u64 {
            return Err(Error::Conflict);
        }
        self.rows.borrow_mut().push(e.clone());
        Ok(())
    }
}
struct Worker<'a>(&'a Log, Cell<usize>);
impl Planner for Worker<'_> {
    fn propose(&self, s: &State) -> Result<Proposal> {
        Ok(if let Some(v) = s.results.first() {
            Proposal::Finish(v.clone())
        } else {
            Proposal::Invoke(Call {
                tool: "send".into(),
                argument: s.task.text.clone(),
            })
        })
    }
}
impl Tools for Worker<'_> {
    fn allows(&self, tool: &str) -> bool {
        tool == "send"
    }
    fn invoke(&self, _: &Call) -> Result<String> {
        assert_eq!(self.0.rows.borrow()[0].kind, "requested");
        self.1.set(self.1.get() + 1);
        Err(Error::Uncertain)
    }
}
#[test]
fn no_dispatch_on_conflict_or_replay() {
    let t = Task::new("id", "message", "send", 1).unwrap();
    let log = Log {
        task: t.clone(),
        rows: RefCell::new(vec![]),
        blocked: Cell::new(true),
    };
    let worker = Worker(&log, Cell::new(0));
    let engine = Engine::new(&log, &worker, &worker);
    assert_eq!(engine.run(&t), Err(Error::Conflict));
    assert_eq!(worker.1.get(), 0);
    log.blocked.set(false);
    assert_eq!(engine.run(&t), Err(Error::Uncertain));
    assert_eq!(engine.run(&t).unwrap().phase, Phase::Pending);
    assert_eq!(engine.cancel("id", 1), Err(Error::Invalid));
    assert_eq!(engine.confirm("id", 0, "wrong"), Err(Error::Conflict));
    engine.confirm("id", 1, "verified").unwrap();
    assert_eq!(engine.run(&t).unwrap().answer, "verified");
    assert_eq!(worker.1.get(), 1);
}
