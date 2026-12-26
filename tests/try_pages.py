"""Run the commands that are printed on the pages, in a real shell, in throwaway folders.

Usage: try_pages.py <bash|zsh|pwsh|powershell> <autocrlf: true|false> [shell] [parts] [kinds] [choices]
  shell  the way in which this script calls the shell: a command that fails must be seen
  parts  every page of a part or a set: add, look, remove; and what happens in the wrong folder or with a file in the way
  kinds  every page of a kind, from an empty folder to the first commit: as printed, and each way that the page
         offers to leave something out or to do it differently
  choices  every part alone, every part missing, none, and all; then what the part "ci" would run on GitHub
The steps come from tools/build.py, which also writes the pages, so no trial depends on the wording of a page.
It clones this repository, so it tries the last commit, not changes that are not committed.
"""

import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402

SHELL, CRLF, WHAT = sys.argv[1], sys.argv[2], sys.argv[3:] or ["shell", "parts", "kinds", "choices"]
POWERSHELL = SHELL in ("powershell", "pwsh")
results: list[bool] = []
LOOSE = "notes.txt"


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


def commands(page: str) -> list[str]:
    """The commands in the code blocks of a page, in their order."""
    return [line.strip() for block in re.findall(r"^ *```shell\n(.*?)^ *```$", page, re.M | re.S) for line in block.splitlines()]


def names(folder: Path) -> set[str]:
    """All files but LOOSE, for which loose_kept() looks."""
    return {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file() and ".git" not in p.relative_to(folder).parts} - {LOOSE}


def new_folder(name: str) -> Path:
    folder = BASE / re.sub(r"\W+", "-", name)
    folder.mkdir(parents=True)
    return folder


def repository(folder: Path) -> Path:
    folder.mkdir(parents=True)
    run("git init -q", folder)
    return folder


def own_project(folder: Path) -> Path:
    """A repository in which the reader has a file that has nothing to do with the parts, and is not in Git."""
    repository(folder)
    (folder / LOOSE).write_text("mine\n")
    return folder


def status(folder: Path) -> list[str]:
    """What Git shows, without the line for LOOSE."""
    return [line for line in run("git status --short", folder)[1].splitlines() if line != f"?? {LOOSE}"]


def loose_kept(label: str, folder: Path) -> None:
    out = run("git status --short", folder)[1]
    note(f"{label}: the loose file of the reader is as it was, and not chosen", (folder / LOOSE).read_text() == "mine\n" and f"?? {LOOSE}" in out.splitlines(), out)


def commit(folder: Path) -> None:
    run("git add --all", folder)
    run(f"git rm -q --cached --ignore-unmatch {LOOSE}", folder)
    code, out = run('git commit -q --allow-empty -m "state"', folder)
    assert code == 0, out


def clean(folder: Path) -> bool:
    return run("git status --short", folder) == (0, "")


def fill_blanks(folder: Path) -> None:
    for name in run("git ls-files", folder)[1].splitlines():
        path = folder / name
        if b"FILL_ME_IN" in path.read_bytes():
            path.write_bytes(re.sub(rb"FILL_ME_IN[^\r\n]*", b"My own words.", path.read_bytes()))


def edit(item: build.Edit, folder: Path) -> bool:
    """Do by hand what the page says."""
    path = folder / item.file
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    if not item.add and not item.drop:
        done = bool(lines)
        lines = lines[:-1]  # any change will do
    elif item.drop:
        kept = [line for line in lines if not line.startswith(f"| {item.drop} |")]
        done = len(lines) - len(kept) == 2
        lines = kept
    elif item.under:
        done = f"## {item.under}" in lines
        place = next((number for number in range(lines.index(f"## {item.under}") + 1, len(lines)) if lines[number].startswith("|---")), 0) if done else 0
        lines.insert(place + 1, item.add)
    else:
        done = True
        lines.append(item.add)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return done


def with_parts(item: build.Do, chosen: set[build.Take]) -> str:
    """The command with the names of these parts: the reader deletes some, and adds others at the end."""
    line = item.run
    for take in set(item.takes) - chosen:
        line = line.replace(f" {take.near}", "")
    return " ".join([line, *[take.near for take in item.more if take in chosen]])


def follow(label: str, item: build.Do, folder: Path, chosen: set[build.Take], line: str = "") -> bool:
    """Run one command of a page and check each claim that the page makes about it."""
    line = line or with_parts(item, chosen)
    code, out = run(line, folder)
    good = (code != 0) == item.fails and item.sees in out and not (item.silent and out)
    if item.prints:
        used = [take for take in (*item.takes, *item.more) if take in chosen]
        good = good and out.splitlines() == [text.strip("\n") for text in build.preview(used, PATCHES)]
    return note(f"{label}: {line}", good, out)


