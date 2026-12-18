# Lyomenos Genesis: native candidate

The `lyomenos-genesis` executable runs the offline planner, policy, tool dispatch
and recovery in Rust. The Python package remains an independent reference. The
native executable needs neither Python nor a running Hermes installation. It does
not start a model, a Python plugin worker or a user interface. Selecting it does
not redirect existing Hermes commands.

## Run the candidate

From the repository root, use a Rust toolchain with Cargo and a C compiler for
bundled SQLite. The CI toolchain is Rust 1.99.0 with rustfmt and Clippy. The
first command downloads the locked packages; the rest build offline. The example
uses the default Cargo target directory and a new, private journal.

```sh
cargo fetch --locked --manifest-path genesis-rs/Cargo.toml
cargo build --release --frozen --manifest-path genesis-rs/Cargo.toml
bin=genesis-rs/target/release/lyomenos-genesis
work=$(mktemp -d)
printf '%s' 'Genesis' | "$bin" --db "$work/run.db" step sample report
"$bin" --db "$work/run.db" resume sample
"$bin" --db "$work/run.db" show sample
```

On Windows the executable ends in `.exe`. A report records two requests, two
observations and one completion. The first command leaves the task ready at
revision 2. Both subsequent commands report revision 5. Input is UTF-8 on stdin;
the CLI writes a JSON object to stdout. The supported command forms are:

```text
--db PATH run KEY stats|sha256|report [--budget N]
--db PATH step KEY stats|sha256|report [--budget N]
--db PATH show KEY
--db PATH resume KEY
--db PATH cancel KEY REVISION
--db PATH confirm KEY REVISION
```

## Handoff and rollback

Stop the old process before handing a dedicated Genesis journal to the other
kernel. Do not use a Hermes database. Keep the task and tool definitions unchanged.
To return to Python, use the following commands from the same shell. Neither
implementation rewrites the journal into a different schema.

```sh
python3 -ISB verification/build_genesis.py "$work/reference.pyz"
python3 -ISB "$work/reference.pyz" --db "$work/run.db" show sample
```

A pending task reserves one call. If a tool ran but its observation did not
commit, neither kernel may retry the tool. Verify the external effect first,
then send the verified result on stdin to `confirm KEY REVISION` and invoke
`resume KEY`. Without a receipt, leave it pending. See the [recovery contract](../architecture/README.md#recovery-contract)
for exit codes, storage assumptions and cancellation rules. Use trusted storage:
SQLite contains plaintext and the journal does not authenticate history.

## Verification

```sh
python3 -ISB -X utf8 -W error verification/check_rust.py
python3 -ISB -X utf8 -W error verification/benchmark_genesis.py "$bin" 8
```

The native check audits Cargo dependencies, runs rustfmt and Clippy, checks the
release test inventory and builds the actual CLI. It compares both handoff
directions against the pinned Python archive. The test suite deliberately blocks
an observation write and also exits a Rust process after an external receipt.

The benchmark warms both CLIs once per workload and runs Python, Rust, Rust,
Python in each block. Every invocation starts a new process. `fresh_report` uses
a new database, `show65` reads a synthetic 65-event history, and `four_writers`
times four distinct tasks sharing one database. Times include process startup,
JSON and SQLite. They do not measure model inference or isolate transition cost.

This workspace is not published to crates.io. The repository [license boundary](../LICENSE-APPLICATION.md)
applies to original additions. Cargo dependencies and bundled SQLite retain their
own terms. Review and include required notices before redistributing binaries.
