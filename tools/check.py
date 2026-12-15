"""check.py: the repo's one-command check (tests + text lint). The pre-commit hook runs this.

    python -X utf8 tools/check.py

Exit 0 only when the unit tests pass and, once script/ has text, batches.py lint passes."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "script"


def run(cmd):
    print("+", " ".join(cmd), flush=True)
    return subprocess.call(cmd, cwd=ROOT)


def main():
    failed = 0
    tests = ROOT / "tests"
    if tests.is_dir() and any(tests.rglob("test*.py")):
        if run([sys.executable, "-X", "utf8", "-m", "unittest", "discover", "-s", "tests", "-t", "."]):
            failed = 1
    if SCRIPT.is_dir() and any(SCRIPT.rglob("*.*")):
        # `check` validates every shipped English line; `lint` also fails untranslated pages and is the
        # release/full-check gate once translation is complete (see AGENTS.md / docs/status.md).
        if run([sys.executable, "-X", "utf8", "tools/batches.py", "check"]):
            failed = 1
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
