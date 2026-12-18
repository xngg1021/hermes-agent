"""Audit the Genesis workspace, then run its native tests and CLI exchange."""
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "genesis-rs"
ROLES = "contracts domain ports runtime drivers interfaces bootstrap".split()
ROWS = ("0000000", "1000000", "1000000", "1110000", "1010000", "1010000", "1011110")
EXTERNAL = {"drivers": {"rusqlite", "sha2"}, "interfaces": {"serde_json"}}
TESTS = {
    "cannot_observe_the_wrong_request_or_reopen_a_terminal_task",
    "effect_survives_lost_observation",
    "no_dispatch_on_conflict_or_replay",
    "refuse_nonpersistent_names",
    "two_connections_cannot_claim_one_revision",
}


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def cargo(*args):
    return subprocess.check_output(["cargo", *args], cwd=ROOT, text=True,
                                   encoding="utf-8", timeout=360)


def audit(metadata):
    packages = metadata["packages"]
    require({p["name"] for p in packages} == {f"lyomenos-{r}" for r in ROLES}
            and len(packages) == len(ROLES), "unexpected workspace members")
    edges, dev = set(), set()
    for package in packages:
        role = package["name"].removeprefix("lyomenos-")
        manifest = ROOT / role / "Cargo.toml"
        require(Path(package["manifest_path"]).resolve() == manifest and not manifest.is_symlink(),
                f"unexpected source of {role}")
        require(all("custom-build" not in t["kind"] for t in package["targets"]), "build script")
        for dep in package["dependencies"]:
            name = dep["name"]
            require(not dep.get("rename") and dep["kind"] in (None, "dev"), f"unexpected dep {name}")
            if not name.startswith("lyomenos-"):
                require(name in EXTERNAL.get(role, set()) and not dep.get("path") and
                        dep.get("source") == "registry+https://github.com/rust-lang/crates.io-index",
                        f"external dependency {role} -> {name}")
                continue
            dst = name.removeprefix("lyomenos-")
            require(dst in ROLES and ROWS[ROLES.index(role)][ROLES.index(dst)] == "1",
                    f"forbidden dependency {role} -> {dst}")
            require(dep.get("path") and Path(dep["path"]).resolve() == ROOT / dst,
                    f"unexpected path for {dst}")
            (dev if dep["kind"] == "dev" else edges).add((role, dst))
    require(all(ROLES.index(a) > ROLES.index(b) for a, b in edges | dev), "not lower triangular")
    print(f"RUST_ROLES roles={len(packages)} runtime_edges={len(edges)} test_only={len(dev - edges)}",
          flush=True)


def main():
    metadata = json.loads(cargo("metadata", "--no-deps", "--format-version", "1", "--frozen"))
    audit(metadata)
    cargo("fmt", "--all", "--", "--check")
    cargo("clippy", "--workspace", "--all-targets", "--frozen", "--", "-D", "warnings")
    output = cargo("test", "--workspace", "--release", "--frozen", "--", "--color", "never")
    print(output, flush=True)
    passed = re.findall(r"^test (\S+) \.\.\. ok$", output, re.MULTILINE)
    require(set(passed) == TESTS and len(passed) == len(TESTS) and
            not re.search(r"\b[1-9][0-9]* (ignored|filtered out)\b", output), "test inventory drift")
    builds = cargo("build", "--release", "--frozen", "--message-format=json")
    programs = [p["executable"] for p in map(json.loads, builds.splitlines())
                if p["reason"] == "compiler-artifact" and p["target"]["name"] == "lyomenos-genesis"
                and p.get("executable")]
    require(len(programs) == 1, "expected a single Genesis executable")
    subprocess.run([sys.executable, "-ISB", "-X", "utf8", "-W", "error",
                    HERE / "compare_genesis.py", programs[0]], check=True, timeout=150, cwd=ROOT)
    print(f"RUST_GENESIS_OK tests={len(passed)}", flush=True)


if __name__ == "__main__":
    main()
