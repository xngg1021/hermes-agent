//! Kill a real process after an external receipt, before observation commits.
use lyomenos_contracts::{Call, Phase, Result, Task};
use lyomenos_drivers::{Offline, Sqlite};
use lyomenos_ports::{Agent, Tools};
use lyomenos_runtime::Engine;
use std::fs::{self, OpenOptions};
use std::io::Write;
use std::path::Path;
use std::process::{self, Command};

struct Interrupt;
impl Tools for Interrupt {
    fn allows(&self, tool: &str) -> bool {
        tool == "stats"
    }
    fn invoke(&self, call: &Call) -> Result<String> {
        let mut file = OpenOptions::new()
            .create(true)
            .append(true)
            .open("receipt")
            .unwrap();
        file.write_all(call.argument.as_bytes()).unwrap();
        file.sync_all().unwrap();
        process::exit(71)
    }
}

#[test]
fn effect_survives_lost_observation() {
    let task = Task::new("fire", "packet", "stats", 1).unwrap();
    if std::env::var_os("GENESIS_TEST_CHILD").is_some() {
        let journal = Sqlite::open(Path::new("log.db")).unwrap();
        let pending = Engine::new(&journal, &Offline, &Interrupt)
            .run(&task)
            .unwrap();
        assert_eq!(
            (pending.phase, pending.revision, pending.calls()),
            (Phase::Pending, 1, 1)
        );
        return;
    }
    let dir = std::env::temp_dir().join(format!("genesis-effect-{}", process::id()));
    fs::create_dir(&dir).unwrap();
    let child = || {
        Command::new(std::env::current_exe().unwrap())
            .args(["--exact", "effect_survives_lost_observation"])
            .env("GENESIS_TEST_CHILD", "1")
            .current_dir(&dir)
            .output()
            .unwrap()
    };
    let first = child();
    assert_eq!(first.status.code(), Some(71), "{first:?}");
    let second = child();
    assert!(second.status.success(), "{second:?}");
    {
        let journal = Sqlite::open(&dir.join("log.db")).unwrap();
        let app = Engine::new(&journal, &Offline, &Offline);
        app.confirm("fire", 1, "verified").unwrap();
        let done = app.run(&task).unwrap();
        assert_eq!(
            (done.phase, done.calls(), done.answer.as_str()),
            (Phase::Completed, 1, "verified")
        );
    }
    assert_eq!(fs::read(dir.join("receipt")).unwrap(), b"packet");
    for file in ["receipt", "log.db"] {
        fs::remove_file(dir.join(file)).unwrap();
    }
    fs::remove_dir(dir).unwrap();
}
