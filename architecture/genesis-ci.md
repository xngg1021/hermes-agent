# Genesis CI and the reference kernel

The [workflow](../.github/workflows/genesis.yml) checks pushes to `architecture/genesis`
and pull requests targeting that branch. It runs the same check on standard Linux,
Windows and macOS runners with CPython 3.11, 3.12 and 3.13. `Genesis required` fails
unless the matrix succeeds. Requiring that check in branch rules is a separate
repository setting. The workflow does not run the legacy Hermes integration suite.

Run one cell locally from a clean checkout with Git line-ending conversion disabled:

```sh
python -ISB -X utf8 -W error verification/ci_genesis.py
```

The test process needs Python with SQLite, not the Hermes environment. CI checks out
only the kernel, checks, tests and license inputs. It does not upload artifacts,
use a dependency cache, read model credentials or call a model. Each cell prints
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

Python currently owns the state machine and orchestration. SQLite is a driver.
A different implementation can start by replaying the included trace: each row
contains revision, event kind, tool and value. The input includes multibyte UTF-8;
its character count and byte count differ. The two operations consume two calls.
Reading the completed task must not add a sixth event.

A Rust candidate should first match the same transitions, including invalid histories,
budget exhaustion, cancellation, stale revisions and uncertain external effects.
Compare cold start, replay latency, peak memory and concurrent writes on identical
workloads. Measure serialization and database time separately. Until those comparisons
justify a switch, the Python kernel stays the reference. A TypeScript client should
consume results through an interface rather than write directly to the journal.
