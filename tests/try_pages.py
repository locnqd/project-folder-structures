"""Run the commands that are printed on the pages, in a real shell, in throwaway folders.

Usage: try_pages.py <bash|zsh|pwsh|powershell> <autocrlf: true|false> [parts] [kinds] [sets]
  parts  every page of a part: add, look, remove; and what happens in the wrong folder or with a file in the way
  kinds  every page of a kind, from an empty folder to the first commit
  sets   every part alone, every part missing, none, and all; then what the part "ci" would run on GitHub
It clones this repository, so it tries the last commit, not changes that are not committed.
"""

import os
import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402

SHELL, CRLF, WHAT = sys.argv[1], sys.argv[2], sys.argv[3:] or ["parts", "kinds", "sets"]
POWERSHELL = SHELL in ("powershell", "pwsh")
results: list[bool] = []


def run(line: str, cwd: Path, shell: str = SHELL) -> tuple[int, str]:
    call = [shell, "-NoProfile", "-Command", line + "; exit $LASTEXITCODE"] if shell in ("powershell", "pwsh") else [shell, "-c", line]
    try:
        done = subprocess.run(call, cwd=cwd, env=ENV, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return 124, f"no end after 300 seconds: {line}"
    return done.returncode, (done.stdout + done.stderr).strip("\r\n")


def note(name: str, good: bool, detail: str = "") -> bool:
    results.append(good)
    print(f"{'ok  ' if good else 'FAIL'} {name}{'' if good else ': ' + detail[-1500:]}", flush=True)
    return good


def blocks(page: str, kind: str = "shell") -> dict[str, list[str]]:
    """The code blocks of a page, by the heading above them."""
    found: dict[str, list[str]] = {}
    heading, inside, lines = "", "", []
    for line in page.splitlines():
        if line.strip().startswith("```"):
            if inside == kind:
                found.setdefault(heading, []).append("\n".join(lines))
            inside, lines = ("" if inside else line.strip()[3:]), []
        elif inside:
            lines.append(line)
        elif line.startswith("## "):
            heading = re.sub(r"^\d+\. ", "", line[3:])
    return found


def names(folder: Path) -> set[str]:
    return {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file() and ".git" not in p.relative_to(folder).parts}


def repository(name: str) -> Path:
    folder = BASE / name
    folder.mkdir(parents=True)
    run("git init -q", folder)
    return folder


def commit(folder: Path) -> tuple[int, str]:
    run("git add --all", folder)
    return run('git commit -q --allow-empty -m "state"', folder)


def fill_blanks(folder: Path) -> None:
    for name in names(folder):
        path = folder / name
        if "node_modules" not in name and ".venv" not in name and b"FILL_ME_IN" in path.read_bytes():
            path.write_bytes(re.sub(rb"FILL_ME_IN[^\r\n]*", b"My own words.", path.read_bytes()))


def try_part(part: str, eco: str | None) -> None:
    label = f"{part} {eco or ''}".strip()
    page = (ROOT / "parts" / part / f"{eco or 'README'}.md").read_text(encoding="utf-8")
    commands, printed = blocks(page), blocks(page, "text")
    [top], [clone] = commands["Go to the top folder of your project"], commands["Download the parts next to your project"]
    [look], [add], [remove] = commands["See what will be added"], commands["Add the files"], commands["Remove it again"]
    wanted = {line.split()[-1] for line in printed["See what will be added"][0].splitlines()}
    own = sorted(name for name in wanted if not name.startswith(".parts/"))

    home = BASE / f"part-{part}-{eco}"
    repo = repository(f"{home.name}/project")
    code, out = run(top, repo)
    note(f"{label}: top folder prints an empty line", code == 0 and out == "", out)
    code, out = run(clone, repo)
    note(f"{label}: download", code == 0, out)
    code, out = run(look, repo)
    note(f"{label}: preview prints what the page says and writes nothing", code == 0 and out.splitlines() == printed["See what will be added"][0].splitlines() and not names(repo), out)
    for folder in ("inside", "docs", ".github"):
        (repo / folder).mkdir()
        for line in (look, add):
            code, out = run(line.replace("../template-draft", "../../template-draft"), repo / folder)
            note(f"{label}: stops with an error inside {folder}/", code != 0 and "outside a repository" in out and not names(repo), out)
    code, out = run(add, repo)
    note(f"{label}: added whole and silent", code == 0 and out == "" and names(repo) == wanted, out)
    code, out = run(commands["Check the result"][0], repo)
    note(f"{label}: status shows A for each file", code == 0 and sorted(out.splitlines()) == sorted(f"A  {name}" for name in wanted), out)
    if "Fill in the blanks" in commands:
        [grep] = commands["Fill in the blanks"]
        before = run(grep, repo)
        fill_blanks(repo)
        after = run(grep, repo)
        note(f"{label}: blanks are shown until they are filled", before[0] == 0 and "FILL_ME_IN" in before[1] and after == (1, ""), f"{before} {after}")
        run("git checkout -q -- .", repo)
    else:
        note(f"{label}: no blank that the page is silent about", all(b"FILL_ME_IN" not in (repo / name).read_bytes() for name in wanted))
    commit(repo)
    code, out = run("git status --short", repo)
    note(f"{label}: clean after the commit", code == 0 and out == "", out)
    code, out = run(remove, repo)
    note(f"{label}: removed again", code == 0 and not names(repo), out)
    run("git reset -q --hard", repo)
    (repo / own[0]).write_text("mine\n")
    before = names(repo)
    code, out = run(remove, repo)
    note(f"{label}: a changed part is not removed", code != 0 and names(repo) == before and (repo / own[0]).read_text() == "mine\n", out)

    repo = repository(f"{home.name}/taken")
    (repo / own[0]).parent.mkdir(parents=True, exist_ok=True)
    (repo / own[0]).write_text("mine\n")
    for state in ("not committed", "committed"):
        code, out = run(add, repo)
        note(f"{label}: file in the way, {state}: refused, nothing added", code != 0 and "already exists in" in out and (repo / own[0]).read_text() == "mine\n" and names(repo) == {own[0]}, out)
        commit(repo)
    if len(own) > 1:
        code, out = run(commands["If something goes wrong"][0].strip(), repo)
        note(f"{label}: the other files without that one", code == 0 and names(repo) == wanted and (repo / own[0]).read_text() == "mine\n", out)

    if build.PARTS[part]["place"] == "package":
        repo = repository(f"{home.name}/mono")
        code, out = run(add.replace("--index", "--index --directory=packages/ui"), repo)
        note(f"{label}: into packages/ui", code == 0 and names(repo) == {f"packages/ui/{name}" for name in wanted}, out)
    receipt = tomllib.loads((repo.parent / "template-draft" / build.patch_name(part, eco)).read_text(encoding="utf-8").split(f"+++ b/.parts/{part}.toml", 1)[1].split("diff --git", 1)[0].split("@@\n", 1)[1].replace("\n+", "\n").removeprefix("+"))
    note(f"{label}: receipt names the files", sorted(receipt["files"]) == own)


def start(kind: str, eco: str, folder: Path) -> Path | None:
    """Step 1 of the page. Follows `cd` and returns the folder of the project."""
    page = (ROOT / "kinds" / f"{kind}-{eco}.md").read_text(encoding="utf-8")
    for line in blocks(page)["Create the project"]:
        code, out = run(line, folder)
        if not note(f"{kind} {eco}: {line}", code == 0, out):
            return None
        folder = folder / line[3:] if line.startswith("cd ") else folder
    return folder


def try_kind(kind: str, eco: str) -> None:
    label = f"{kind} {eco}"
    page = (ROOT / "kinds" / f"{kind}-{eco}.md").read_text(encoding="utf-8")
    commands, printed = blocks(page), blocks(page, "text")
    home = BASE / f"kind-{kind}-{eco}"
    home.mkdir()
    project = start(kind, eco, home)
    if not project:
        return
    for heading in ("Download the parts next to your project", "See what will be added", "Add the files"):
        [line] = commands[heading]
        code, out = run(line, project)
        good = code == 0 and (heading != "See what will be added" or out.splitlines() == printed[heading][-1].splitlines()) and (heading != "Add the files" or out == "")
        if not note(f"{label}: {heading}", good, out):
            return
    [grep] = commands["Fill in the blanks"]
    before = run(grep, project)
    fill_blanks(project)
    after = run(grep, project)
    note(f"{label}: blanks are shown until they are filled", before[0] == 0 and after == (1, ""), f"{before} {after}")
    [test] = commands["Check the result"]
    code, out = run(test, project)
    note(f"{label}: {test}", code == 0 and build.ECOSYSTEMS[eco]["test_tool"]["passed"] in out, out)
    for line in commands["Next"]:
        code, out = run(line, project)
        note(f"{label}: {line}", code == 0, out)
    code, out = run("git status --short", project)
    note(f"{label}: nothing left over after the commit", code == 0 and out == "", out)
    code, out = run("git ls-files", project)
    note(f"{label}: only a few files in the commit", code == 0 and len(out.splitlines()) < 40, out)
    text = run("git grep -n example.invalid", project)
    note(f"{label}: no email address in the project", text == (1, ""), text[1])


def try_sets(kind: str, eco: str) -> None:
    """One project, into which each set of parts goes and out of which it comes again."""
    home = BASE / f"sets-{kind}-{eco}"
    home.mkdir()
    project = start(kind, eco, home)
    if not project:
        return
    run(f"git clone -q {build.SOURCE} {build.NEAR}", project)
    (project / ".git" / "info" / "exclude").write_text("node_modules/\ndist/\n.venv/\n__pycache__/\n.pytest_cache/\n")
    commit(project)
    ticked, listed = build.kind_parts(kind, eco)
    parts, data = [*ticked, *listed], build.ECOSYSTEMS[eco]
    sets = {"none": [], "all": parts, "ticked": ticked}
    sets |= {f"only {part[0]}": [part] for part in parts} | {f"all but {part[0]}": [p for p in parts if p != part] for part in parts}
    for name, chosen in sets.items():
        paths = " ".join(f"{build.NEAR}/{build.patch_name(*part)}" for part in chosen)
        ids, trouble = {part[0] for part in chosen}, []
        for line in [f"{build.APPLY} --check {paths}", f"{build.APPLY} {paths}"] if chosen else []:
            code, out = run(line, project)
            trouble += [out] if code else []
        workflow = project / ".github" / "workflows" / "check.yml"
        lines = re.findall(r"^ +- run: (.+)$", workflow.read_text(encoding="utf-8"), re.M) if "ci" in ids else [data["commands"]["build"]]
        if "ci" in ids and len(lines) < 2:
            trouble.append("found no commands in check.yml")
        if ids & {"first-test", "example"}:
            lines.append(data["commands"]["test"])
        for line in lines:
            if line.startswith("pipx ") and not os.environ.get("CI"):
                continue  # installs a tool for the whole computer
            code, out = run(line, project, "bash")  # GitHub runs the lines of a workflow in bash
            trouble += [f"{line}: {out}"] if code else []
        code, out = run(f"{build.APPLY} --reverse {paths}" if chosen else "git status", project)
        trouble += [out] if code else []
        code, out = run("git status --short", project)
        trouble += [f"left over: {out}"] if out else []
        note(f"{kind} {eco}, {name}: {len(lines)} commands", not trouble, "\n".join(trouble))


def main() -> int:
    global BASE, ENV
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temporary:
        BASE = Path(temporary).resolve()
        config = BASE / "gitconfig"
        config.write_text(f'[user]\n\tname = t\n\temail = t@example.invalid\n[core]\n\tautocrlf = {CRLF}\n[safe]\n\tdirectory = *\n[url "{ROOT.as_uri()}"]\n\tinsteadOf = {build.SOURCE}\n', encoding="utf-8")
        ENV = {**os.environ, "GIT_CONFIG_GLOBAL": str(config), "GIT_CONFIG_NOSYSTEM": "1", "NO_COLOR": "1"}
        for key in ("VIRTUAL_ENV", "FORCE_COLOR"):
            ENV.pop(key, None)
        if "parts" in WHAT:
            for part in build.PARTS:
                for eco in build.ecosystems_of(part):
                    try_part(part, eco)
        for name, attempt in (("kinds", try_kind), ("sets", try_sets)):
            for kind in build.KINDS if name in WHAT else []:
                for eco in build.ECOSYSTEMS:
                    if kind in build.ECOSYSTEMS[eco]:
                        attempt(kind, eco)
    print(f"{SHELL} autocrlf={CRLF} {' '.join(WHAT)}: {sum(results)} of {len(results)} passed")
    return 0 if results and all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
