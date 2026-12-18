use lyomenos_contracts::{Result, State};
use lyomenos_drivers::{Offline, Sqlite};
use lyomenos_interfaces::{dispatch, parse, respond};
use lyomenos_runtime::Engine;
use std::process::ExitCode;

fn execute() -> Result<State> {
    let (path, cmd) = parse()?;
    let journal = Sqlite::open(&path)?;
    dispatch(&Engine::new(&journal, &Offline, &Offline), cmd)
}
fn main() -> ExitCode {
    ExitCode::from(respond(execute()))
}
