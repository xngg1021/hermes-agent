# Genesis CI and the reference kernel

The [workflow](../.github/workflows/genesis.yml) checks pushes to `architecture/genesis`
and pull requests targeting that branch. It runs the same check on standard Linux,
Windows and macOS runners with CPython 3.11, 3.12 and 3.13. A separate Rust job
on each OS uses CPython 3.12 for handoff tests. `Genesis required` fails unless
both matrices succeed. Requiring that check in branch rules is a separate
repository setting. The workflow does not run the legacy Hermes integration suite.

Run one cell locally from a clean checkout with Git line-ending conversion disabled:

```sh
python -ISB -X utf8 -W error verification/ci_genesis.py
```

The reference check needs Python with SQLite, not the Hermes environment. CI checks out
only the kernel, checks, tests and license inputs. It does not upload artifacts,
use an Actions cache, read model credentials or call a model. Each Python cell prints
the digest of the standalone executable. See [the CLI guide](README.md) to run it.

## What fails the check

- An import outside the seven-role policy, a cycle or an unclassified package file.
  The tests exercise all 49 role pairs in four import forms. The static check is not
  a sandbox for running untrusted Python.
- A test failure, skip, expected failure or difference from `verification/genesis-tests.txt`.
  Review changes to the test inventory alongside the tests. Two synchronized writers
  must not both dispatch. A worker exit after an external effect must leave the
  intent pending until a human verifies the result.
- A digest mismatch, different bytes across two builds, unexpected archive members
  or different source or license bytes. For an intentional change, inspect the diff,
  build to a new path with `verification/build_genesis.py`, then review the digest
  change in `verification/genesis.sha256`. CI never rewrites the reference digest.
- A mismatch with `verification/genesis-trace.json`. Separate processes run the
  packaged CLI in a fresh directory. The test checks resume, idempotent reads,
  task identity, journal integrity and all events in revision order. It also rejects
  volatile journals. The trace is one example, not a full wire specification.

## Language boundary

The [Rust candidate](../genesis-rs/README.md) and Python reference both implement
the state machine and orchestration. SQLite is a driver. Each trace row
contains revision, event kind, tool and value. The input includes multibyte UTF-8;
its character count and byte count differ. The two operations consume two calls.
Reading the completed task must not add a sixth event.

`verification/check_rust.py` checks the seven workspace crates and their direct
dependencies against the role policy. It checks test dependencies too. Cargo
fetches the locked graph before the offline build. `verification/compare_genesis.py`
exercises the native CLI and Python archive in both directions, including invalid
histories, stale revisions, cancellation and failed observation commits. The
[benchmark](../verification/benchmark_genesis.py) is opt-in; timing is not a CI gate.