def by_key(sections: list[build.Section]) -> dict[str, list]:
    return {section.key: section.items for section in sections}


def same_commands(label: str, path: str, sections: list[build.Section]) -> None:
    """The trials follow the steps from build.py, so the page has to print exactly those."""
    page = (ROOT / path).read_text(encoding="utf-8")
    note(f"{label}: the page prints the commands that are tried", commands(page) == [item.run for section in sections for item in section.items if isinstance(item, build.Do)])


def try_shell() -> None:
    for line in ("cd no-such-folder", "no-such-command", "git no-such-command"):
        note(f"{SHELL}: sees that `{line}` fails", run(line, BASE)[0] != 0)
    note(f"{SHELL}: sees that `git --version` works", run("git --version", BASE)[0] == 0)


def may_start(folder: Path) -> bool:
    """The page starts from saved work: only loose files, which Git marks with ??, may be there."""
    code, out = run(build.START, folder)
    return code == 0 and all(line.startswith("??") for line in out.splitlines())


def try_start() -> None:
    """The page stops at work of the reader that is not saved, of whatever kind."""
    for what, lines in {
        "changed": [], "chosen": ["git add own.txt"], "half chosen": ["git add own.txt", "+"], "renamed": ["git reset -q --hard", "git mv own.txt new.txt"], "deleted": ["git rm -q -f own.txt"],
    }.items():
        repo = own_project(new_folder(f"start {what}") / "project")
        (repo / "own.txt").write_text("own\n")
        commit(repo)
        note(f"start, {what}: goes on before", may_start(repo))
        (repo / "own.txt").write_text("changed\n")
        for line in lines:
            if line == "+":
                (repo / "own.txt").write_text("changed again\n")
            else:
                run(line, repo)
        note(f"start, {what}: stops", not may_start(repo), run(build.START, repo)[1])
    (repo / "packages" / "ui").mkdir(parents=True)
    (repo / "packages" / "ui" / ".gitignore").write_text("mine\n")
    note("start: shows a loose file in a new folder by its name", "?? packages/ui/.gitignore" in run(build.START, repo)[1])


def try_kept_env() -> None:
    """Git already keeps a .env: the commands of the page take it out of Git, and print none of its contents."""
    for folder in ("", "packages/ui"):
        repo = own_project(new_folder(f"kept env {folder}") / "project")
        place = repo / folder
        place.mkdir(parents=True, exist_ok=True)
        (place / ".env").write_text("KEY=hidden-words\n")
        commit(repo)
        needs = build.say(build.Take("env-example", None), "needs")
        note(f"kept .env {folder}: the page sees it", run(re.findall(r"`(git ls-files [^`]*)`", needs)[0], place) == (0, ".env"))
        (place / ".gitignore").write_text(".env\n")
        out = ""
        for line in [*re.findall(r"`(git (?:add|rm) [^`]*)`", needs), build.CHOSEN, "git commit -m state"]:
            code, more = run(line, place)
            note(f"kept .env {folder}: {line}", code == 0, more)
            out += more
        note(f"kept .env {folder}: its contents are not printed", "hidden-words" not in out, out)
        note(f"kept .env {folder}: the page does not promise a line for a .gitignore that is saved already", "before `.gitignore` if you changed it" in by_key(build.part_sections([build.Take("env-example", None)], PATCHES))["check"][0].after)
        note(f"kept .env {folder}: out of Git, still there, and nothing is left to save", run("git ls-files", repo)[1] == (f"{folder}/" if folder else "") + ".gitignore" and (place / ".env").is_file() and not status(repo), out)


def try_loose_env() -> None:
    """The reader has a .env that is not in Git. No command of the page chooses it."""
    repo = own_project(new_folder("loose env") / "project")
    (repo / ".env").write_text("KEY=hidden-words\n")
    note("loose .env: may stay at the start", may_start(repo) and "?? .env" in status(repo))
    for section in build.part_sections([build.Take("env-example", None)], PATCHES):
        for item in section.items if section.step else []:
            if isinstance(item, build.Edit):
                edit(item, repo)
                continue
            if not isinstance(item, build.Do):
                continue
            code, out = run(item.run, repo)
            chosen = run("git ls-files", repo)[1].splitlines()
            note(f"loose .env: {item.run}", code == 0 and ".env" not in chosen and "hidden-words" not in out, out)
            if "FILL_ME_IN" in item.run:
                fill_blanks(repo)
    note("loose .env: is as it was", (repo / ".env").read_text() == "KEY=hidden-words\n" and ".env.example" in chosen, str(chosen))


