"""Run the commands that are printed on the pages, in a real shell, in throwaway folders.

Usage: try_pages.py <bash|zsh|pwsh|powershell> <autocrlf: true|false> [shell] [parts] [kinds] [choices]
  shell  the way in which this script calls the shell: a command that fails must be seen
  parts  every page of a part or a set: add, look, remove; and what happens in the wrong folder or with a file in the way
  kinds  every page of a kind, from an empty folder to the first commit: as printed, and each way that the page
         offers to leave something out or to do it differently
  choices  every part alone, every part missing, none, and all; then what the part "ci" would run on GitHub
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

SHELL, CRLF, WHAT = sys.argv[1], sys.argv[2], sys.argv[3:] or ["shell", "parts", "kinds", "choices"]
POWERSHELL = SHELL in ("powershell", "pwsh")
results: list[bool] = []


def run(line: str, cwd: Path, shell: str = SHELL) -> tuple[int, str]:
    # PowerShell: a program sets $LASTEXITCODE, a command of its own such as cd only $?, an unknown name stops at once.
    caught = f"$ErrorActionPreference = 'Stop'; {line}; $good = $?; if ($LASTEXITCODE) {{ exit $LASTEXITCODE }}; if (-not $good) {{ exit 1 }}; exit 0"
    call = [shell, "-NoProfile", "-Command", caught] if shell in ("powershell", "pwsh") else [shell, "-c", line]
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


def for_reader(page: str, heading: str, chosen: set[str], kind: str = "shell") -> list[str]:
    """The blocks below a heading that a reader with these parts uses: the line before a block may set a condition."""
    section = re.split(r"^## (?:\d+\. )?", page, flags=re.M)
    [body] = [part for part in section if part.startswith(heading + "\n")]
    used = []
    for before, name, code in re.findall(r"^([^\n]+)\n\n```(\w+)\n(.*?)\n```$", body, re.M | re.S):
        condition = re.match(r"Only if you take (none of )?((?:`[\w-]+`(?:, | or | and )?)+): ", before)
        assert condition or not before.startswith("Only if"), f"a condition that this script does not understand: {before}"
        fits = True
        if condition:
            named = set(re.findall(r"`([\w-]+)`", condition[2]))
            fits = not named & chosen if condition[1] else named <= chosen if " and " in condition[2] else bool(named & chosen)
        if fits and name == kind:
            used.append(code)
    return used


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


def try_shell() -> None:
    for line in ("cd no-such-folder", "no-such-command", "git no-such-command"):
        note(f"{SHELL}: sees that `{line}` fails", run(line, BASE)[0] != 0)
    note(f"{SHELL}: sees that `git --version` works", run("git --version", BASE)[0] == 0)


def try_part(label: str, path: str, parts: list[build.Key]) -> None:
    """A page that adds one part, or a set of several."""
    page = (ROOT / path).read_text(encoding="utf-8")
    commands, printed = blocks(page), blocks(page, "text")
    [top], [clone] = commands["Go to the top folder of your project"], commands["Download the parts next to your project"]
    [look], [add] = commands["See what will be added"], commands["Add the files"]
    wanted = {line.split()[-1] for line in printed["See what will be added"][0].splitlines()}
    own = sorted(name for name in wanted if not name.startswith(".parts/"))

    home = BASE / re.sub(r"\W+", "-", f"part {label}")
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
    for heading in commands:
        for line in printed.get(heading, []) if heading.startswith("Add a line to") else []:
            raise AssertionError(f"{heading} holds a command: {line}")
    if any(heading.startswith("Add a line to `.gitignore`") for heading in printed):
        [line] = printed["Add a line to `.gitignore`"]
        (repo / ".gitignore").write_text(line + "\n")
        check = commands["Check the result"][1]
        note(f"{label}: {check}", run(check, repo)[0] == 0)
        (repo / ".gitignore").unlink()
    commit(repo)
    code, out = run("git status --short", repo)
    note(f"{label}: clean after the commit", code == 0 and out == "", out)
    if len(parts) > 1:
        (repo / own[-1]).write_text("mine\n")
        for name in own[:-1]:
            (repo / name).unlink()
        for name in wanted - set(own):
            (repo / name).unlink()
        commit(repo)
        code, out = run(look, repo)
        note(f"{label}: with a file in the way the preview shows an error and writes nothing", code != 0 and "already exists in" in out and names(repo) == {own[-1]}, out)
        return
    [(part, eco)] = parts
    [remove] = commands["Remove it again"]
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
        # The worst case: the file of the reader is the same as ours, so that Git would remove it without a word.
        ours = run(f"git --git-dir=../template-draft/.git show HEAD:{build.sources(part, eco)[own[0]][0].relative_to(ROOT).as_posix()}", repo)
        (repo / own[0]).write_bytes(build.fill(ours[1], eco, "").encode() + b"\n")
        commit(repo)
        leave = commands["If something goes wrong"][0].strip()
        code, out = run(leave, repo)
        note(f"{label}: the other files without that one, and no note that is not true", code == 0 and names(repo) == {*own}, out)
        commit(repo)
        code, out = run(remove, repo)
        note(f"{label}: removing it without --exclude stops and keeps the file of the reader", code != 0 and names(repo) == {*own}, out)
        words = " ".join(re.findall(r"--exclude=\S+", leave))
        code, out = run(remove.replace("--index", f"--index {words}"), repo)
        note(f"{label}: removing it with --exclude keeps the file of the reader", code == 0 and names(repo) == {own[0]}, out)

    if build.PARTS[part]["place"] == "package":
        repo = repository(f"{home.name}/mono")
        code, out = run(add.replace("--index", "--index --directory=packages/ui"), repo)
        note(f"{label}: into packages/ui", code == 0 and names(repo) == {f"packages/ui/{name}" for name in wanted}, out)
    receipt = tomllib.loads((repo.parent / "template-draft" / build.patch_name(part, eco)).read_text(encoding="utf-8").split(f"+++ b/.parts/{part}.toml", 1)[1].split("diff --git", 1)[0].split("@@\n", 1)[1].replace("\n+", "\n").removeprefix("+"))
    note(f"{label}: receipt names the files", sorted(receipt["files"]) == own)


def start(kind: str, eco: str, folder: Path, chosen: set[str], label: str, change=lambda line: line) -> Path | None:
    """The page until the project exists. Follows `cd` and returns the folder of the project."""
    page = (ROOT / "kinds" / f"{kind}-{eco}.md").read_text(encoding="utf-8")
    [top] = for_reader(page, "Choose the folder", chosen)
    code, out = run(top, folder)
    if not note(f"{label}: outside a repository the check says so", code != 0 and "not a git repository" in out, out):
        return None
    for line in map(change, for_reader(page, "Create the project", chosen)):
        code, out = run(line, folder)
        if not note(f"{label}: {line}", code == 0, out):
            return None
        folder = folder / line[3:] if line.startswith("cd ") else folder
    return folder


def try_inside(kind: str, eco: str) -> None:
    """In a folder of a Git repository, the page shows the reader a folder and says stop."""
    page = (ROOT / "kinds" / f"{kind}-{eco}.md").read_text(encoding="utf-8")
    folder = repository(f"inside-{kind}-{eco}") / "projects"
    folder.mkdir()
    code, out = run(for_reader(page, "Choose the folder", set())[0], folder)
    note(f"{kind} {eco}: inside a repository the check shows its folder", code == 0 and f"inside-{kind}-{eco}" in out, out)


def try_kind(kind: str, eco: str) -> None:
    try_inside(kind, eco)
    ticked, listed = (build.here(build.KINDS[kind][key], eco) for key in ("ticked", "listed"))
    ids = {part for part, _ in ticked}
    page = (ROOT / "kinds" / f"{kind}-{eco}.md").read_text(encoding="utf-8")
    without_tests = {part for part in ids if not {"tests", "test_tool"} & set(build.PARTS[part])}
    walk(kind, eco, "as printed", ids)
    walk(kind, eco, "no tests", without_tests)
    walk(kind, eco, "only ci", {"ci"})
    walk(kind, eco, "no AGENTS.md, all others", {part for part, _ in [*ticked, *listed]} - {"agents-file"})
    walk(kind, eco, "all parts", {part for part, _ in [*ticked, *listed]})
    walk(kind, eco, "no part at all", set())
    ways = [line for line in re.split(r"^## ", page, flags=re.M)[4].splitlines() if line.startswith("- ") and re.search("write `[^`]+` instead of|also run", line)]
    assert "Create the project" in re.split(r"^## ", page, flags=re.M)[4]
    note(f"{kind} {eco}: the page offers another way", bool(ways))
    for line in ways:
        walk(kind, eco, line[2:].split(",")[0], ids, line)


def walk(kind: str, eco: str, way: str, chosen: set[str], note_line: str = "") -> None:
    """Follow the page from an empty folder with these parts, and with one of the hints below step 2 if there is one."""
    label = f"{kind} {eco}, {way}"
    page = (ROOT / "kinds" / f"{kind}-{eco}.md").read_text(encoding="utf-8")
    home = BASE / f"kind-{sum(1 for _ in BASE.iterdir())}"
    home.mkdir()
    instead = re.search(r"write `([^`]+)` instead of `([^`]+)`", note_line)
    project = start(kind, eco, home, chosen, label, lambda line: line.replace(instead[2], instead[1]) if instead else line)
    if not project:
        return
    for line in re.findall(r"also run `([^`]+)`", note_line):
        code, out = run(line, project)
        note(f"{label}: {line}", code == 0, out)
    for first, name in re.findall(r"write `([^`]+)` as the first line of `([^`]+)`", note_line):
        (project / name).write_text(first + "\n" + (project / name).read_text(encoding="utf-8"), encoding="utf-8")
    [clone], [look], [add] = (for_reader(page, heading, chosen) for heading in ("Download the parts next to your project", "See what will be added", "Add the files"))
    ticked = re.findall(r"\S+\.patch", look)
    more = blocks(page, "text")["See what will be added"][0].split() if len(blocks(page, "text")["See what will be added"]) > 1 else []
    names_of = {path: Path(path).stem for path in [*ticked, *more]}
    for path in ticked:  # the reader deletes the names of the parts to leave out, and adds others at the end
        if names_of[path] not in chosen:
            look, add = look.replace(" " + path, ""), add.replace(" " + path, "")
    for path in more:
        if names_of[path] in chosen:
            look, add = f"{look} {path}", f"{add} {path}"
    note(f"{label}: every part has a name to add", chosen <= set(names_of.values()))
    if chosen:
        code, out = run(clone, project)
        note(f"{label}: download", code == 0, out)
        code, out = run(look, project)
        shown = out.splitlines() == blocks(page, "text")["See what will be added"][-1].splitlines()
        note(f"{label}: preview", code == 0 and (shown if way == "as printed" else "create mode" in out), out)
        code, out = run(add, project)
        if not note(f"{label}: files added", code == 0 and out == "", out):
            return
    before = b"FILL_ME_IN" in b"".join((project / name).read_bytes() for name in names(project) if "node_modules" not in name and ".venv" not in name)
    grep = for_reader(page, "Fill in the blanks", chosen)
    note(f"{label}: the page asks for blanks only if there are some", bool(grep) == before)
    for line in grep:
        shown, _ = run(line, project), fill_blanks(project)
        after = run(line, project)
        note(f"{label}: blanks are shown until they are filled", shown[0] == 0 and after == (1, ""), f"{shown} {after}")
    rows = for_reader(page, "Fill in the blanks", chosen, "text")
    note(f"{label}: a row for AGENTS.md only if it is there", bool(rows) == ({"decisions", "agents-file"} <= chosen) and (not rows or "## Where new things go" in (project / "AGENTS.md").read_text(encoding="utf-8")))
    note(f"{label}: AGENTS.md only if it was chosen", (project / "AGENTS.md").exists() == ("agents-file" in chosen))
    checks = for_reader(page, "Check the result", chosen)
    note(f"{label}: one check at the end", len(checks) == 1, str(checks))
    tests = any("tests" in build.PARTS[part] for part in chosen)
    for line in checks:
        code, out = run(line, project)
        note(f"{label}: {line}", code == 0 and (not tests or build.ECOSYSTEMS[eco]["test_tool"]["passed"] in out), out)
    for hint in re.findall(r"Try it at the end with (.+)$", note_line):
        for line in re.findall(r"`([^`]+)`", hint):
            code, out = run(line, project)
            note(f"{label}: {line}", code == 0, out)
    if "gitignore" not in chosen and "gitignore" in {part for part, _ in build.here(build.KINDS[kind]["ticked"], eco)}:
        return  # the page warns that the first commit then holds every installed package
    for line in for_reader(page, "Next", chosen):
        code, out = run(line, project)
        note(f"{label}: {line}", code == 0, out)
    code, out = run("git status --short", project)
    note(f"{label}: nothing left over after the commit", code == 0 and out == "", out)
    code, out = run("git ls-files", project)
    note(f"{label}: only a few files in the commit", code == 0 and len(out.splitlines()) < 50, out)
    found = run("git grep -n example.invalid", project)
    note(f"{label}: no email address in the project", found == (1, ""), found[1])


def try_choices(kind: str, eco: str) -> None:
    """One project, into which each set of parts goes and out of which it comes again."""
    home = BASE / f"choices-{kind}-{eco}"
    home.mkdir()
    project = start(kind, eco, home, {"first-test"}, f"{kind} {eco}")
    if not project:
        return
    run(f"git clone -q {build.SOURCE} {build.NEAR}", project)
    (project / ".git" / "info" / "exclude").write_text("node_modules/\ndist/\n.venv/\n__pycache__/\n.pytest_cache/\n")
    commit(project)
    ticked, listed = (build.here(build.KINDS[kind][key], eco) for key in ("ticked", "listed"))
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
        if "example" in ids:
            [example] = [name for name in names(project) if name.startswith("examples/")]
            lines.append(data["commands"]["run"].replace("FILE_NAME", example))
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
        if "shell" in WHAT:
            try_shell()
        if "parts" in WHAT:
            for part in build.PARTS:
                for eco in build.ecosystems_of(part):
                    try_part(f"{part} {eco or ''}".strip(), build.page_name(part, eco), [(part, eco)])
            for name, data in build.SETS.items():
                try_part(f"set {name}", f"sets/{name}.md", build.here(data["parts"], None))
        for name, attempt in (("kinds", try_kind), ("choices", try_choices)):
            for kind in build.KINDS if name in WHAT else []:
                for eco in build.ECOSYSTEMS:
                    if kind in build.ECOSYSTEMS[eco]:
                        attempt(kind, eco)
    print(f"{SHELL} autocrlf={CRLF} {' '.join(WHAT)}: {sum(results)} of {len(results)} passed")
    return 0 if results and all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
