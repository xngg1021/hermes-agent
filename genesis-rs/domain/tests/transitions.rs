use lyomenos_contracts::{Event, Phase, State, Task};
use lyomenos_domain::advance;

#[test]
fn cannot_observe_the_wrong_request_or_reopen_a_terminal_task() {
    let t = Task::new("id", "abc", "report", 1).unwrap();
    let mut s = State::new(t);
    assert!(advance(&mut s, &Event::new("observed", "v", "stats")).is_err());
    advance(&mut s, &Event::new("requested", "abc", "stats")).unwrap();
    assert!(advance(&mut s, &Event::new("observed", "abc", "sha256")).is_err());
    assert_eq!((s.revision, s.calls()), (1, 1));
    advance(&mut s, &Event::new("observed", "v", "stats")).unwrap();
    assert!(advance(&mut s, &Event::new("requested", "abc", "stats")).is_err());
    advance(&mut s, &Event::new("completed", "v", "")).unwrap();
    assert!(advance(&mut s, &Event::new("cancelled", "", "")).is_err());
    assert_eq!(s.phase, Phase::Completed);
}
