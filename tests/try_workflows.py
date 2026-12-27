"""Check the workflow files, those in the patches and our own: actionlint reads them, and each action must exist.

actionlint does not look on GitHub for an action, so a tag that does not exist passes there. Git asks for it here.
"""

import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLACE = ".github/workflows/"


def workflows(folder: Path) -> list[Path]:
    """Place each patch that holds a workflow in a folder of its own."""
    found = sorted((ROOT / PLACE).glob("*.y*ml"))
    for number, patch in enumerate(sorted((ROOT / "patches").rglob("*.patch"))):
        if f"+++ b/{PLACE}" in patch.read_text(encoding="utf-8"):
            target = folder / f"{number}-{patch.parent.name}-{patch.stem}"
            target.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=target, check=True)
            subprocess.run(["git", "apply", str(patch)], cwd=target, check=True)
            for path in sorted((target / PLACE).glob("*.y*ml")):  # the page lets the reader delete whole steps
                top, *steps = re.split(r"(?m)^(?=      - )", path.read_text(encoding="utf-8"))
                for one in range(len(steps)):
                    path.with_name(f"without-{one + 1}.yml").write_text("".join([top, *steps[:one], *steps[one + 1:]]), encoding="utf-8")
            found += sorted((target / PLACE).glob("*.y*ml"))
    return found


def missing(action: str) -> str:
    """Why this action cannot be used, or nothing."""
    name, at, version = action.partition("@")
    if action.startswith("./"):
        return ""
    if not at:
        return "names no version"
    repository = "https://github.com/" + "/".join(name.split("/")[:2])
    asked = subprocess.run(["git", "ls-remote", "--exit-code", repository, f"refs/tags/{version}", f"refs/heads/{version}"], capture_output=True, text=True)
    return "" if asked.returncode == 0 else f"GitHub has no tag or branch of that name {asked.stderr.strip()}".strip()


def main() -> int:
    bad = 0
    with tempfile.TemporaryDirectory() as temporary:
        files = workflows(Path(temporary).resolve())
        actions = set()
        for path in files:
            label = path.relative_to(ROOT if path.is_relative_to(ROOT) else Path(temporary).resolve()).as_posix()
            done = subprocess.run(["actionlint", "-no-color", str(path)], capture_output=True, text=True)
            bad += done.returncode != 0
            print(f"{'ok  ' if done.returncode == 0 else 'FAIL'} {label}\n{done.stdout}{done.stderr}".rstrip())
            actions |= set(re.findall(r"^\s*(?:- )?uses:\s*[\"']?([^\s\"'#]+)", path.read_text(encoding="utf-8"), re.M))
        for action in sorted(actions):
            why = missing(action)
            bad += bool(why)
            print(f"{'FAIL' if why else 'ok  '} {action} {why}".rstrip())
    if len(files) < 2 or not actions:
        print("FAIL found no workflow in the patches, or no action")
        return 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
