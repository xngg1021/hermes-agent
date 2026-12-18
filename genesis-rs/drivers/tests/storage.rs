use lyomenos_contracts::{Error, Event, Task};
use lyomenos_drivers::Sqlite;
use lyomenos_ports::Journal;
use std::path::Path;

#[test]
fn refuse_nonpersistent_names() {
    for path in [
        "",
        ".",
        ":memory:",
        "./:memory:",
        "././:memory:",
        "file::memory:?cache=shared",
        "./file:test?mode=memory",
    ] {
        assert!(
            matches!(Sqlite::open(Path::new(path)), Err(Error::Storage)),
            "{path}"
        );
    }
}
#[test]
fn two_connections_cannot_claim_one_revision() {
    let dir = std::env::temp_dir().join(format!("genesis-claim-{}", std::process::id()));
    std::fs::create_dir(&dir).unwrap();
    let path = dir.join("test.db");
    let task = Task::new("id", "value", "report", 2).unwrap();
    let event = Event::new("requested", "value", "stats");
    {
        let a = Sqlite::open(&path).unwrap();
        let b = Sqlite::open(&path).unwrap();
        a.start(&task).unwrap();
        b.start(&task).unwrap();
        a.append("id", 0, &event).unwrap();
        assert_eq!(b.append("id", 0, &event), Err(Error::Conflict));
    }
    assert_eq!(
        Sqlite::open(&path).unwrap().read("id").unwrap(),
        (task, vec![event])
    );
    std::fs::remove_file(path).unwrap();
    std::fs::remove_dir(dir).unwrap();
}