def try_contributing() -> None:
    """Somebody follows the delivered CONTRIBUTING.md with a new folder that holds code and a .env."""
    page = (ROOT / "parts/contributing/files/CONTRIBUTING.md").read_text(encoding="utf-8")
    lines = commands(page.split("## Send a change")[1].split("## Remove")[0])
    look, add = [next(line for line in lines if line.startswith(f"git {word}")) for word in ("status", "add")]
    repo = own_project(new_folder("contributing change") / "project")
    commit(repo)
    (repo / "api").mkdir()
    (repo / "api" / "main.py").write_text("one = 1\n")
    (repo / "api" / ".env").write_text("KEY=hidden-words\n")
    code, out = run(look, repo)
    note(f"CONTRIBUTING.md: {look} shows each file of a new folder", code == 0 and {"?? api/.env", "?? api/main.py"} <= set(out.splitlines()), out)
    between = page.split(look)[1].split(add)[0]
    note("CONTRIBUTING.md: tells the reader to stop at a .env before anything is chosen", "**Stop if you see a file that holds a secret,** such as `.env`" in between)
    (repo / "api" / ".env").unlink()
    listed = {line[3:] for line in run(look, repo)[1].splitlines()}
    code, out = run(add, repo)
    note(f"CONTRIBUTING.md: {add} takes the files of the list", code == 0 and set(run("git diff --cached --name-only", repo)[1].splitlines()) == listed, out)


def try_ignored() -> None:
    """Git ignores a file of the reader that a command of the page names. Git says why, and the page explains those words."""
    for part, name in {"decisions": "AGENTS.md", "changelog": "docs/releasing.md"}.items():
        steps = by_key(build.part_sections([build.Take(part, None)], PATCHES))
        repo = own_project(new_folder(f"ignored {part}") / "project")
        (repo / ".gitignore").write_text(f"{name}\n")
        commit(repo)
        (repo / name).parent.mkdir(exist_ok=True)
        (repo / name).write_text("mine\n")
        note(f"ignored {name}: may start", may_start(repo))
        run(steps["clone"][0].run, repo)
        [add] = steps["add"]
        if name in build.own_files(PATCHES[part, None]):
            add = add._replace(run=add.run.replace("--index", f"--index --exclude={name}"))
        code, out = run(add.run, repo)
        note(f"ignored {name}: {add.run}", code == 0, out)
        [choose] = [item for items in steps.values() for item in items if isinstance(item, build.Do) and item.run == f"git add {name}"]
        code, out = run(choose.run, repo)
        known = re.search(r"`(ignored by [^`]*)`", " ".join(item for item in steps["wrong"] if isinstance(item, str)))
        note(f"ignored {name}: {choose.run} fails with words that the page explains", code != 0 and known is not None and known[1] in out, out)
        note(f"ignored {name}: as it was, and not in the next commit", (repo / name).read_text() == "mine\n" and name not in run("git ls-files", repo)[1].splitlines())


