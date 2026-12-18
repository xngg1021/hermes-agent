# Lyomenos Genesis

Use the [Rust candidate](../genesis-rs/README.md) for native execution or the
Python reference below. Both own their own execution loop and share a Genesis
journal format. The original Hermes launchers and state stay separate. Do not point
the journal at a Hermes database. Use an ordinary persistent filesystem path.
The driver rejects `:memory:`, `./:memory:` and `file:` URIs before opening
SQLite (CLI exit 5). Use a private, writable directory: task input,
call arguments and observations are stored as plaintext. Use a separate journal
per trust boundary. The command does not load credentials, a model, or a network
service. `report` is a deterministic two-tool workload, not an LLM response.

## Run the Python reference without installing Hermes

From the repository root, with Python 3.11–3.13 and SQLite support:

```sh
work=$(mktemp -d)
python3 -ISB architecture/check_genesis.py
python3 -ISB verification/build_genesis.py "$work/genesis.pyz"
printf '%s' 'Genesis' | python3 -ISB "$work/genesis.pyz" --db "$work/run.db" step sample report
python3 -ISB "$work/genesis.pyz" --db "$work/run.db" resume sample
python3 -ISB "$work/genesis.pyz" --db "$work/run.db" show sample
```

The builder requires a new output path. The archive contains the kernel and
license notices only. It runs in another directory without the checkout.
`step` makes one decision, which may include one tool invocation. `run` starts
or resumes the exact same input, goal and budget. `resume` loads those fields
from the journal. `stats` counts Unicode code points, whitespace-separated words
and UTF-8 bytes; `sha256` hashes the unmodified UTF-8 input. `report` runs both.
Input is read from stdin, including any final newline, up to 1 MiB. A new task
needs a unique key. The tool budget (`--budget`) is 0–32, default 4; a planner
can still finish when the budget is spent. The budget is not a token limit.

## Dependency policy

A row may import only the listed internal roles. The executable gate in
`check_genesis.py` also restricts stdlib imports and checks the entrypoints.

| Role | Allowed internal dependencies |
|---|---|
| contracts | none |
| domain | contracts |
| ports | contracts |
| runtime | contracts, domain, ports |
| drivers | contracts, ports |
| interfaces | contracts, ports |
| bootstrap | contracts, ports, runtime, drivers, interfaces |

The checker audits syntax, including local imports. It is not a sandbox for
arbitrary Python. Trusted planners implement `propose(State) -> Call | Finish`.
Planners may be invoked more than once and must be side-effect free. The engine
issues calls only to handlers in its injected mapping. The CLI binds only the
two local tools. Keep the same planner and tool semantics when resuming tasks.
Future legacy adapters belong outside `lyomenos/`, never inside the domain.

## Recovery contract

A task starts at revision 0. The engine atomically records a request at the
expected revision *before* calling a tool. A durable observation returns the
task to `ready`; a terminal event ends it. A competing writer receives a
conflict. A pending request consumes one call. If the worker stops in the gap
between request and observation, the next worker leaves it `pending`, even
if the call never reached its destination. This favors avoiding duplicate
effects over automatic retries. SQLite and an external tool are not a shared
transaction. Never assume exactly-once execution.

Stop the original worker before reconciliation. Only after checking an external
receipt, supply the verified result via stdin to `confirm KEY REVISION`, then
run `resume KEY`. This is an operator assertion, not independent proof. Without
evidence, keep the task pending. `cancel KEY REVISION` works only while ready.
The CLI returns 0 for ready, completed or cancelled, 2 for invalid input or a
missing task, 3 for pending, denied or exhausted, 4 for a stale revision and 5
for a storage or I/O error. The journal assumes trusted storage. The engine
detects sequence gaps but does not authenticate history or detect every rollback.

## Verification

```sh
python3 -BS -m unittest discover -s tests/lyomenos -v
```

The standard-library suite includes two independent journal connections and a
child that exits immediately after writing an effect receipt. The restart must
not repeat the effect. For the host integration suite with the repository dev
environment, use `scripts/run_tests.sh tests/lyomenos/`. No production Hermes
routes are switched by this branch.
