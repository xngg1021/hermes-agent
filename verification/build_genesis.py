"""Build the standalone, stdlib-only Genesis archive without invoking Hermes setup."""
import argparse
import hashlib
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from architecture.check_genesis import audit  # noqa: E402


def build(output: Path) -> str:
    if output.suffix != ".pyz":
        raise ValueError("choose a new .pyz output path")
    modules = audit(ROOT / "lyomenos")
    files = {"__main__.py": b"from lyomenos.bootstrap import main\nraise SystemExit(main())\n"}
    for module in sorted(modules):
        name = f"lyomenos/{module}.py"
        files[name] = (ROOT / name).read_bytes()
    for name in ("LICENSE", "LICENSE-APPLICATION.md", "LICENSE-HISTORY.md",
                 "SOURCE-LINEAGE.md", "SLL-APPLICATION.json", "LICENSES/MIT-NousResearch.txt"):
        files[name] = (ROOT / name).read_bytes()
    with ZipFile(output, "x") as archive:
        for name, payload in sorted(files.items()):
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, payload)
    return hashlib.sha256(output.read_bytes()).hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    print(build(parser.parse_args().output))