def try_part(label: str, path: str, takes: list[build.Take]) -> None:
    """A page that adds one part, or a set of several, to a project."""
    sections = build.part_sections(takes, PATCHES)
    same_commands(label, path, sections)
    steps, chosen = by_key(sections), set(takes)
    [look, _], [add] = steps["look"], steps["add"]
    own = sorted(name for take in takes for name in build.own_files(PATCHES[take.key]))
    wanted = {*own, *[f".parts/{take.part}.toml" for take in takes]}
    home = new_folder(f"part {label}")
    repo = own_project(home / "project")
    before = names(repo)
    note(f"{label}: starts from saved work, and a loose file may stay", f"`{build.START}`" in steps["before"][1] and may_start(repo))
    page = (ROOT / path).read_text(encoding="utf-8")
    note(f"{label}: tells nobody to commit a .env", "but never `.env`." in steps["before"][1] and "this page names" not in page)
    edited = {item.file for section in sections for item in section.items if isinstance(item, build.Edit) and section.key.startswith("shared")}
    note(f"{label}: names each file of the reader that it changes", all(f"`{file}`" in steps["before"][1] for file in edited))

    for section in sections[1:]:
        if not section.step or section.key == "check":
            continue
        if section.key == "add":
            note(f"{label}: nothing written before step {section.title}", names(repo) == before)
            for folder in ("inside", "docs", ".github"):
                (repo / folder).mkdir()
                for item in (look, add):
                    code, out = run(item.run.replace(build.NEAR, f"../{build.NEAR}"), repo / folder)
                    note(f"{label}: stops with an error inside {folder}/", code != 0 and "outside a repository" in out and not names(repo), out)
        for item in section.items:
            if isinstance(item, build.Do):
                follow(label, item, repo, chosen)
                if "FILL_ME_IN" in item.run:
                    fill_blanks(repo)
                    note(f"{label}: no blank is left", run(item.run, repo) == (1, ""))
            elif isinstance(item, build.Edit):
                if item.under:
                    (repo / item.file).write_text(f"## {item.under}\n| New thing | Goes in |\n|---|---|\n")
                note(f"{label}: {item.file} can be changed as the page says", edit(item, repo))
    final = [item for item in steps["check"] if isinstance(item, build.Do)][0]
    lines = run(final.run, repo)[1].splitlines()  # names of files that are chosen, and not the loose one
    note(f"{label}: all is chosen for the next commit, and nothing else", {line[3:] for line in lines} == names(repo) and all(line[:2] in ("A ", "M ") for line in lines), str(lines))
    loose_kept(label, repo)
    note(f"{label}: the next commit holds every change that the page asked for", run("git diff --exit-code", repo) == (0, ""), out)
    note(f"{label}: no blank in the next commit", run("git grep --cached FILL_ME_IN", repo)[0] == 1)
    for item in [item for item in steps["check"] if isinstance(item, build.Do) and item.run.startswith("git check-ignore")]:
        follow(label, item, repo, chosen)

    if any(isinstance(item, build.Edit) and item.under for section in sections for item in section.items):
        repo = own_project(home / "without")
        run(add.run, repo)
        note(f"{label}: without the file that gets a row, the page promises only what is there", {line[3:] for line in run(final.run, repo)[1].splitlines()} == wanted | set(final.files))

    repo = own_project(home / "again")
    run(add.run, repo)
    commit(repo)
    if len(takes) > 1:
        repo = own_project(home / "taken")
        (repo / own[-1]).parent.mkdir(parents=True, exist_ok=True)
        (repo / own[-1]).write_text("mine\n")
        code, out = run(look.run, repo)
        note(f"{label}: with a file in the way the preview shows an error and writes nothing", code != 0 and "already exists in" in out and names(repo) == {own[-1]}, out)
        return
    [take] = takes
    remove, removed = [item for item in steps["remove"] if isinstance(item, build.Do)]
    follow(label, remove, repo, chosen)
    code, out = run(removed.run, repo)
    note(f"{label}: removed again, and ready for a commit", code == 0 and not names(repo) and {line[:3] for line in out.splitlines()} == {"D  "}, out)
    loose_kept(f"{label}, removed", repo)
    run("git reset -q --hard", repo)
    (repo / own[0]).write_text("mine\n")
    code, out = run(remove.run, repo)
    note(f"{label}: a changed part is not removed", code != 0 and names(repo) == wanted and (repo / own[0]).read_text() == "mine\n", out)

    repo = own_project(home / "taken")
    (repo / own[0]).parent.mkdir(parents=True, exist_ok=True)
    (repo / own[0]).write_text("mine\n")
    for state in ("not committed", "committed"):
        code, out = run(add.run, repo)
        note(f"{label}: file in the way, {state}: refused, nothing added", code != 0 and "already exists in" in out and (repo / own[0]).read_text() == "mine\n" and names(repo) == {own[0]}, out)
        commit(repo)
    for key, folder in (("wrong", ""), ("many", "packages/ui/")):
        for item in [item for item in steps.get(key, []) if isinstance(item, build.Do) and "--exclude" in item.run]:
            leave_out(f"{label} in {folder or 'the top folder'}", take, item, remove, own_project(home / f"leave-{key}"), own, folder)
    if "many" in steps:
        in_folder(label, sections, own_project(home / "mono"), wanted, chosen)


def leave_out(label: str, take: build.Take, item: build.Do, remove: build.Do, repo: Path, own: list[str], folder: str) -> None:
    """The worst case: the file of the reader is the same as ours, so that Git would remove it without a word."""
    mine, both = repo / folder / own[0], {folder + name for name in own}
    run(f"{build.APPLY} {f'--directory={folder[:-1]} ' if folder else ''}{take.near}", repo)
    ours = mine.read_bytes()
    run("git rm -rqf .", repo)
    mine.parent.mkdir(parents=True, exist_ok=True)
    mine.write_bytes(ours)
    commit(repo)
    code, out = run(item.run, repo)
    note(f"{label}: the other files without that one, and no note that is not true", code == 0 and names(repo) == both, out)
    commit(repo)
    plain = remove.run.replace("--index", f"--index --directory={folder[:-1]}") if folder else remove.run
    code, out = run(plain, repo)
    note(f"{label}: removing it without --exclude stops and keeps the file of the reader", code != 0 and names(repo) == both, out)
    code, out = run(plain.replace("--index", f"--index {' '.join(re.findall(r'--exclude=[^ ]+', item.run))}"), repo)
    note(f"{label}: removing it with --exclude keeps the file of the reader", code == 0 and names(repo) == {folder + own[0]}, out)


def in_folder(label: str, sections: list[build.Section], repo: Path, wanted: set[str], chosen: set[build.Take]) -> None:
    """A project in packages/ui: the page says to add --directory and to write the folder before each name of a file."""
    folder = "packages/ui"
    (repo / folder).mkdir(parents=True)
    files = [*sorted(wanted, key=len, reverse=True), *[item.file for section in sections for item in section.items if isinstance(item, build.Edit)], ".env"]
    for section in sections:
        for item in section.items if section.step and section.key != "clone" else []:
            if isinstance(item, build.Edit) and not item.under:
                edit(item, repo / folder)
            elif isinstance(item, build.Do) and item.run.startswith("git ") and not (section.key.startswith("shared") and "AGENTS.md" in item.run):
                line = " ".join(f"{folder}/{word}" if word in files else word for word in item.run.replace("--index", f"--index --directory={folder}").split(" "))
                code, out = run(line, repo)
                sees = f"{folder}/{item.sees}" if item.sees else ""
                note(f"{label} in {folder}: {line}", code == 0 and sees in out, out)
                if "FILL_ME_IN" in line:
                    fill_blanks(repo)
    lines = status(repo)
    inside = {f"{folder}/{name}" for name in names(repo / folder)}
    note(f"{label} in {folder}: all files are there and chosen", names(repo) == inside and wanted <= names(repo / folder) and set(lines) == {f"A  {name}" for name in inside}, str(lines))
    loose_kept(f"{label} in {folder}", repo)


def files_of(take: build.Take) -> set[str]:
    """What a part brings: its files and its note."""
    return {f"{take.folder}/{name}" if take.folder else name for name, _ in build.placed(PATCHES[take.key])}


def walk(name: str, way: str, chosen: set[build.Take], other: dict | None = None, inside: str = "") -> Path | None:
    """Follow the page of a kind from an empty folder to the first commit, as a reader who takes these parts."""
    components, other = build.pages_of_all()[name], other or {}
    sections, label = build.kind_sections(components, PATCHES), f"{name}, {way}"
    home = folder = new_folder(f"kind {label}")
    if inside:  # a project of somebody else in the folder above
        (home / inside).write_text('[project]\nname = "above"\nversion = "0"\nrequires-python = ">=3.11"\n')
        kept = (home / inside).read_text()
    for section in sections:
        if not section.step or (not chosen and section.key in build.FOR_PARTS):
            continue
        for item in section.items:
            if isinstance(item, str) or not item.when.fits(chosen):
                continue
            if isinstance(item, build.Edit):
                note(f"{label}: {item.file} can be changed as the page says", edit(item, folder))
                continue
            if item.takes and not chosen & {*item.takes, *item.more}:
                if chosen and len([part for part in components if part.eco]) > 1:
                    continue  # a page with several programs says to skip a command without a name
                note(f"{label}: no command is left without the name of a part", False, item.run)
                return None
            line = with_parts(item, chosen)
            if other.get("swap") and section.key == "create":
                line = line.replace(*other["swap"])
            if section.key == "save" and line == "git add --all":
                before_commit(label, folder, components, chosen)
            if not follow(label, item, folder, chosen, line):
                return None
            if line.startswith("mkdir "):
                note(f"{label}: stops if the folder exists", run(line, folder)[0] != 0)
            if line.startswith("cd "):
                folder = (folder / line[3:]).resolve()
            if "FILL_ME_IN" in line:
                fill_blanks(folder)
                note(f"{label}: no blank is left", run(line, folder) == (1, ""))
        if section.key == "create":
            for line in other.get("also", []):
                code, out = run(line, folder)
                note(f"{label}: {line}", code == 0, out)
            if "first_line" in other:
                path = folder / other["first_line"][0]
                path.write_text(other["first_line"][1] + "\n" + path.read_text(encoding="utf-8"), encoding="utf-8")
        if section.key == "check":
            for line in other.get("try", []):
                code, out = run(line, folder)
                note(f"{label}: {line}", code == 0, out)
    code, out = run("git ls-files", folder)
    for take in build.offered(components):
        there = files_of(take) & {*names(folder), *out.splitlines()}
        note(f"{label}: {take} {'is there' if take in chosen else 'was not taken, and none of its files is there'}", there == (files_of(take) if take in chosen else set()), str(there))
    note(f"{label}: only a few files in the commit, and none forgotten", code == 0 and len(out.splitlines()) < 80 and clean(folder), out)
    note(f"{label}: no installed package and no build result in the commit", not re.search(r"(?m)^(.*/)?(node_modules|dist|\.venv)/", out), out)
    note(f"{label}: no email address and no blank in the commit", run("git grep -n -e example.invalid -e FILL_ME_IN HEAD", folder) == (1, ""))
    if inside:
        note(f"{label}: the project above is as it was", (home / inside).read_text() == kept and {p.name for p in home.iterdir()} <= {inside, "my-project", "template-draft"})
    return folder


def add_tool(label: str, take: build.Take, place: Path, top: Path) -> None:
    """Install a missing test tool as the page says: Git shows what changed, and the reader chooses that."""
    line = build.ECOSYSTEMS[take.eco]["test_tool"]["add"]
    note(f"{label}: the page says what to do about a missing tool", f"`{line}`, {build.CHANGED}" in build.say(take, "needs"))
    (top / LOOSE).write_text("mine\n")
    code, out = run(line, place)
    note(f"{label}: {line}", code == 0, out)
    changed = [line[3:] for line in status(top) if not line.endswith("/")]
    note(f"{label}: Git shows what the installation changed", bool(changed))
    for name in changed:
        code, out = run(f"git add {name}", top)
        note(f"{label}: git add {name}", code == 0, out)
    loose_kept(label, top)


def try_workspaces() -> None:
    """A project in packages/ui of a workspace, which has one lock file for all, in the top folder."""
    for eco, (files, start, lock, install) in {
        "python": ({}, ["uv init --bare --name top", "uv init --lib packages/ui", "uv lock"], "uv.lock", "uv sync --locked --all-packages"),
        "typescript": (
            {"package.json": '{"private": true, "workspaces": ["packages/*"]}', "packages/ui/package.json": '{"name": "ui", "type": "module"}', "packages/ui/src/index.ts": "export const one = 1;\n"},  # and no .gitignore
            ["npm install --package-lock-only"], "package-lock.json", "npm ci",
        ),
    }.items():
        take, label = build.Take("first-test", eco, "packages/ui"), f"{eco} workspace"
        top = repository(new_folder(label) / "project")
        for name, content in files.items():
            (top / name).parent.mkdir(parents=True, exist_ok=True)
            (top / name).write_text(content, encoding="utf-8")
        for line in start:
            code, out = run(line, top)
            note(f"{label}: {line}", code == 0, out)
        commit(top)
        run(f"git clone -q {build.SOURCE} {build.NEAR}", top)
        add_tool(label, take, top / take.folder, top)
        for line in (f"{build.APPLY} --directory={take.folder} {take.near}", 'git commit -q -m "Add a part"'):
            code, out = run(line, top)
            note(f"{label}: {line}", code == 0, out)
        out = run("git show --name-only --format= HEAD", top)[1]
        note(f"{label}: the lock file in the top folder is in the commit, and nothing is left out", lock in out.splitlines() and status(top) in ([], ["?? node_modules/"]), out)
        copy = new_folder(f"copy {label}")
        run(f'git clone -q "{top.as_posix()}" .', copy)
        for line, place in ((install, copy), (build.ECOSYSTEMS[eco]["commands"]["test"], copy / take.folder)):
            code, out = run(line, place)
            note(f"{label}, in a fresh copy: {line}", code == 0, out)


def try_later(name: str, components: list[build.Component]) -> None:
    """Add each part with a test tool to a project that lacks the tool. A fresh copy of the commit has to pass the checks."""
    project = walk(name, "parts that come later", set())
    if not project:
        return
    run(f"git clone -q {build.SOURCE} {build.NEAR}", project)
    start = run("git rev-parse HEAD", project)[1].strip()
    for take in build.offered(components):
        tool = build.ECOSYSTEMS[take.eco]["test_tool"] if take.eco else {}
        if "add" not in tool or not {"tests", "test_tool"} & set(build.PARTS[take.part]):
            continue
        label, place = f"{name}, {take} later", project / take.folder
        add_tool(label, take, place, project)
        for line in (f"{build.APPLY} {f'--directory={take.folder} ' if take.folder else ''}{take.near}", 'git commit -q -m "Add a part"'):
            code, out = run(line, project)
            note(f"{label}: {line}", code == 0, out)
        note(f"{label}: nothing is left out of the commit", not status(project), str(status(project)))
        copy = new_folder(f"copy {label}")
        run(f'git clone -q "{project.as_posix()}" .', copy)
        for line in build.ECOSYSTEMS[take.eco]["ci"]["run"]:
            code, out = run(line, copy / take.folder, "bash")  # as on GitHub
            note(f"{label}, in a fresh copy: {line}", code == 0, out)
        run(f"git reset -q --hard {start}", project)


def before_commit(label: str, folder: Path, components: list[build.Component], chosen: set[build.Take]) -> None:
    """Every command that AGENTS.md names has to work with the parts that were taken."""
    for part in components:
        page = folder / part.folder / "AGENTS.md"
        if part.eco:
            note(f"{label}: AGENTS.md only if it was chosen", page.exists() == any(build.PARTS[take.part].get("commands") and take.folder == part.folder for take in chosen))
        if part.eco and page.exists():
            for line in re.findall(r"^\|[^|]+\| `([^`]+)` \|$", page.read_text(encoding="utf-8").split("## Where")[0], re.M):
                if "_NAME" not in line:
                    code, out = run(line, folder / part.folder)
                    note(f"{label}: AGENTS.md: {line}", code == 0, out)


def walks(name: str, components: list[build.Component]) -> list[tuple]:
    """The ways through a page: as printed, some choices that have steps of their own, and each other way that it offers."""
    ticked, every = {take for part in components for take in part.ticked}, set(build.offered(components))

    def having(*keys: str) -> set[build.Take]:
        return {take for take in every if any(build.PARTS[take.part].get(key) for key in keys)}

    found = {
        "as printed": (ticked, {}),
        "all parts": (every, {}),
        "no part at all": (set(), {}),
        "no tests": (ticked - having("tests", "test_tool"), {}),
        "checks and AGENTS.md without tests": (having("test_tool", "commands"), {}),
        "all but AGENTS.md": (every - having("commands"), {}),
    }
    tasks = [(name, way, chosen, other) for way, (chosen, other) in found.items()]
    programs = [part for part in components if part.eco]
    for part in programs if len(programs) == 1 else []:
        tasks += [(name, f"way {number}", ticked, way) for number, way in enumerate(build.ECOSYSTEMS[part.eco][part.start].get("ways", []), 1)]
    return [*tasks, (name, "below another project", ticked, {}, "pyproject.toml")]


def try_inside(name: str, components: list[build.Component]) -> None:
    """In a folder of a Git repository, the page shows the reader a folder and says stop."""
    sections = build.kind_sections(components, PATCHES)
    same_commands(name, f"kinds/{name}.md", sections)
    folder = repository(new_folder(f"inside {name}") / "outer") / "projects"
    folder.mkdir()
    code, out = run(sections[0].items[0].run, folder)
    note(f"{name}: inside a repository the check shows its folder", code == 0 and "outer" in out, out)


def try_choices(name: str, components: list[build.Component], tools: bool) -> None:
    """Each part alone and each part missing, in a project that was started for a reader who takes these parts.

    Then what the part itself says to run, and what the part "ci" would run on GitHub.
    """
    takes = build.offered(components)
    need = {take for take in takes if {"tests", "test_tool"} & set(build.PARTS[take.part])}
    sets = {"none": set(), "all": set(takes), **{f"only {take}": {take} for take in takes}, **{f"all but {take}": set(takes) - {take} for take in takes}}
    sets = {key: chosen for key, chosen in sets.items() if bool(chosen & need) == tools}
    label = f"{name}, {'with' if tools else 'without'} the test tool"
    folder = new_folder(f"choices {label}")
    for item in build.kind_sections(components, PATCHES)[0].items:
        if isinstance(item, build.Do) and item.when.fits(need if tools else set()):
            if not follow(label, item, folder, set()):
                return
            folder = (folder / item.run[3:]).resolve() if item.run.startswith("cd ") else folder
    run(f"git clone -q {build.SOURCE} {build.NEAR}", folder)
    for key, chosen in sets.items():
        trouble, groups = [], {take.folder: [other for other in takes if other in chosen and other.folder == take.folder] for take in chosen}
        applies = [f"{build.APPLY} {f'--directory={place} ' if place else ''}{' '.join(take.near for take in group)}" for place, group in groups.items()]
        for line in applies:
            code, out = run(line, folder)
            trouble += [out] if code else []
        changed: dict[Path, bytes | None] = {}
        for take, item in [(take, item) for take in chosen for item in build.PARTS[take.part]["shared"] if not item["under"]]:
            path = folder / take.folder / item["file"]
            changed.setdefault(path, path.read_bytes() if path.exists() else None)
            edit(build.Edit(item["file"], "", item["add"]), folder / take.folder)
        lines = {(build.say(take, "check"), take.folder) for take in chosen if build.say(take, "check")}
        for take in chosen:
            ecosystem = build.ECOSYSTEMS.get(take.eco, {})
            for file in [file for file in build.own_files(PATCHES[take.key]) if file.startswith("examples/")]:
                lines.add((ecosystem["commands"]["run"].replace("FILE_NAME", file), take.folder))
        for line, place in sorted(lines):
            code, out = run(line, folder / place)
            trouble += [f"{line}: {out}"] if code else []
        steps = [line for path in sorted((folder / ".github" / "workflows").glob("*.yml")) for line in re.findall(r"^ +- run: (.+)$", path.read_text(encoding="utf-8"), re.M)]
        if any(build.PARTS[take.part].get("test_tool") for take in chosen) and len(steps) < 2:
            trouble.append("found no commands in the workflow")
        for line in steps:
            if line.startswith("pipx ") and not os.environ.get("CI"):
                continue  # installs a tool for the whole computer
            code, out = run(line, folder, "bash")  # GitHub runs the lines of a workflow in bash
            trouble += [f"{line}: {out}"] if code else []
        extra = {file for take in takes if take not in chosen for file in files_of(take)} & names(folder) - {path.relative_to(folder).as_posix() for path in changed}
        trouble += [f"not taken, but there: {extra}"] if extra else []
        for path, content in changed.items():
            path.unlink() if content is None else path.write_bytes(content)
        run("git status", folder)  # Git looks at the files again, and sees that they are as before
        for line in applies:
            code, out = run(line.replace("--index", "--index --reverse"), folder)
            trouble += [out] if code else []
        code, out = run("git ls-files", folder)
        trouble += [f"left over: {out}"] if out else []
        note(f"{label}, {key}: {len(lines) + len(steps)} commands", not trouble, "\n".join(trouble))


def try_first_tests() -> None:
    """The first test asks only for what its page asks for: no certain name, and no export."""
    other_name = '\n[tool.uv.build-backend]\nmodule-name = "import_name"\n'
    starts = {
        "python, --lib": ("python", ["uv init --lib --name Another-Name"], {}),
        "python, --package": ("python", ["uv init --package --name Another-Name"], {}),
        "python, another import name": ("python", ["uv init --lib --name Another-Name"], {"pyproject.toml": other_name}),
        "typescript, no exports": ("typescript", ["npm init --yes", "npm pkg set type=module"], {"src/index.ts": "export type Only = string;\n"}),
    }
    for label, (eco, start, more) in starts.items():
        data = build.ECOSYSTEMS[eco]
        folder = new_folder(f"first test {label}")
        for line in start:
            code, out = run(line, folder)
            note(f"first-test {label}: {line}", code == 0, out)
        if "pyproject.toml" in more:
            (folder / "src/another_name").rename(folder / "src/import_name")
        for name, content in more.items():
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            with (folder / name).open("a", encoding="utf-8") as file:
                file.write(content)
        for name, (path, _) in build.sources("first-test", eco).items():
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            (folder / name).write_bytes(path.read_bytes())
        for line in (data["test_tool"]["add"], data["commands"]["test"]):
            code, out = run(line, folder)
            note(f"first-test {label}: {line}", code == 0 and (line != data["commands"]["test"] or data["test_tool"]["passed"] in out), out)


def main() -> int:
    global BASE, ENV, PATCHES
    PATCHES = {(part, eco): (ROOT / build.patch_name(part, eco)).read_bytes() for part in build.PARTS for eco in build.ecosystems_of(part)}
    first, tasks = [], []
    if "shell" in WHAT:
        tasks.append((try_shell,))
    if "parts" in WHAT:
        tasks += [(try_start,), (try_kept_env,), (try_loose_env,), (try_ignored,), (try_contributing,)]
        tasks += [(try_part, f"{part} {eco or ''}".strip(), build.page_name(part, eco), [build.Take(part, eco)]) for part, eco in PATCHES]
        tasks += [(try_part, f"set {page}", f"sets/{page}.md", takes) for name in build.SETS for page, takes in build.set_pages(name).items()]
    for name, components in build.pages_of_all().items():
        if "kinds" in WHAT:
            tasks.append((try_inside, name, components))
            ways = [(walk, *way) for way in walks(name, components)]
            first.append(ways[0])
            tasks += ways[1:]
        if "choices" in WHAT:
            (tasks if "kinds" in WHAT else first).append((try_choices, name, components, True))
            tasks += [(try_choices, name, components, False), (try_later, name, components)]
    if "choices" in WHAT:
        tasks += [(try_first_tests,), (try_workspaces,)]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temporary:
        BASE = Path(temporary).resolve()
        config = BASE / "gitconfig"
        config.write_text(f'[user]\n\tname = t\n\temail = t@example.invalid\n[core]\n\tautocrlf = {CRLF}\n[safe]\n\tdirectory = *\n[url "{ROOT.as_uri()}"]\n\tinsteadOf = {build.SOURCE}\n', encoding="utf-8")
        ENV = {**os.environ, "GIT_CONFIG_GLOBAL": str(config), "GIT_CONFIG_NOSYSTEM": "1", "NO_COLOR": "1"}
        for key in ("VIRTUAL_ENV", "FORCE_COLOR"):
            ENV.pop(key, None)
        for function, *rest in first:  # one after the other: they fill the stores of npm and uv for all others
            function(*rest)
        with ThreadPoolExecutor(max_workers=4) as pool:
            for done in [pool.submit(function, *rest) for function, *rest in tasks]:
                done.result()
    print(f"{SHELL} autocrlf={CRLF} {' '.join(WHAT)}: {sum(results)} of {len(results)} passed")
    return 0 if results and all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
