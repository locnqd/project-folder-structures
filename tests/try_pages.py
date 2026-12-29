"""Run the commands that are printed on the pages, in a real shell, in throwaway folders.

Usage: try_pages.py <bash|zsh|pwsh|powershell> <autocrlf: true|false> [shell] [parts] [free] [pages] [cases] [kinds] [choices] [name of a kind ...] [1of3]
  shell  the way in which this script calls the shell: a command that fails must be seen
  parts  every page of a part or a set: add, look, remove; and what happens in the wrong folder or with a file in the way
  free   only the pages of parts whose path the reader chooses; "parts" has them too
  pages  the page of each part with fixed places and of each set; "cases" is the rest of "parts". On Windows each takes one job
  kinds  every page of a kind, from an empty folder to the first commit: as printed, and each way that the page
         offers to leave something out or to do it differently. An app is started, asked once, and stopped
  choices  every part alone, every part missing, none, and all; then what the part "ci" would run on GitHub
With the name of a file in kinds/, such as app, only the pages of that kind are tried.
The steps come from tools/build.py, which also writes the pages, so no trial depends on the wording of a page.
It clones this repository, so it tries the last commit, not changes that are not committed.
"""

import os
import re
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from concurrent.futures import Future, ThreadPoolExecutor
from contextlib import nullcontext
from itertools import combinations
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402

SHELL, CRLF = sys.argv[1:3]
ONLY = [word for word in sys.argv[3:] if word in build.KINDS]
# "2of3": the second of three slices of the trials, for a job that would take too long.
SLICE, SLICES = next((map(int, word.split("of")) for word in sys.argv[3:] if re.fullmatch(r"\d+of\d+", word)), (1, 1))
WHAT = [word for word in sys.argv[3:] if word not in ONLY and not re.fullmatch(r"\d+of\d+", word)] or ["shell", "parts", "kinds", "choices"]
POWERSHELL = SHELL in ("powershell", "pwsh")
PORTS = threading.Lock()  # an app has one address, so only one trial at a time may start it
SYSTEM = threading.Lock()  # apt, which installs what a browser needs, runs only once at a time
results: list[bool] = []
TRIALS: list[Future] = []  # a trial may add others, which need its finished project
SECONDS: list[tuple[float, str]] = []
LOOSE = "notes.txt"
# On Windows, "bash" alone would start the Linux of Windows. Git brings a bash of its own.
BASH = str(Path(subprocess.check_output(["git", "--exec-path"], text=True).strip()).parents[2] / "bin" / "bash.exe") if os.name == "nt" else "bash"


def calling(line: str, shell: str) -> list[str]:
    if not shell:
        return shlex.split(line)
    # PowerShell: a program sets $LASTEXITCODE, a command of its own such as cd only $?, an unknown name stops at once.
    caught = f"$ErrorActionPreference = 'Stop'; {line}; $good = $?; if ($LASTEXITCODE) {{ exit $LASTEXITCODE }}; if (-not $good) {{ exit 1 }}; exit 0"
    return [shell, "-NoProfile", "-Command", caught] if shell in ("powershell", "pwsh") else [shell, "-c", line]


# A console of its own on Windows: when uvicorn loads the API again, it sends Ctrl and C to every program in its console.
OWN_GROUP = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {"start_new_session": True}


def end(program: subprocess.Popen) -> None:
    """Stop a program and all that it has started."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(program.pid)], capture_output=True)
    else:
        for sign in (signal.SIGTERM, signal.SIGKILL):  # the second one is for whatever is left of the group
            try:
                os.killpg(program.pid, sign)
                program.wait(10)
            except (ProcessLookupError, PermissionError, subprocess.TimeoutExpired):
                pass
    program.wait(30)


def run(line: str, cwd: Path, shell: str = SHELL, in_order: bool = False, **env: str) -> tuple[int, str]:
    """The exit code and what a terminal shows: first all output, then all messages, or both in the order in which they came."""
    with PORTS if "playwright test" in line else SYSTEM if "--with-deps" in line else nullcontext():
        program = subprocess.Popen(calling(line, shell), cwd=cwd, env=ENV | env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT if in_order else subprocess.PIPE, text=True, encoding="utf-8", errors="replace", **OWN_GROUP)
        limit = 900 if "--with-deps" in line else 300  # apt has downloaded for longer than 300 seconds. If it is stopped, its lock stays and fails the next trials
        try:
            out, errors = program.communicate(timeout=limit)
        except subprocess.TimeoutExpired as late:
            end(program)
            said = b"\n".join(filter(None, (late.output, late.stderr))).decode("utf-8", "replace")
            return 124, f"no end after {limit} seconds: {line}\n{said[-3000:]}"
    return program.returncode, (out + (errors or "")).strip("\r\n")


def git(line: str, cwd: Path) -> str:
    """What only the trial needs starts Git directly: a PowerShell for each such look took half of the time on Windows. An error ends the trial.

    A command that a page has the reader type never comes here, also when it stands inside a sentence: it runs in the shell under test, with works().
    """
    code, out = run(f"git {line}", cwd, "")
    if code != 0:  # no assert: Python leaves those out when PYTHONOPTIMIZE is set
        raise RuntimeError(f"git {line}, in {cwd}: exit code {code}\n{out}")
    return out


class Running:
    """The programs that one reader has started. They stop at the end, whatever happens in between."""

    def __init__(self) -> None:
        self.started: list[tuple[subprocess.Popen, Path]] = []

    def start(self, line: str, folder: Path) -> None:
        if not self.started:
            PORTS.acquire()
        log = BASE / f"log-{time.monotonic_ns()}"
        with log.open("wb") as file:
            try:  # standard input stays open, as in a terminal
                self.started.append((subprocess.Popen(calling(line, SHELL), cwd=folder, env=ENV, stdin=subprocess.PIPE, stdout=file, stderr=subprocess.STDOUT, **OWN_GROUP), log))
            except OSError:
                if not self.started:
                    PORTS.release()
                raise

    def output(self) -> str:
        return "\n".join(log.read_text(encoding="utf-8", errors="replace") for _, log in self.started)

    def writes(self, words: str) -> bool:
        """Whether a program writes these words, at the latest after two minutes, or before all of them have ended."""
        end = time.monotonic() + 120
        while True:
            running = any(program.poll() is None for program, _ in self.started)
            if words in self.output():
                return True
            if not running or time.monotonic() > end:
                return False
            time.sleep(0.3)

    def interrupt(self) -> bool:
        """Press Ctrl and C, as the reader does. Whether all programs end then."""
        for program, _ in self.started:
            os.killpg(program.pid, signal.SIGINT)
        try:
            for program, _ in self.started:
                program.wait(30)
        except subprocess.TimeoutExpired:
            return False
        return True

    def stop(self) -> None:
        if not self.started:
            return
        try:
            for program, _ in self.started:
                end(program)
                program.stdin.close()
        finally:
            self.started.clear()
            PORTS.release()


def wait_until_free(url: str) -> bool:
    """Whether no program answers at this address, at the latest after 20 seconds."""
    place, end = urlsplit(url), time.monotonic() + 20
    while time.monotonic() < end:
        try:
            socket.create_connection((place.hostname, place.port), 2).close()
        except OSError:
            return True
        time.sleep(0.2)
    return False


def ask(item: build.Ask, running: Running) -> tuple[bool, str]:
    """Open the address, as the reader does in a browser, until the answer comes."""
    end, out = time.monotonic() + 120, ""
    direct = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    while time.monotonic() < end and all(program.poll() is None for program, _ in running.started):
        try:
            with direct.open(item.url, timeout=60) as answer:
                out = answer.read().decode("utf-8", errors="replace")
            if item.shows in out:
                return True, out
        except OSError as error:
            out = str(error)
        time.sleep(0.3)
    return False, f"{out[-500:]}\n{running.output()}"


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
    git("init -q", folder)
    return folder


def own_project(folder: Path) -> Path:
    """A repository in which the reader has a file that has nothing to do with the parts, and is not in Git."""
    repository(folder)
    (folder / LOOSE).write_text("mine\n")
    return folder


def status(folder: Path, more: str = "") -> list[str]:
    """What Git shows, without the line for LOOSE."""
    return [line for line in git(f"status --short{more}", folder).splitlines() if line != f"?? {LOOSE}"]


def loose_kept(label: str, folder: Path) -> None:
    out = git("status --short", folder)
    note(f"{label}: the loose file of the reader is as it was, and not chosen", (folder / LOOSE).read_text() == "mine\n" and f"?? {LOOSE}" in out.splitlines(), out)


def commit(folder: Path) -> None:
    git(f'add --all -- . ":(exclude){LOOSE}"', folder)
    git('commit -q --allow-empty -m "state"', folder)


def copy_of(folder: Path, name: str) -> Path:
    """A fresh copy of what is saved, in a new folder."""
    # Every local clone has --no-hardlinks: on Windows, linked files share "read-only", and Git stops when it changes under a clone.
    copy = new_folder(name)
    git(f'clone -q --no-hardlinks "{folder.as_posix()}" .', copy)
    return copy


def works(label: str, line: str, folder: Path, **env: str) -> None:
    code, out = run(line, folder, **env)
    note(label, code == 0, out)


def failed(line: str, folder: Path) -> list[str]:
    code, out = run(line, folder)
    return [f"{line}: {out}"] if code else []


def write(path: Path, content: str | bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content) if isinstance(content, bytes) else path.write_text(content, encoding="utf-8")


def fill_blanks(folder: Path) -> None:
    for name in git("ls-files", folder).splitlines():
        path = folder / name
        if b"FILL_ME_IN" in path.read_bytes():
            path.write_bytes(re.sub(rb"FILL_ME_IN[^\r\n]*", b"My own words.", path.read_bytes()))


def edit(item: build.Edit, folder: Path) -> bool:
    """Do by hand what the page says."""
    path = folder / item.file
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    if "did you make a program?" in item.say and not (folder / "src/main.rs").exists():
        done = bool(lines)
    elif not item.add and not item.drop:
        done = bool(lines)
        lines = lines[:-1]  # any change will do
    elif item.drop:
        kept = [line for line in lines if line not in item.drop]
        done = len(lines) - len(kept) == len(item.drop)
        lines = kept
    elif item.replace:
        old = [line.strip() for line in item.replace.strip().splitlines()]
        found = [number for number in range(len(lines)) if [line.strip() for line in lines[number:number + len(old)]] == old]
        done = len(found) == 1
        for number in found[:1]:
            lines[number:number + len(old)] = item.add.splitlines()
    elif item.under:
        done = f"## {item.under}" in lines
        place = lines.index(f"## {item.under}") + 1 if done else 0
        place = next((number for number in range(place, len(lines)) if lines[number].startswith("|")), place)
        place = next((number for number in range(place, len(lines)) if not lines[number].startswith("|")), len(lines))
        lines.insert(place, item.add)
    else:
        done = True
        lines.append(item.add)
    path.parent.mkdir(parents=True, exist_ok=True)  # the reader makes the folders of a new file
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return done


def rows_for(item: build.Edit, chosen: set[build.Take]) -> build.Edit:
    """The page shows the rows of several parts in one step, and the reader adds those of the parts that he took."""
    if not item.under or not item.add or item.replace:
        return item
    keep = {line for take in chosen for one in build.shared(take) if one["under"] == item.under and item.file in (one["file"], f"{take.folder}/{one['file']}") for line in one["add"].splitlines()}
    return item._replace(add="\n".join(line for line in item.add.splitlines() if line in keep))


def with_parts(item: build.Do, chosen: set[build.Take]) -> str:
    """The command with the names of these parts: the reader deletes some, and adds others at the end."""
    if not item.run.startswith(f"{build.PART} "):
        return item.run
    gone = {build.word_of(take) for take in set(item.takes) - chosen}
    return " ".join([*[word for word in item.run.split(" ") if word not in gone], *[build.word_of(take) for take in item.more if take in chosen]])


def adds(*takes: build.Take, action: str = "add") -> str:
    """The command of part.sh for these parts."""
    return f"{build.PART} {action} {' '.join(map(build.word_of, takes))}"


def says(out: str, sees: str, last: str) -> bool:
    """Whether a reader finds the words of the page where it says, such as "in the last line, without `failed`"."""
    seen = out.rstrip().rpartition("\n")[2] if "in the last line" in last else out.rstrip().rpartition("\n\n")[2] if "at the end" in last else out
    # A whole word, also as "2 errors": `1 xfailed` of pytest is no failure, and `example.com/FAILover` of Go is a name.
    return sees in seen and not [word for word in re.findall(r"`([^`]+)`", last) if re.search(rf"(?<![\w/.-]){re.escape(word)}s?(?![\w/.-])", seen)]


def try_words() -> None:
    """The words of the pages for tests that passed, beside what the tools print: whether each run ended well."""
    [browser] = [item["last"] for item in build.PARTS["e2e"]["steps"] if item.get("sees") == "passed"]
    tools = {eco: data["test_tool"] for eco, data in build.ECOSYSTEMS.items() if "test_tool" in data}
    for label, sees, last, out, good in [
        ("pytest, 1 xfailed", "passed", tools["python"]["last"], "..\n===== 1 passed, 1 xfailed in 0.01s =====", True),
        ("pytest, 1 failed", "passed", tools["python"]["last"], "F.\n===== 1 failed, 1 passed in 0.01s =====", False),
        ("pytest, 2 errors", "passed", tools["python"]["last"], "..\n===== 1 passed, 2 errors in 0.01s =====", False),
        ("Vitest, an error outside every test", "passed", tools["typescript"]["last"], "x\n\n Test Files  1 passed (1)\n      Tests  1 passed (1)\n     Errors  1 error\n   Duration  119ms", False),
        ("Go, a package FAILover", "ok", tools["go"]["last"], "ok  \texample.com/x/FAILover\t0.467s\nok  \texample.com/x/ok\t0.472s", True),
        ("Go, one package fails", "ok", tools["go"]["last"], "ok  \texample.com/x/ok\t0.472s\nPASS\nFAIL\texample.com/x/m\t0.472s\nFAIL", False),
        ("Playwright", "passed", browser, "  ok 1 a.spec.ts:1:1 › error\n\n  1 passed (168ms)", True),
        ("Playwright, 1 failed", "passed", browser, "x\n\n  1 failed\n    a.spec.ts:2:36 › b ───\n  1 passed (190ms)", False),
        ("Playwright, an error outside every test", "passed", browser, "x\n\n  1 passed (190ms)\n  1 error was not a part of any test, see above for details", False),
    ]:
        note(f"the words of the page, {label}", says(out, sees, last) == good, out)


def follow(label: str, item: build.Do, folder: Path, chosen: set[build.Take], line: str = "", printed: list[str] | None = None) -> bool:
    """Run one command of a page and check each claim that the page makes about it."""
    line = line or with_parts(item, chosen)
    code, out = run(line, folder, in_order=item.last)
    good = (code != 0) == item.fails and says(out, item.sees, item.last) and not (item.silent and out)
    if item.prints:
        said = list(item.prints)
        if item.takes:  # `look` or `add`, where the reader took out some names, or added some. `line` may name a second clone
            blocks: dict[str, list[str]] = {}
            for words in item.prints[:-1]:
                if not words.startswith((" ", "|", "Put ", "Added. ")):
                    block = blocks.setdefault(words.partition(" at ")[0], [])
                block.append(words)
            said = [words for take in (*item.takes, *item.more) if take in chosen for words in blocks.get(take.word, build.looked([take], PATCHES))] + [item.prints[-1]]
        good = good and out.splitlines() == said
    if printed is not None:
        printed.append(out)
    return note(f"{label}: {line}", good, out)


def rows_printed(out: str) -> str:
    """The rows of a table that `add` of part.sh printed, each below a line that begins with `Put`."""
    rows, below = [], False
    for line in out.splitlines():
        below = line.startswith(("Put this row ", "Put these rows ")) or (below and line.startswith("|"))
        if below and line.startswith("|"):
            rows.append(line)
    return "\n".join(rows)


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
        "changed": [], "chosen": ["add own.txt"], "half chosen": ["add own.txt", "+"], "renamed": ["reset -q --hard", "mv own.txt new.txt"], "deleted": ["rm -q -f own.txt"],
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
                git(line, repo)
        note(f"start, {what}: stops", not may_start(repo), run(build.START, repo)[1])
    write(repo / "packages" / "ui" / ".gitignore", "mine\n")
    note("start: shows a loose file in a new folder by its name", "?? packages/ui/.gitignore" in run(build.START, repo)[1])


def try_kept_env() -> None:
    """Git already keeps a .env: the commands of the page take it out of Git, and print none of its contents."""
    for folder in ("", "packages/ui"):
        repo = own_project(new_folder(f"kept env {folder}") / "project")
        place = repo / folder
        write(place / ".env", "KEY=hidden-words\n")
        commit(repo)
        needs = build.say(build.Take("env-example", None), "needs")
        note(f"kept .env {folder}: the page sees it", run(re.findall(r"`(git ls-files [^`]*)`", needs)[0], place) == (0, ".env"))
        (place / ".gitignore").write_text(build.PARTS["env-example"]["shared"][0]["add"] + "\n")  # all the lines of that step
        out = ""
        for line in [*re.findall(r"`(git (?:add|rm) [^`]*)`", needs), build.CHOSEN, "git commit -m state"]:
            code, more = run(line, place)
            note(f"kept .env {folder}: {line}", code == 0, more)
            out += more
        note(f"kept .env {folder}: its contents are not printed", "hidden-words" not in out, out)
        note(f"kept .env {folder}: the page does not promise a line for a .gitignore that is saved already", "before `.gitignore` if you changed it" in by_key(build.part_sections([build.Take("env-example", None)], PATCHES))["check"][0].after)
        note(f"kept .env {folder}: out of Git, still there, and nothing is left to save", git("ls-files", repo) == (f"{folder}/" if folder else "") + ".gitignore" and (place / ".env").is_file() and not status(repo), out)


def try_kept_ignore() -> None:
    """The reader has a .gitignore that names no key. `add` keeps it where a part brings one, and the page says stop."""
    note("the written list of pages that must keep keys out names each page", set(KEEP_KEYS) == set(build.pages_of_all()), str(set(KEEP_KEYS) ^ set(build.pages_of_all())))
    for name, components in [page for kind in ONLY or build.KINDS for page in build.pages_of(kind).items()]:
        steps = by_key(build.kind_sections(components, PATCHES))
        [check] = [item for item in steps["save"] if isinstance(item, build.Do) and item.run.startswith("git check-ignore ")]
        label = f"{name}, a .gitignore of the reader"
        repo = repository(new_folder(f"kept ignore {name}") / "project")
        theirs = [word for word in check.prints if word not in build.KEY_FILES] or ["mine"]
        write(repo / ".gitignore", "".join(f"{word}\n" for word in theirs))
        if any(take.part == "gitignore" for take in build.offered(components)):
            [clone] = [item for item in steps["clone"] if isinstance(item, build.Do)]
            works(f"{label}: {clone.run}", clone.run, repo)
            for key in ("look", "add"):  # one command for each folder
                found = [run(item.run, repo) for item in steps[key] if isinstance(item, build.Do)]
                out = "\n".join(words for _, words in found)
                note(f"{label}: step {key} says keep", not any(code for code, _ in found) and any(line.startswith("  keep .gitignore") for line in out.splitlines()), out)
            note(f"{label}: the page says stop at that word", build.KEEP_LINE in steps["look"])
        code, out = run(check.run, repo)
        missing = [word for word in check.prints if word not in out.splitlines()]
        note(f"{label}: {check.run} shows that the keys are missing", missing == list(build.KEY_FILES), out)
        write(repo / ".gitignore", "".join(f"{word}\n" for word in [*theirs, *[word.replace("private.", "*.") for word in missing]]))
        follow(label, check, repo, set())


def try_certificate() -> None:
    """A public certificate that Git should keep: the line that the comment names takes back that file, and no other."""
    blocks = {
        "the lines of a page without a starter": build.KEY_LINES,
        "env-example": build.PARTS["env-example"]["shared"][0]["add"],
        **{path.parent.name: path.read_text(encoding="utf-8") for path in sorted((ROOT / "parts/gitignore").glob("files*/.gitignore"))},
    }
    for label, block in blocks.items():
        named = re.findall(r"(!/\S*ca\.pem) for one", block)
        if not note(f"certificate, {label}: the comment names the lines", len(named) == 2, str(named)):
            continue
        for line in named:
            repo = repository(new_folder(f"certificate {label} {line.count('/')}") / "project")
            write(repo / ".gitignore", f"{block.rstrip()}\n{line}\n")
            kept = line.removeprefix("!/")
            codes = [run(f"git check-ignore -q {name}", repo, "")[0] for name in (kept, f"private/{kept}")]
            note(f"certificate, {label}: {line} lets {kept} in, and private/{kept} stays out", codes == [1, 0], str(codes))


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
            chosen = git("ls-files", repo).splitlines()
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
    write(repo / "api" / "main.py", "one = 1\n")
    (repo / "api" / ".env").write_text("KEY=hidden-words\n")
    code, out = run(look, repo)
    note(f"CONTRIBUTING.md: {look} shows each file of a new folder", code == 0 and {"?? api/.env", "?? api/main.py", f"?? {LOOSE}"} <= set(out.splitlines()), out)
    between = page.split(look)[1].split(add)[0]
    note("CONTRIBUTING.md: tells the reader to stop at a .env before anything is chosen", "**Stop if you see a file that holds a secret,** such as `.env`" in between)
    note(f"CONTRIBUTING.md: tells the reader to stop at a foreign file, such as {LOOSE}", re.search(r"\*\*Stop if you see [^.]*`\.env`, or one that is not part of your change\.", between) is not None)
    (repo / "api" / ".env").unlink()
    single = re.search(r"`(git [^`]*FILE_PATH[^`]*)`", between)
    odd = "api/[id] (new)/page.ts"  # such names are usual in Next.js
    for name in (odd, "api/i (new)/page.ts"):  # for Git, [id] also means a single letter, i or d
        write(repo / name, "one = 1\n")
    code, out = run(single[1].replace("FILE_PATH", odd), repo) if single else (1, "no way to take a single file")
    note("CONTRIBUTING.md: a single file goes in, whatever its name, and nothing else", code == 0 and git("-c core.quotePath=false diff --cached --name-only", repo).splitlines() == [odd], out)
    git("reset -q", repo)
    for name in ("[id] (new)", "i (new)"):
        shutil.rmtree(repo / "api" / name)
    (repo / LOOSE).unlink()
    listed = {line[3:] for line in run(look, repo)[1].splitlines()}
    code, out = run(add, repo)
    note(f"CONTRIBUTING.md: {add} takes the files of the list", code == 0 and set(git("diff --cached --name-only", repo).splitlines()) == listed, out)


def try_text(ends: str, new: bytes) -> None:
    """The check of the part "text-check": what it finds, what it lets pass, and both kinds of line ends."""
    pages = {
        "docs/a.md": ["[b](b.md) [b](./b.md#part 'title') [up](../README.md) [folder](../docs/) [web](https://example.invalid/x.md) [here](#part) [mail](mailto:a@example.invalid) [site](/x.md) [forge](../../issues/x.md)"],
        "docs/b.md": ["`[no](x.md)` ``[no](`x.md)``", "```", "[no](x.md)", "```", "- ~~~~", "  ~~~", "  [no](x.md)", "  ~~~~", "", "> ```", "> [no](x.md)", "> ```", "", "Text:", "", "    [no](x.md)", "", "<!-- [no](x.md) -->", "<!--", "[no](x.md)", "-->", "[Note]: This is not a link.", "Write \\[no](x.md), (0, 1](2, 3) and f[0](1)."],
        "README.md": ["[space](a%20b/c.md) [![b](docs/b.md)](docs/b.md) ![b][b]", "", "[b]: docs/b.md", "[a: b]: https://example.invalid/x.md", "[c]: <https://example.invalid/x.md>", "[d]: <docs/b.md>", "<pre>", "[no](x.md)", "</pre>", "[^1]: note.md"],
        "a b/c.md": ["text"],
        "skills/good/SKILL.md": ["---", "name: good # as the folder", "description: >", "  Says: this.", "---"],
        "skills/below/SKILL.md": ["---", "name: below", "description:", "  Says this.", "---"],
        "skills/first/SKILL.md": ["---", "description: >-", "  Says this.", "  And: that.", "name: first", "---"],
        "skills/quoted/SKILL.md": ["---", "description: 'Says: this.'", 'name: "quoted"', "---"],
    }
    wrong = {  # the page, its lines, and the start of what the check prints
        "docs/c.md": (["fine", "[c](missing.md)"], "docs/c.md:2: the link missing.md"),
        "docs/d.md": (["[case](B.md)"], "docs/d.md:1: the link B.md"),
        "docs/e.md": (["```", "x", "```", "![e][e]", "[e]: e.png"], "docs/e.md:5: the link e.png"),
        "docs/k.md": (["[k]: <k.md/x.png>"], "docs/k.md:1: the link k.md/x.png"),
        "docs/f.md": (["- [good](b.md) and [f](f%20f.md 'title')"], "docs/f.md:1: the link f%20f.md"),
        "docs/g.md": (["[![good](b.md)](../g.md)"], "docs/g.md:1: the link ../g.md"),
        "docs/H.MD": (["[h](h.png)"], "docs/H.MD:1: the link h.png"),
        "skills/other/SKILL.md": (["---", "name: another", "description: Text.", "---"], "skills/other/SKILL.md:1: the name another"),
        "skills/empty/SKILL.md": (["---", "name: empty", "description:", "---"], "skills/empty/SKILL.md:1: the description is missing"),
        "skills/comment/SKILL.md": (["---", "name: comment", "description: # later", "---"], "skills/comment/SKILL.md:1: the description is missing"),
        "skills/twowords/SKILL.md": (["---", "name: two words", "description: Text.", "---"], "skills/twowords/SKILL.md:1: the name must have"),
        "skills/colon/SKILL.md": (["---", "name: colon", "description: Use when: always", "---"], "skills/colon/SKILL.md:3: put the description in quotes"),
        "skills/absent/SKILL.md": (["---", "description:", "name: absent", "---"], "skills/absent/SKILL.md:1: the description is missing"),
        "skills/none/SKILL.md": (["# No first lines"], "skills/none/SKILL.md:1: a skill begins with"),
    }
    line = build.say(build.Take("text-check", None), "check")
    script = build.sources("text-check")["tests/check-text.sh"][0].read_bytes()
    repo = own_project(new_folder(f"text {ends}") / "project")
    write(repo / "tests" / "check-text.sh", script.replace(b"\n", new))
    for name, lines in pages.items():
        write(repo / name, new.join(text.encode() for text in [*lines, ""]))
    git("add --all", repo)
    code, out = run(line, repo)
    note(f"text-check, line ends of {ends}: good links and skills pass", code == 0 and "Nothing is wrong" in out, out)
    for name, (lines, _) in wrong.items():
        write(repo / name, new.join(text.encode() for text in [*lines, ""]))
    git("add --all", repo)
    code, out = run(line, repo)
    found = [text for text in out.splitlines() if re.match(r"\S+:\d+: ", text)]
    note(f"text-check, line ends of {ends}: finds each fault once, and nothing else", code != 0 and len(found) == len(wrong) and all(any(text.startswith(start) for text in found) for _, start in wrong.values()), out)

    write(repo / ".github" / "workflows" / "text.yml", build.sources("text-check")[".github/workflows/text.yml"][0].read_bytes())
    before = len(workflow_steps(repo))
    (repo / "tests" / "check-text.sh").unlink()
    note(f"text-check, line ends of {ends}: whoever deletes the script is rid of the check", (before, len(workflow_steps(repo))) == (1, 0))


def try_docs() -> None:
    """The frame for documentation in every combination of its parts with AGENTS.md: rows right, each named path exists, and no dead link."""
    repo = own_project(new_folder("docs") / "project")
    docs = build.set_pages("docs")["docs"]
    agents, check = build.Take("agents-file", "python"), build.Take("text-check", None)
    rows = {take: [line for item in build.shared(take) if item["file"] == "AGENTS.md" for line in item["add"].splitlines()] for take in docs}
    git(f"clone -q {build.SOURCE} {build.NEAR}", repo)
    for size in range(1, len(docs) + 1):
        for some in combinations(docs, size):
            code, out = run(adds(agents, *some, check), repo)
            wrong = [out] if code else []
            added = [line for take in some for line in rows[take]]
            if not edit(build.Edit("AGENTS.md", "", "\n".join(added), "Where new things go"), repo):
                wrong.append("could not add rows to AGENTS.md")
            text = (repo / "AGENTS.md").read_text(encoding="utf-8")
            lines = text.splitlines()
            missing_rows = [line for line in added if lines.count(line) != 1]
            extra_rows = [line for take in docs if take not in some for line in rows[take] if line in lines]
            missing_paths = [path for path in re.findall(r"`(docs/[^`]+)`", text) if not (repo / path).exists()]
            if missing_rows or extra_rows or missing_paths:
                wrong.append(f"rows/paths: missing={missing_rows} extra={extra_rows} paths={missing_paths}")
            fill_blanks(repo)
            code, out = run(build.say(check, "check"), repo)
            wrong += [out] if code or "Nothing is wrong" not in out else []
            note(f"docs, only {' and '.join(take.part for take in some)}: AGENTS.md right, no dead link", not wrong, str(wrong))
            git("reset -q --hard", repo)


def try_arrangements() -> None:
    """Each known arrangement alone, and all at once with the folders for documentation: no dead link, and AGENTS.md names only folders that are there."""
    repo = own_project(new_folder("folders") / "project")
    agents, check = build.Take("agents-file", "python"), build.Take("text-check", None)
    each = [build.Take(part, None) for part in ("experiments", "data-folders", "reading-notes", "skills-folder")]
    git(f"clone -q {build.SOURCE} {build.NEAR}", repo)
    for some in [*[[take] for take in each], [*build.set_pages("docs")["docs"], build.Take("research-notes", None), *each]]:
        wrong = []
        code, out = run(adds(agents, check, *some), repo)
        wrong += [out] if code else []
        rows = [line for take in some for item in build.shared(take) for line in item["add"].splitlines()]
        if rows and not edit(build.Edit("AGENTS.md", "", "\n".join(rows), "Where new things go"), repo):
            wrong.append("could not add rows to AGENTS.md")
        for row in rows:
            inside = re.search(r"in `(docs/[a-z]+)`", row)
            for folder in re.findall(r"`((?:[a-z-]+/)+)`", row):
                if not (repo / (inside[1] if inside else "") / folder).is_dir():
                    wrong.append(f"{folder} is not there: {row}")
        fill_blanks(repo)
        code, out = run(build.say(check, "check"), repo)
        wrong += [out] if code or "Nothing is wrong" not in out else []
        note(f"arrangements, {'all at once' if len(some) > 1 else f'only {some[0]}'}: AGENTS.md right, no dead link", not wrong, str(wrong))
        git("reset -q --hard", repo)


def try_notes() -> None:
    """AGENTS.md of research names only pages that are there, and a README.md that stays leads to none that are gone."""
    agents, notes, check = build.Take("agents-file", "research"), build.Take("research-notes", None), build.Take("text-check", None)
    rows_added, own = "\n".join(build.free_rows("research-notes", ".")), "# My question\n\nMy answer so far. See [what I found](findings.md).\n"
    for name in ("our README.md", "a README.md of the reader"):
        repo = own_project(new_folder(f"notes {name}") / "project")
        front, page = repo / "README.md", repo / "AGENTS.md"

        def right(when: str) -> None:
            fill_blanks(repo)
            for file in [file for file in (page, front) if file.exists()]:
                works(f"research with {name}, {when}: git add {file.name}", f"git add {file.name}", repo)
            code, out = run(build.say(check, "check"), repo)
            lost = [file for file in re.findall(r"`([a-z]+\.md)`", page.read_text(encoding="utf-8")) if not (repo / file).exists()]
            note(f"research with {name}, {when}: no dead link, and AGENTS.md names no page that is not there", code == 0 and not lost, f"{lost} {out}")

        git(f"clone -q {build.SOURCE} {build.NEAR}", repo)
        works(f"research with {name}, without its notes: can be added", adds(agents, check), repo)
        right("without its notes")
        if name == "a README.md of the reader":
            front.write_text(own, encoding="utf-8")  # with a link, as the page says
            git("add README.md", repo)
            works(f"research with {name}: git commit of it", 'git commit -q -m "Mine"', repo)
        code, out = run(adds(notes), repo)
        note(f"research with {name}: its notes can be added", code == 0 and edit(build.Edit("AGENTS.md", "", rows_added, "Where new things go"), repo), out)
        right("with its notes")
        works(f"research with {name}: git commit", 'git commit -m "Add notes"', repo)
        works(f"research with {name}: its notes can be removed", adds(notes, action="remove"), repo)
        section = by_key(build.free_sections("research-notes"))["remove"]
        [rows] = [item for item in section if isinstance(item, build.Edit)]
        note(f"research with {name}: the page's rows can be taken out", edit(rows, repo))
        git("add AGENTS.md", repo)
        if build.DEAD in " ".join(item for item in section if isinstance(item, str)):
            unlink(f"research with {name}", repo, {"README.md"})
        right("its notes removed")
        works(f"research with {name}: git commit after it", 'git commit -m "Remove notes"', repo)
        note(f"research with {name}: its notes are removed, and README.md stays", front.exists() and not (repo / "findings.md").exists() and not status(repo, " --untracked-files=no"), str(status(repo)))


def try_work_tracker() -> None:
    """Somebody follows the delivered work/README.md: an item as in its example, the list of all, and the move at the end."""
    page = (ROOT / "parts/work-tracker/files/work/README.md").read_text(encoding="utf-8")
    [example] = re.findall(r"```markdown\n(.*?)```", page, re.S)
    look, move = commands(page)
    item, archived = move.split(" ")[-2:]
    repo = own_project(new_folder("work tracker") / "project")
    for name, (path, _) in build.sources("work-tracker").items():
        write(repo / name, path.read_bytes())
    commit(repo)
    note("work/README.md: an empty list shows nothing", run(look, repo) == (1, ""))
    (repo / item).write_text(example, encoding="utf-8")
    code, out = run(look, repo)
    note(f"work/README.md: {look} shows a new item and nothing else", code == 0 and out.startswith(f"{item}:") and "doing" in out and len(out.splitlines()) == 1, out)
    commit(repo)
    code, out = run(move, repo)
    note(f"work/README.md: {move}", code == 0 and (repo / archived).is_file() and run(look, repo) == (1, ""), out)


def try_ignored() -> None:
    """Git ignores a file of the reader that a command of the page names. Git says why, and the page explains those words."""
    for part, name in {"docs-map": "AGENTS.md", "changelog": "docs/dev/releasing.md"}.items():
        steps = by_key(build.part_sections([build.Take(part, None)], PATCHES))
        repo = own_project(new_folder(f"ignored {part}") / "project")
        (repo / ".gitignore").write_text(f"{name}\n")
        commit(repo)
        write(repo / name, "mine\n")
        note(f"ignored {name}: may start", may_start(repo))
        [clone] = [item for item in steps["clone"] if isinstance(item, build.Do)]
        works(f"ignored {name}: {clone.run}", clone.run, repo)
        [add] = [item for item in steps["add"] if isinstance(item, build.Do)]
        works(f"ignored {name}: {add.run}", add.run, repo)
        [choose] = [item for items in steps.values() for item in items if isinstance(item, build.Do) and item.run == f"git add {name}"]
        code, out = run(choose.run, repo)
        known = re.search(r"`(ignored by [^`]*)`", " ".join(item for item in steps["wrong"] if isinstance(item, str)))
        note(f"ignored {name}: {choose.run} fails with words that the page explains", code != 0 and known is not None and known[1] in out, out)
        note(f"ignored {name}: as it was, and not in the next commit", (repo / name).read_text() == "mine\n" and name not in git("ls-files", repo).splitlines())


def try_own_ignores() -> None:
    """The reader ignores a file on purpose that the part `gitignore` brings back. The page says so, and how it stays ignored."""
    for eco in build.ecosystems_of("gitignore"):
        take = build.Take("gitignore", eco)
        steps, lines = by_key(build.part_sections([take], PATCHES)), build.added(PATCHES[take.key], ".gitignore")
        names = [line.strip("!/") for line in lines if line.startswith("!")]
        for place in (".git/info/exclude", ".gitignore"):
            label = f"gitignore {eco}, own rules in {place}"
            repo = own_project(new_folder(f"own ignores {eco} {Path(place).name}") / "project")
            write(repo / place, "".join(f"{name}\n" for name in names))
            if place == ".gitignore":
                commit(repo)
            for name in names:
                write(repo / name, "mine\n")
            note(f"{label}: may start", may_start(repo) and not any(name in git("status --short --untracked-files=all", repo) for name in names))
            [clone] = [item for item in steps["clone"] if isinstance(item, build.Do)]
            works(f"{label}: {clone.run}", clone.run, repo)
            [add], told = [item for item in steps["add"] if isinstance(item, build.Do)], steps["before"]
            if place == ".gitignore":
                code, out = run(add.run, repo)
                note(f"{label}: keeps the file of the reader", code == 0 and "keep .gitignore: you have a file of that name" in out and (repo / place).read_text() == "".join(f"{name}\n" for name in names), out)
                told = steps["look"]
                with (repo / ".gitignore").open("a", encoding="utf-8") as file:
                    file.write("".join(f"{line}\n" for line in lines))
            else:
                works(f"{label}: {add.run}", add.run, repo)
            shown = git("status --short --untracked-files=all", repo).splitlines()
            note(f"{label}: the lines bring these files back", {f"?? {name}" for name in names} <= {*shown}, str(shown))
            words = " ".join(item for item in told if isinstance(item, str))
            if "ignore on purpose" in words and "write its path relative to this `.gitignore`, starting with `/`, after that line" in words:  # as the page says
                with (repo / ".gitignore").open("a", encoding="utf-8") as file:
                    file.write("".join(f"/{name}\n" for name in names))
            for line in re.findall(r"run `(git add \.gitignore)`", words):
                works(f"{label}: {line}", line, repo)
            shown = git("status --short --untracked-files=all", repo).splitlines()
            note(f"{label}: they stay ignored, and the next commit has the rule", not [line for line in shown if line[3:] in names] and [line[1] for line in shown if line[3:] == ".gitignore"] == [" "], str(shown))


def reader_of(home: Path, name: str) -> Path:
    """A project of a reader, with the collection beside it."""
    repo = own_project(home / name / "project")
    git(f"clone -q {build.SOURCE} {build.NEAR}", repo)
    return repo


def steps_done(label: str, sections: list[build.Section], repo: Path, chosen: set[build.Take], theirs: bool = False, left: frozenset[str] = frozenset(), omitted: frozenset[build.Take] = frozenset()) -> None:
    """Every step after "add", as the page says. `theirs`: the reader kept a file of their own, so nothing in it has to fit.

    `left`: the files of parts that the reader left out. The reader takes their names out of each command of Git.
    """
    for section in sections[sections.index(next(section for section in sections if section.key == "add")) + 1:]:
        if not section.step or section.key == "finish":
            continue  # "finish" installs a tool, and that needs a real project: try_choices has one
        for item in section.items:
            if isinstance(item, build.Do) and " grep " in item.run and run(item.run, repo) == (1, ""):
                note(f"{label}: no blank to fill", True)  # a file of the reader stayed in place of ours
            elif isinstance(item, build.Do) and (section.key != "check" or item.run.startswith("git ")):  # the other checks need a real project too
                line = " ".join(word for word in item.run.split(" ") if word not in left) if item.run.startswith("git ") else ""
                if line.endswith((" add", " --")):
                    continue  # no name left
                follow(label, item, repo, chosen, line)
                if "FILL_ME_IN" in item.run:
                    fill_blanks(repo)
                    note(f"{label}: no blank is left", run(line, repo) == (1, ""))
            elif isinstance(item, build.Edit) and item.file in left and not (repo / item.file).exists():
                continue  # "No such file? Skip this step.": it came with a part that the reader left out
            elif isinstance(item, build.Edit) and (item.add or item.drop or not theirs):
                if item.add:  # "To leave one out ... skip what is for it below"
                    owners = {take for take in chosen | omitted for one in build.shared(take) if set(one["add"].splitlines()) & set(item.add.splitlines())}
                    item = rows_for(item, chosen) if item.under and not item.replace else item
                    if not item.add or owners and not owners & chosen:
                        continue
                prepare(item, repo)
                note(f"{label}: {item.file} can be changed as the page says", edit(item, repo))


def page_starts(label: str, sections: list[build.Section], repo: Path) -> None:
    [saved] = [item for item in by_key(sections)["before"] if f"`{build.START}`" in item]
    note(f"{label}: starts from saved work, and a loose file may stay", may_start(repo))
    note(f"{label}: tells nobody to commit a .env", "but never `.env`." in saved)
    edited = {item.file for section in sections for item in section.items if isinstance(item, build.Edit) and item.add}
    note(f"{label}: names each file of the reader that it changes", all(f"`{file}`" in saved for file in edited))


def stay_names(take: build.Take) -> set[str]:
    """The files that `remove` leaves, because the reader's own code may need them."""
    return {name for name in files_of(take) if Path(name).name in build.PARTS[take.part].get("stay", [])}


def try_page(label: str, path: str, take: build.Take) -> None:
    """A page that adds one part with fixed places, with part.sh."""
    sections = build.part_sections([take], PATCHES)
    same_commands(label, path, sections)
    if not PATCHES[take.key]:
        try_by_hand(label, sections, take)
        return
    steps, chosen = by_key(sections), {take}
    [look], [add] = ([item for item in steps[key] if isinstance(item, build.Do)] for key in ("look", "add"))
    own, wanted = build.files_of(take, PATCHES), files_of(take)
    home = new_folder(f"part {label}")

    repo = reader_of(home, "all")
    before = names(repo)
    page_starts(label, sections, repo)
    follow(label, look, repo, chosen)
    note(f"{label}: look writes nothing", names(repo) == before and not status(repo, EACH)[1:], str(status(repo)))
    follow(label, add, repo, chosen)
    steps_done(label, sections, repo, chosen)
    note(f"{label}: all is saved, and nothing else", wanted <= set(git("ls-files", repo).splitlines()) and not status(repo), str(status(repo)))
    loose_kept(label, repo)
    page = repo / "AGENTS.md"
    had = page.exists() and OWN_ROW in page.read_text(encoding="utf-8")
    take_out(label, repo, take)
    works(f"{label}: git commit after remove", 'git commit -q -m "Remove a part"', repo)
    note(f"{label}: nothing of the part is left, and a row of the reader stays", not (wanted - stay_names(take)) & set(git("ls-files", repo).splitlines()) and (not had or OWN_ROW in page.read_text(encoding="utf-8")))
    if not stay_names(take):
        works(f"{label}: added again", add.run, repo)

    if any(isinstance(item, build.Edit) and item.under for section in sections for item in section.items):
        repo = reader_of(home, "without the row")  # a reader without the file that gets a row skips that step
        works(f"{label}, without the file that gets a row: {add.run}", add.run, repo)
        [chosen_files] = [item for item in steps["check"] if isinstance(item, build.Do) and item.run == build.CHOSEN]
        lines = run(chosen_files.run, repo)[1].splitlines()
        note(f"{label}, without the file that gets a row: the page promises only what is there", {line[3:] for line in lines} == wanted and all(line.startswith("A ") for line in lines), str(lines))

    [remove] = [item for item in steps["remove"] if isinstance(item, build.Do) and item.run.startswith(f"{build.PART} remove")]
    repo = reader_of(home, "changed")
    works(f"{label}: added", add.run, repo)
    fill_blanks(repo)
    commit(repo)
    free = [name for name in own if name not in stay_names(take)]
    edited = free[0]
    renamed = free[1:][-1:]
    (repo / edited).write_bytes((repo / edited).read_bytes() + b"# My own words\n")
    words = (repo / edited).read_bytes()
    for name in renamed:  # and a file of the reader where one of ours was
        (repo / name).rename(repo / f"{name}.mine")
    commit(repo)
    for name in renamed:
        (repo / name).write_text("draft\n")
    code, out = run(remove.run, repo)
    note(f"{label}: a changed file stays", code == 0 and f"kept, because you changed it or took it out of Git: {edited}" in out.splitlines(), out)
    note(f"{label}: it is there word for word, and so is what was renamed", (repo / edited).read_bytes() == words and all((repo / f"{name}.mine").is_file() and (repo / name).read_text() == "draft\n" for name in renamed))
    note(f"{label}: no other file of the part is left", not [name for name in own if name not in (edited, *renamed) and name not in stay_names(take) and (repo / name).exists()], str(names(repo)))
    linked = build.DEAD in " ".join(item if isinstance(item, str) else item.after for item in steps["remove"])
    note(f"{label}: the page speaks of a link that leads nowhere where one can be", linked == bool(links_of(take)))
    if linked:
        unlink(label, repo, {name for name in own if name.endswith(".md")})
    if [line for line in status(repo) if line[0] not in " ?"]:
        works(f"{label}: git commit", 'git commit -q -m "Remove a part"', repo)

    for edited in free[1:] if linked else []:  # with links between the files, each one may be the one that stays
        repo = reader_of(home, f"changed {edited}")
        works(f"{label}: added", add.run, repo)
        fill_blanks(repo)
        commit(repo)
        write(repo / edited, (repo / edited).read_bytes() + b"# My own words\n")
        words = (repo / edited).read_bytes()
        commit(repo)
        code, out = run(remove.run, repo)
        note(f"{label}, {edited} changed: it stays, word for word", code == 0 and f"kept, because you changed it or took it out of Git: {edited}" in out.splitlines() and (repo / edited).read_bytes() == words, out)
        note(f"{label}, {edited} changed: no other file of the part is left", not [name for name in free if name != edited and (repo / name).exists()], str(names(repo)))
        unlink(f"{label}, {edited} changed", repo, {name for name in own if name.endswith(".md")})

    for state in ("not committed", "committed", "only in Git", "the same as ours"):  # a file of the reader in the way
        repo = reader_of(home, f"taken, {state}")
        data = build.sources(*take.key)[build.own_files(PATCHES[take.key])[0]][0].read_bytes() if state == "the same as ours" else b"mine\n"
        write(repo / own[0], data)
        if state != "not committed":
            commit(repo)
        if state == "only in Git":
            git(f"update-index --skip-worktree {own[0]}", repo)
            (repo / own[0]).unlink()
        code, out = run(add.run, repo)
        note(f"{label}: a file in the way, {state}: it stays as it is", code == 0 and f"keep {own[0]}: you have a file of that name" in out and ((repo / own[0]).read_bytes() == data if state != "only in Git" else not (repo / own[0]).exists()) and all((repo / name).is_file() for name in own[1:]) and (len(own) > 1 or "Nothing to add." in out and not (repo / ".parts").exists()), out)
        if state == "the same as ours" and len(own) > 1:  # it is not in the note, so `remove` does not see it
            commit(repo)
            code, out = run(remove.run, repo)
            note(f"{label}: a file in the way, {state}: remove keeps it", code == 0 and (repo / own[0]).read_bytes() == data and own[0] not in out, out)

    linked_to = next((name for name in own if "/" in name), None)
    if linked_to:
        for state in ("not committed", "committed"):
            repo = reader_of(home, f"linked, {state}")
            there = home / f"elsewhere, {state}" / "mine.txt"
            write(there, "mine\n")
            (repo / linked_to.partition("/")[0]).symlink_to(there.parent, target_is_directory=True)
            commit(repo) if state == "committed" else None
            code, out = run(look.run, repo)
            note(f"{label}: a folder is a link, {state}: look stops, and nothing is written", code != 0 and "is a link to another place" in out and [path for path in there.parent.rglob("*")] == [there], out)

    repo = reader_of(home, "inside")
    for folder in ("inside", "docs", ".github"):
        (repo / folder).mkdir()
        for item in (look, add):
            code, out = run(item.run, repo / folder)  # Git runs the script from the top folder, so the path stays
            note(f"{label}: stops inside {folder}/", code != 0 and "stop: Go to the top folder" in out and not names(repo), out)

    if "many" in steps:
        in_folder(label, sections, reader_of(home, "several"), take)
    if "older" in steps:  # not for a part that no older page added here
        try_older_fixed(label, steps["older"], reader_of(home, "without a path"), take)


def try_older_fixed(label: str, section: list, repo: Path, take: build.Take) -> None:
    """An older page added the files with `git apply`, and the reader follows "Added it without a path?"."""
    label, note_file = f"{label}, without a path", f".parts/{take.part}.toml"
    files = {build.at(".", name): file.read_bytes() for name, (file, _) in build.sources(*take.key).items()}
    for name, data in {**files, note_file: b"files = []\n"}.items():
        write(repo / name, data)
    filled = {name for name, data in files.items() if b"FILL_ME_IN" in data}
    fill_blanks(repo)
    commit(repo)
    look = [item for item in section if isinstance(item, build.Do) and item.run.startswith("git --no-pager log ")]
    [gone] = [item for item in section if isinstance(item, build.Do) and item.run.startswith("git rm ") and note_file in item.run.split(" ")]
    named = [name for name in files if name in gone.run.split(" ")]
    said = " ".join(item if isinstance(item, str) else item.say for item in section)
    words = ["Take out of the next command each such name", "Older pages told some readers to leave it out"] if named else ["Only the note goes"]
    note(f"{label}: the page guards the files of the reader before it takes them out", len(look) == bool(named) and all(one in said for one in words) and (not named or section.index(look[0]) < section.index(gone)), said)
    theirs = next((name for name in named if name not in filled), None)
    if theirs:  # somebody has written in one of the files since
        write(repo / theirs, "the words of a teammate\n")
        commit(repo)
    for item in look:
        code, out = run(item.run, repo)
        note(f"{label}: the look shows which file was changed", code == 0 and [name for name in files if out.splitlines().count(name) > 1] == ([theirs] if theirs else []), out)
    works(f"{label}: git rm", " ".join(word for word in gone.run.split(" ") if word != theirs), repo)
    works(f"{label}: git commit", f'git commit -q -m "Remove the files of {take.part}"', repo)
    stay = {*filled, *stay_names(take), *([theirs] if theirs else [])}
    wrong = [name for name in files if (repo / name).is_file() != (name in stay)]
    note(f"{label}: only files with somebody's words, and those that stay, are left", not wrong and not (repo / note_file).exists() and not status(repo), f"{wrong} {status(repo)}")


def try_set(label: str, path: str, takes: list[build.Take]) -> None:
    """A page that adds several parts with one command."""
    sections = build.part_sections(takes, PATCHES)
    same_commands(label, path, sections)
    steps, chosen = by_key(sections), set(takes)
    [look], [add] = ([item for item in steps[key] if isinstance(item, build.Do)] for key in ("look", "add"))
    wanted = {name for take in takes for name in files_of(take)}
    home = new_folder(f"set {label}")
    repo = reader_of(home, "all")
    before = names(repo)
    page_starts(label, sections, repo)
    follow(label, look, repo, chosen)
    note(f"{label}: look writes nothing", names(repo) == before and not status(repo, EACH)[1:], str(status(repo)))
    follow(label, add, repo, chosen)
    steps_done(label, sections, repo, chosen)
    note(f"{label}: all is saved, and nothing else", wanted <= set(git("ls-files", repo).splitlines()) and not status(repo), str(status(repo)))
    loose_kept(label, repo)
    for take in [take for take in takes if PATCHES[take.key]]:
        take_out(label, repo, take)
        works(f"{label}: git commit after removing {take}", 'git commit -q -m "Remove a part"', repo)

    for some in [chosen - {take} for take in takes]:  # "To leave one out, delete its name"
        repo = reader_of(home, f"without {next(iter(chosen - some)).part}")
        for item in (look, add):
            works(f"{label}: {with_parts(item, some)}", with_parts(item, some), repo)
        left = {name for take in chosen - some for name in files_of(take)} - {name for take in some for name in files_of(take)}
        note(f"{label}: without {next(iter(chosen - some))}: none of its files is there", not left & names(repo), str(left & names(repo)))
        steps_done(f"{label}, without {next(iter(chosen - some))}", sections, repo, some, left=frozenset(left), omitted=frozenset(chosen - some))
        note(f"{label}: without {next(iter(chosen - some))}: all is saved", not status(repo), str(status(repo)))
        lines = {line for take in takes for item in build.shared(take) for line in item["add"].splitlines() if line.startswith(("|", "- "))}
        kept = {line for take in some for item in build.shared(take) for line in item["add"].splitlines()}
        unwanted = {line for take in chosen - some for item in build.shared(take) for line in item["add"].splitlines()} & lines - kept
        there = [line for file in git("ls-files", repo).splitlines() for line in (repo / file).read_text(encoding="utf-8", errors="replace").splitlines() if line in unwanted]
        note(f"{label}: without {next(iter(chosen - some))}: no row or point of it was added", not there, str(there))

    bring = [take for take in takes if "AGENTS.md" in build.own_files(PATCHES[take.key])]
    if bring:  # a reader who has an AGENTS.md
        repo, own = reader_of(home, "own AGENTS.md"), "# Mine\n\n## Where new things go\n| New thing | Goes in |\n|---|---|\n| Code | `lib/` |\n"
        (repo / "AGENTS.md").write_text(own, encoding="utf-8")
        commit(repo)
        works(f"{label}, with an own AGENTS.md: {look.run}", look.run, repo)
        code, out = run(add.run, repo)
        note(f"{label}, with an own AGENTS.md: it stays", code == 0 and "keep AGENTS.md: you have a file of that name" in out, out)
        steps_done(f"{label}, with an own AGENTS.md", sections, repo, chosen, theirs=True)
        page = (repo / "AGENTS.md").read_text(encoding="utf-8")
        missing = [line for take in chosen - set(bring) for item in build.shared(take) for line in item["add"].splitlines() if line not in page]
        note(f"{label}: the reader's own words stay, and each row and section is there", page.startswith(own) and not missing, f"{missing} {page}")
        note(f"{label}, with an own AGENTS.md: all is saved", not status(repo), str(status(repo)))


def links_of(take: build.Take) -> list[tuple[str, str]]:
    """The links from one of the files of a part to another."""
    own = build.own_files(PATCHES[take.key])
    found = [(name, link) for name, (file, _) in build.sources(*take.key).items() if name.endswith(".md") for link in re.findall(r"\]\(([^)#\s:]+)(?:#[^)]*)?\)", file.read_text(encoding="utf-8"))]
    return [(name, link) for name, link in found if os.path.normpath(Path(name).parent / link).replace(os.sep, "/") in own]


def dead_links(repo: Path) -> list[tuple[str, str]]:
    """The saved pages with a link to what Git does not hold: other people would find nothing there."""
    saved = git("ls-files", repo).splitlines()
    return [(page, link) for page in saved if page.endswith(".md") and (repo / page).is_file()
            for link in re.findall(r"\]\(([^)#\s:]+)(?:#[^)]*)?\)", (repo / page).read_text(encoding="utf-8"))
            if not any(f"{name}/".startswith(os.path.normpath(Path(page).parent / link).replace(os.sep, "/") + "/") for name in saved)]


def unlink(label: str, repo: Path, pages: set[str]) -> None:
    """Take out of these pages each link that leads nowhere, and choose them, as the page of a part says."""
    saved = set(git("ls-files", repo).splitlines())
    for page in pages & saved:
        path = repo / page
        if not path.is_file():
            continue
        path.write_text(re.sub(r"\[([^\]]*)\]\(([^)#\s:]+)(#[^)]*)?\)", lambda link: link[0] if os.path.normpath(Path(page).parent / link[2]).replace(os.sep, "/") in saved else link[1], path.read_text(encoding="utf-8")), encoding="utf-8")
        works(f"{label}: git add {page}, without the links that lead nowhere", f"git add {page}", repo)


def try_older_rows() -> None:
    """An AGENTS.md from before the arrangements has a row for every test. After the page, no two rows send the same test to two places."""
    for take, item in [(take, item) for take in map(lambda key: build.Take(*key), PATCHES) for item in build.shared(take) if item["replace"] and item["under"] and "test of one feature" in item["add"]]:
        if take.eco == "vite":
            continue  # these tests are in src/ in any case, and an older AGENTS.md for Vite does not exist
        repo = own_project(new_folder(f"older rows {take} {take.eco}") / "project")
        page = repo / "AGENTS.md"
        page.write_text(f"## {item['under']}\n\n| New thing | Goes in |\n|---|---|\n{item['replace']}\n| Test | `tests/NAME` |\n", encoding="utf-8")
        [change] = [one for section in build.part_sections([take], PATCHES) for one in section.items if isinstance(one, build.Edit) and one.under]
        edit(change, repo)
        for words in re.findall(r'Is there also a row "Test"\? Change its first word to `([^`]+)`', change.after):
            page.write_text(page.read_text(encoding="utf-8").replace("| Test |", f"| {words} |"), encoding="utf-8")
        text = page.read_text(encoding="utf-8")
        note(f"{take} {take.eco}, with an older AGENTS.md: one place for a test of a feature", item["add"] in text and "| Test |" not in text and "| Test, if no other row fits |" in text, text)


LOCKS = ("uv.lock", "package-lock.json", "go.sum", "Cargo.lock")


def ignore_locks(label: str, folder: Path) -> None:
    """This reader ignores the lock files in all projects, as some lists for a global ignore file do."""
    hidden = new_folder(f"ignored everywhere {label}") / "ignore"
    hidden.write_text("".join(f"{name}\n" for name in LOCKS))
    git(f'config core.excludesFile "{hidden.as_posix()}"', folder)


def locks_kept(label: str, folder: Path) -> None:
    """Git holds each lock file, although the reader ignores them in all projects."""
    there = {path.relative_to(folder).as_posix() for name in LOCKS for path in folder.rglob(name) if not {"node_modules", ".venv", ".next"} & set(path.relative_to(folder).parts)}
    lost = there - set(git("ls-files", folder).splitlines())
    if (folder / "go.mod").exists() and run("git check-ignore --no-index go.sum", folder, "")[0] != 1:  # Go writes it with the first package of others
        lost.add("go.sum")
    note(f"{label}: the lock files are saved, also if the reader ignores them in all projects", not lost, str(lost))


def rust_only(label: str, folder: Path) -> None:
    """What the page says about the row "Test": it stays exactly when there is a test."""
    if is_ours(folder / "AGENTS.md"):
        tests = [path for path in [*folder.glob("src/*.rs"), *folder.glob("tests/*.rs"), *folder.glob("*/src/*.rs")] if "#[test]" in path.read_text(encoding="utf-8")]
        rows = [line for line in (folder / "AGENTS.md").read_text(encoding="utf-8").splitlines() if line.startswith("| Test | `")]
        note(f"{label}: AGENTS.md has the row Test exactly if there is a test", bool(tests) == bool(rows), f"{tests} {rows}")


# What find() in finds_assets does, in the words of the README. Change the one only with the other.
SEARCH = "With an engine of your own: start at the program file (in Rust, `std::env::current_exe()`) and go up, folder by folder, until one holds this folder, at its path from the top of your project."
RENAME = "put it beside the program, at the same path. If the path begins with the name of the program, give the program another name."


def finds_assets(label: str, folder: Path) -> None:
    """The README of the assets says how a game with an engine of its own finds them. Here the engine does that.

    At the usual path, and at one that the reader chose: in the folder of the game, which has the name of the program.
    """
    said = (folder / "assets" / "README.md").read_text(encoding="utf-8")
    if not note(f"{label}: assets/README.md says how the search goes, and when the program needs another name", SEARCH in said and RENAME in said, said):
        return
    for path in ("assets", "game/assets"):
        found, here = f"found at {path}", f"{label}, {path}/"
        repo = copy_of(folder, f"finds assets {path.replace('/', ' ')} {label}")
        if path != "assets":
            git(f"mv assets {path}", repo)
        with (repo / "engine" / "src" / "lib.rs").open("a", encoding="utf-8") as file:
            file.write(f'\npub fn find(name: &str) -> std::path::PathBuf {{\n    let program = std::env::current_exe().unwrap();\n    program.ancestors().skip(1).map(|folder| folder.join(name)).find(|path| path.is_dir()).unwrap()\n}}\n\n#[test]\nfn finds_a_file() {{\n    assert_eq!(std::fs::read_to_string(find("{path}").join("textures/hero.txt")).unwrap().trim_end_matches([\'\\r\', \'\\n\']), "{found}");\n}}\n')
        write(repo / "game" / "src" / "main.rs", f'fn main() {{\n    print!("{{}}", std::fs::read_to_string(engine::find("{path}").join("textures/hero.txt")).unwrap());\n}}\n')
        write(repo / path / "textures" / "hero.txt", f"{found}\n")
        for place in ("", "game"):
            code, out = run("cargo run -p game", repo / place)
            note(f"{here}: the game finds a file there, started in {place or 'the top folder'}", code == 0 and found in out.splitlines(), out)
        works(f"{here}: cargo test --workspace", "cargo test --workspace", repo)
        works(f"{here}: cargo build --release", "cargo build --release", repo)
        sent = new_folder(f"sent game {path.replace('/', ' ')} {label}") / "a game"  # a folder with a space
        end_of_name = ".exe" if os.name == "nt" else ""
        program = "game" + end_of_name
        name = "my game" + end_of_name if path.split("/")[0] == "game" else program
        sent.mkdir()
        shutil.copy2(repo / "target" / "release" / program, sent / name)
        shutil.copytree(repo / path, sent / path)
        shutil.rmtree(repo / "target")  # nothing of the project is left to find
        done = subprocess.run([str(sent / name)], cwd=sent.parent, env=ENV, capture_output=True, text=True)
        note(f"{here}: the program and the folder side by side work elsewhere", done.returncode == 0 and done.stdout == f"{found}\n", done.stdout + done.stderr)


def try_rust_example() -> None:
    """The page says that the tests build the example and do not run it."""
    repo = own_project(new_folder("rust example") / "project")
    works("rust example: cargo init", "cargo init --lib --vcs none --name example", repo)
    for path, _ in build.sources("example", "rust").values():
        (repo / "examples").mkdir()
        page = repo / "examples" / path.name
        text = path.read_text(encoding="utf-8")
    for words, passes in {text: True, text.replace("println!", "panic!"): True, text.replace("println!", "no_such_name!"): False}.items():
        page.write_text(words, encoding="utf-8")
        code, out = run("cargo test", repo)
        note(f"rust example: the tests {'pass' if passes else 'fail'} with {words.split('    ')[1].split('(')[0]}", (code == 0) == passes and "panicked" not in out, out)
        code, out = run("cargo build --all-targets", repo)
        note("rust example: the check without tests sees the same", (code == 0) == passes, out)


def try_cargo_workspace() -> None:
    """A package at the top and a member below it. The check has to see a test that fails in the member, and Git no build results."""
    repo = own_project(new_folder("cargo workspace") / "project")
    for name, text in {"Cargo.toml": '[package]\nname = "top"\nedition = "2024"\n\n[workspace]\nmembers = ["below"]\n', "src/lib.rs": "", "below/Cargo.toml": '[package]\nname = "below"\nedition = "2024"\n', "below/src/lib.rs": "#[test]\nfn member() {}\n"}.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text)
    works("cargo workspace: cargo generate-lockfile", "cargo generate-lockfile", repo)
    commit(repo)
    git(f"clone -q {build.SOURCE} {build.NEAR}", repo)
    for part in ("ci", "gitignore"):
        works(f"cargo workspace: {part} is added", adds(build.Take(part, "rust")), repo)
    failed = run_workflow(repo, workflow_steps(repo))
    note("cargo workspace: the check passes", failed is None, str(failed))
    note("cargo workspace: Git shows no build results", (repo / "target").is_dir() and not [line for line in status(repo) if line.startswith("??")], str(status(repo)))
    (repo / "below" / "src" / "lib.rs").write_text("#[test]\nfn member() {\n    panic!()\n}\n")
    failed = run_workflow(repo, workflow_steps(repo))
    note("cargo workspace: the check sees a test that fails in a member", failed is not None and failed[0].startswith("cargo test"), str(failed))


def try_go_names() -> None:
    """The reader has tests and an example with the names that come to mind first. Go allows each name once in a package."""
    repo = own_project(new_folder("go names") / "project")
    for name, text in {"go.mod": "module example.com/x\n", "main.go": "package main\n\nfunc main() {}\n", "doc_test.go": "package main\n\nimport \"testing\"\n\nfunc Example() {}\n\nfunc Example_works() {}\n\nfunc TestFirst(t *testing.T) {}\n\nfunc Test(t *testing.T) {}\n"}.items():
        (repo / name).write_text(text)
    git(f"clone -q {build.SOURCE} {build.NEAR}", repo)
    for part in ("first-test", "example"):
        code, out = run(adds(build.Take(part, "go")), repo)
        note(f"go names, {part}: added", code == 0, out)
    for line in ("go vet ./...", "go test ./..."):
        code, out = run(line, repo)
        note(f"go names: {line}, beside an example of the reader", code == 0, out)
    # The page of the part "gitignore" says which line keeps a built program out. The program is called "x".
    code, out = run(adds(build.Take("gitignore", "go")), repo)
    note("go names, gitignore: added", code == 0, out)
    # A program called "docs", with the folder of the part "docs-dev": the command of the page still builds, and the rule hides no page.
    code, out = run(adds(build.Take("docs-dev", None)), repo)
    note("go names, docs-dev: added", code == 0, out)
    write(repo / "go.mod", "module example.com/docs\n")
    said = re.findall(r"`(go build -o bin/ \.)`", build.say(build.Take("gitignore", "go"), "more"))
    note("go names: the page of gitignore names the command that builds", len(said) == 1, str(said))
    for line in said:
        works(f"go names: {line}, for a program called docs", line, repo)
    write(repo / "docs" / "dev" / "new.md", "# New\n")
    seen = git("status --short --untracked-files=all", repo).splitlines()
    note("go names: Git sees main.go and a new page in docs/, and no program", any(line.endswith(" main.go") for line in seen) and any(line.endswith("docs/dev/new.md") for line in seen) and any((repo / "bin").glob("docs*")) and not any(" bin/" in line for line in seen), str(seen))
    for name in ("my-project", "cmd"):  # a program in cmd/NAME, built into bin/: the names that a rule could confuse with a folder
        write(repo / "cmd" / name / "main.go", "package main\n\nfunc main() {}\n")
        works(f"go names: go build -o bin/ ./cmd/{name}", f"go build -o bin/ ./cmd/{name}", repo)
        seen = git("status --short --untracked-files=all", repo).splitlines()
        note(f"go names: Git sees cmd/{name}/main.go and no program in bin", any(line.endswith(f"cmd/{name}/main.go") for line in seen) and any((repo / "bin").glob(f"{name}*")) and not any(" bin/" in line for line in seen), str(seen))
    write(repo / "cmd" / "x" / "health.go", "package main\n")
    seen = git("status --short --untracked-files=all", repo).splitlines()
    note("go names: Git sees a new file in the folder cmd/x, and not the program", any(line.endswith("cmd/x/health.go") for line in seen) and not any(re.search(r" x(\.exe)?$", line) for line in seen), str(seen))


def try_ci_in_a_folder() -> None:
    """The project is in a folder that the workflow does not name. Do what the page says: then every step runs there, and none is skipped."""
    for eco in build.ecosystems_of("ci"):
        repo, take = own_project(new_folder(f"ci folder {eco}") / "project"), build.Take("ci", eco)
        file, words = repo / ".github" / "workflows" / "check.yml", build.say(take, "fit")
        file.parent.mkdir(parents=True)
        text, new = "\n".join(build.added(PATCHES["ci", eco], ".github/workflows/check.yml")) + "\n", {"": "backend"}
        needs = " ".join(item for item in by_key(build.part_sections([take], PATCHES))["before"] if isinstance(item, str))
        [named] = re.findall(r"not in (.*?)\? Use your own folders instead, in all that follows\.", needs) or ["`web/` and `api/`"] if "in each `working-directory` and each `hashFiles`" in words else [""]
        note(f"ci in a folder, {eco}: the page speaks of other folders before it names one", not named or "web/" not in needs.partition("Are your programs not in")[0], needs)
        if named:
            new = {old: f"apps/{old}" for old in re.findall(r"`([^`]+)/`", named)}
            for old, name in new.items():
                text = re.sub(rf"(working-directory: |hashFiles\('){old}\b", rf"\g<1>{name}", text)
        else:
            [(above, line)] = re.findall(r"Below `([^`]+)`, add the line `([^`]+)`", words)
            text = re.sub(rf"(?m)^( *){re.escape(above)}\n", rf"\g<0>\g<1>{line}\n", text)
        file.write_text(text, encoding="utf-8")
        checks = [item for part in build.PARTS for item in build.asked(part, eco, "checks")]
        for item in checks:
            place = next(repo / name / item["file"].removeprefix(old).lstrip("/") for old, name in new.items() if item["file"].startswith(old))
            place.parent.mkdir(parents=True, exist_ok=True)
            place.write_text("")
        steps = workflow_steps(repo)
        lost = [line for line, place in steps if line != "pipx install uv" and not any(place.is_relative_to(repo / name) for name in new.values())]
        note(f"ci in a folder, {eco}: each step runs in the folder of the reader", bool(steps) and not lost, str(lost))
        for line in [line for item in checks for line in item["run"]]:
            found = [run(f"npx() {{ echo ran; }}; npm() {{ echo ran; }}; {step}", place, BASH)[1] if place.is_dir() else "no folder" for step, place in steps if line in step]
            note(f"ci in a folder, {eco}: not skipped: {line}", "ran" in found, str(found))


def try_by_hand(label: str, sections: list[build.Section], take: build.Take) -> None:
    """A part without files: the reader puts a section into a file, new or already there, and takes it out again."""
    steps = by_key(sections)
    [[change, add]] = [items for key, items in steps.items() if key.startswith("shared")]
    for state in ("no file yet", "a file of the reader", "an own section"):
        repo = own_project(new_folder(f"part {label}, {state}") / "project")
        page = repo / change.file
        if state != "no file yet":
            page.write_text("# Mine\n\nmy own words\n" + ("\n## Limits\n- **Who may merge:** nobody on Fridays.\n" if state == "an own section" else ""), encoding="utf-8")
            commit(repo)
        before = page.read_text(encoding="utf-8") if page.exists() else ""
        note(f"{label}, {state}: starts from saved work, and the page names the file that it changes", any(f"`{build.START}`" in item and f"`{change.file}`" in item for item in steps["before"]) and may_start(repo))
        if state == "an own section":
            note(f"{label}, {state}: the page says to add only what is missing", "Put only the points that you miss into your own section." in change.after)
            change = change._replace(add="\n".join([line for line in change.add.splitlines() if line.startswith("- ")][:2]))
        note(f"{label}, {state}: can be changed as the page says", edit(change, repo) and page.read_text(encoding="utf-8").startswith(before))
        follow(label, add, repo, {take})
        mark, lines = "M" if before else "A", run(steps["check"][0].run, repo)[1].splitlines()
        note(f"{label}, {state}: only this file is chosen, as the page says", lines == [f"{mark}  {change.file}"] and f"`{mark}`" in steps["check"][0].after, str(lines))
        loose_kept(f"{label}, {state}", repo)
        commit(repo)
        take_out(f"{label}, {state}", repo, take, real=True)
        note(f"{label}, {state}: only the section is gone", (page.read_text(encoding="utf-8").strip() if page.exists() else "") == before.strip())


def at_top(take: build.Take, name: str) -> str:
    """Where the reader has a file such as AGENTS.md: at the top, if the page of the part says so, or in the folder of the part."""
    many = " ".join(item for item in by_key(build.part_sections([take], PATCHES)).get("many", []) if isinstance(item, str))
    return name if not take.folder or f"but `{name}`" in many else f"{take.folder}/{name}"


def take_out(label: str, repo: Path, take: build.Take, real: bool = False, theirs: frozenset[Path] = frozenset()) -> None:
    """Remove a part from saved work, as its page says, also the files that the reader has changed.

    Only a real project has what the last step of the page has installed and written. `theirs`: files of ours that the reader goes on using.
    """
    section = by_key(build.part_sections([take], PATCHES))["remove"]
    *undo, look = [item for item in section if isinstance(item, build.Do) and not item.run.startswith("git commit ")]
    remove = undo.pop(0) if PATCHES[take.key] else None  # a part without files is only words in a file of the reader
    said = " ".join(item for item in section if isinstance(item, str) and item != build.say(take, "needed"))  # that is for a reader who keeps something
    before = status(repo, EACH)
    folder = f"{take.folder}/" if take.folder else ""
    if remove:
        line = f"{build.PART} remove {build.word_of(take)}"
        free = build.PARTS[take.part].get("free")
        under = build.base(take) if free else "."  # a free part: its page prints the path too
        page, typed = section, remove.run
        if free:
            page, typed = by_key(build.free_sections(take.part, under))["remove"], f"{build.PART} remove {take.part}={under}"
        shown = [row for item in page if isinstance(item, build.Do) and item.run == typed for row in item.prints if row.startswith(("removed: ", "kept, "))]
        kept = repo / build.note_of(take.word, build.base(take))
        noted = [build.at(under, name) for name in re.findall(r'(?m)^"(.+)" = ', kept.read_text(encoding="utf-8"))] if kept.is_file() else []
        code, out = run(line, repo)
        note(f"{label}, removed: {line}", code == 0, out)
        printed = [row.replace(f": {folder}", ": ", 1) for row in out.splitlines() if row.startswith(("removed: ", "kept, ", "gone already: "))]
        name_of = lambda row: row.partition(": ")[2]
        other = {name_of(row) for row in printed if row.startswith("gone already: ") or f"`{row}`" in said}  # as the page says it may be
        wrong = [f"printed, not on the page: {row}" for row in printed if row not in shown and f"`{row}`" not in said and not row.startswith("gone already: ")]
        wrong += [f"on the page, not printed: {row}" for row in shown if name_of(row) in noted and row not in printed and name_of(row) not in other]
        wrong += [f"nothing is printed for {name}" for name in noted if name not in map(name_of, printed)]
        wrong += [f"the page names a file that the part has not: {name_of(row)}" for row in shown if name_of(row) not in [build.at(under, name) for name in build.own_files(PATCHES[take.key])]]
        note(f"{label}, removed: what `remove` prints and what the page shows are the same", noted and not wrong, f"{noted} {wrong}")
        for name in re.findall(r"(?m)^kept, [^:]*: (.+)$", out):  # "If you do not need it, delete it and run `git add` with its name"
            if repo / name in theirs:
                continue
            (repo / name).unlink()
            works(f"{label}, removed: git add {name}, after deleting it", f"git add {name}", repo)
    for item in [item for item in build.shared(take) if item["replace"]]:  # by hand, as the page says
        path = repo / (at_top(take, item["file"]) if item["under"] else folder + item["file"])
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        note(f"{label}, removed: {item['file']} has the lines of this part", item["add"] in text or not real)
        if text:
            path.write_text(text.replace(item["add"], item["replace"]), encoding="utf-8")
        if item["under"]:
            line = f"git add {item['file']}"
            note(f"{label}, removed: the page shows the row that was there before", item["replace"] in said and f"If you changed it, run `{line}`" in said)
            if text:
                follow(f"{label}, removed", build.Do(line), repo, {take})  # Git may warn about line ends, and the page does not say that nothing is printed
    for item in undo:
        line, held = item.run, git("ls-files", repo).splitlines()
        if not real:
            line = " ".join(word for number, word in enumerate(line.split(" ")) if number < 2 or word in held) if line.startswith("git ") else ""
        if len(line.split(" ")) > 2:
            follow(f"{label}, removed", item if real else item._replace(sees=""), repo, {take}, line)
    for words in re.findall(r"[^?]*out of `[^`]+`.*?`git add [^`]+`\.", said):  # word by word: the place, the rows, and when to run the command
        last = "Was this the last test that `" in said
        name = at_top(take, "AGENTS.md")
        many = " ".join(item for item in by_key(build.part_sections([take], PATCHES)).get("many", []) if isinstance(item, str))
        for_all = last and not (repo / name).exists() and "**An `AGENTS.md` in the top folder:**" in many  # a workspace: one page and one command for all members
        name = "AGENTS.md" if for_all else name
        own = repo / folder / "src" / "lib.rs"  # Cargo gives a library a test of its own
        if last and (own.exists() and "#[test]" in own.read_text(encoding="utf-8")):
            continue
        if last and [part for part in build.PARTS for eco in build.ecosystems_of(part) if eco in (take.eco, None) and build.has(build.Take(part, eco), "tests") and (script_note(repo, build.Take(part, eco)) if for_all else has_take(repo, build.Take(part, eco, take.folder)))]:
            continue
        if "the lines that you added" in words:
            page = repo / name
            old = page.read_text(encoding="utf-8") if page.exists() else ""
            [ours] = [item["add"] for item in build.shared(take)]
            points = [line for line in ours.splitlines() if line.startswith("- ")]  # all that a reader with an own section has added
            left = old.replace(ours, "") if ours in old else "".join(line for line in old.splitlines(keepends=True) if line.strip("\r\n") not in points)
            note(f"{label}, removed: {name} had the lines that the page names", left != old or not real)
            if left == old:
                continue
            if left.strip():
                page.write_text(left, encoding="utf-8")
            else:
                page.unlink()
            works(f"{label}, removed: git add {name}, without the section", f"git add {name}", repo)
            continue
        page, word = repo / name, re.search(r"rows? .*?with `([^`]+)`|only that of `([^`]+)`", words)
        old = page.read_text(encoding="utf-8") if page.exists() else ""
        going = [line for line in old.splitlines() if line.startswith(("| Test |", "| Test one member |") if last else "|") and (not word or (word[2] and not take.folder) or (word[1] or word[2]) in line) and (last or f'"{line.split("|")[1].strip()}"' in words)]
        note(f"{label}, removed: {name} had the rows that the page names", bool(going) or not real)
        if going:
            page.write_text("".join(line for line in old.splitlines(keepends=True) if line.strip("\r\n") not in going), encoding="utf-8")
        if going or "If you changed it, run" not in words:
            works(f"{label}, removed: git add {name}", f"git add {name}", repo)
    note(f"{label}, removed: the page prints no command for files that may be the reader's", "git rm" not in look.after, look.after)
    code, out = run(look.run, repo)
    left = files_of(take) & set(git("ls-files", repo).splitlines()) - stay_names(take)
    note(f"{label}: removed again, and ready for a commit", code == 0 and not left and ("D  " in {line[:3] for line in out.splitlines()} or not remove and out != "") and all(line[:3] in ("D  ", "M  ") for line in out.splitlines()), f"{left} {out}")
    note(f"{label}: the page says that Git shows changed files too", "M  " not in {line[:3] for line in out.splitlines()} or "`M` before" in look.after, out)
    shown = [line for line in status(repo, EACH) if line[1] != " " and line not in before]
    if build.PARTS[take.part].get("ignores"):  # Git shows what it ignored before, and the page warns the reader
        note(f"{label}: the page says that nothing keeps a .env out of Git now", "Git shows `.env`" in look.after)
        shown = [line for line in shown if not line.startswith("??")]
    note(f"{label}: nothing is left out of that commit", not shown, str(shown))


def no_traces(label: str, folder: Path, take: build.Take) -> None:
    """The commit that removed a part took all of it: also what a tool had installed or written. The ignore file may name it, and the checks skip it."""
    word = build.PARTS[take.part].get("named")
    touched = {f"{take.folder}/{item['file']}".lstrip("/") for item in build.shared(take)}
    other = {file for path in (folder / ".parts").glob("*.toml") for file in (f".parts/{path.name}", *[build.at(build.load(path).get("path", "."), name) for name in build.load(path)["files"]])} - touched if (folder / ".parts").is_dir() else set()
    held = [name for name in git("ls-files", folder).splitlines() if Path(name).name not in (".gitignore", "check.yml") and name not in other] if word else []
    # Lock files name packages that others could use.
    found = [name for name in held if word in name or not name.endswith("package-lock.json") and word.encode() in (folder / name).read_bytes()]
    note(f"{label}: nothing in the project still names {take}", not found, str(found))


def table_of(page: Path) -> list[tuple[str, str, str]]:
    """The commands in AGENTS.md: what for, in which folder, and the command. For one member, the first."""
    return re.findall(r"^\| ([^|]+) \|(?: `([^`|]+)/` \|)? `([^`]+)` \|$", page.read_text(encoding="utf-8").split("## Where")[0].replace("MEMBER_FOLDER", "packages/my-lib"), re.M) if is_ours(page) else []


def still_works(label: str, folder: Path, **env: str) -> None:
    """In a fresh copy of what is saved, each command in AGENTS.md runs, and its checks pass, as on GitHub."""
    for what in ("AGENTS.md", "checks"):
        copy = copy_of(folder, f"fresh {what} {label}")
        if what == "checks":
            failed = run_workflow(copy, workflow_steps(copy))
            note(f"{label}: a fresh copy passes its own checks", failed is None, str(failed))
            continue
        for name, place, line in table_of(copy / "AGENTS.md"):
            if not name.startswith("Start") and "_NAME" not in line:  # the browser test starts the app
                works(f"{label}: a fresh copy, AGENTS.md, in {place or 'the top folder'}: {line}", line, copy / place, **env)


# Neither a program nor its tools read these, unless a file names them. A README.md at the top may be part of a package, and one beside the code keeps a folder.
TEXT = re.compile(r"\.github/ISSUE_TEMPLATE/.*|docs/.*\.md|(?!README)[^/]*\.md")


def only_text(folder: Path, commands_before: list[tuple[str, str, str]]) -> bool:
    """Whether the last commit changed only text that nothing reads: no command in AGENTS.md, no file that another file names, and no text if the project checks its links."""
    changed = [Path(name) for name in git("diff --no-renames --name-only HEAD~1 HEAD", folder).splitlines() if not name.startswith(".parts/")]
    if not all(TEXT.fullmatch(path.as_posix()) for path in changed) or table_of(folder / "AGENTS.md") != commands_before or (folder / "tests" / "check-text.sh").exists():
        return False
    # Large and small letters count as one, because macOS and Windows find the file either way. Each project has several files called README.md, so that name counts only with its folder. Code can also put a path together from words in quotes, or ask for all pages.
    words = {word for path in changed for word in ("/".join(path.parts[-2:]) if path.name == "README.md" else path.name, path.parent.as_posix()) if word != "."} | {"*.md"}
    words |= {word for path in changed for part in path.parts[:-1] for word in (f'"{part}"', f"'{part}'", f"{part}/*")}
    code, out = run(f"git grep -liF {' '.join(f'-e {shlex.quote(word)}' for word in sorted(words))} -- . :!.parts :!*/.parts", folder, "")
    print(f"{folder.parent.name}: {', '.join(sorted(words))}: named in {', '.join(out.splitlines()) or 'no other file'}", flush=True)
    return (code, out) == (1, "")


def without(label: str, finished: Path, *takes: build.Take) -> None:
    """Remove a single part from a copy of the finished project. Then the full round: install, and run all commands and checks.

    Parts of text get one full round together: with all parts in the list, this removes those that are only text.
    """
    together, texts = len(takes) > 1, []
    label = f"{label}, only {'the texts, all together,' if together else takes[0]} removed"
    folder = new_folder(label) / "project"
    git(f'clone -q --no-hardlinks "{finished.as_posix()}" "{folder.as_posix()}"', BASE)
    git(f"clone -q {build.SOURCE} {build.NEAR}", folder)
    for take in takes:
        name, before = f"{label}, {take}" if together else label, table_of(folder / "AGENTS.md")
        take_out(name, folder, take, real=True)
        works(f"{name}: git commit", 'git commit -m "Remove a part"', folder)
        no_traces(name, folder, take)
        if only_text(folder, before):
            texts.append(str(take))
        elif together:
            git("reset -q --hard HEAD~1", folder)
    if not together:
        if not texts:
            still_works(label, folder)
        return
    print(f"{label}: {', '.join(texts) or 'there are none'}", flush=True)
    if texts:
        still_works(label, folder)


def keeps_a_test(label: str, finished: Path, take: build.Take, reader: str) -> None:
    """The reader removes a part and wants to keep a test: ours as it was, ours after an edit, or only one of their own. With what the page says, it still runs."""
    label = f"{label}, {take} removed, but not {reader}"
    place = f"{take.folder}/" if take.folder else ""
    [name] = [name for name in build.own_files(PATCHES[take.key]) if re.search(r"(^|/)(test_|start\.e2e)|[._]test\.|^tests/\w+\.rs$", name)]
    section = by_key(build.part_sections([take], PATCHES))["remove"]
    said = " ".join(item for item in section if isinstance(item, str))
    stay = f"**Do you keep `{name}`, changed or not" in said and "Then do not remove this part" in said
    if reader == "our test" and "Do you keep" not in said:
        return  # the page promises nothing, and the test goes with its part
    if reader == "a test of their own" and "or only tests of your own?** Then do not remove" in said:
        return
    folder = new_folder(label) / "project"
    git(f'clone -q --no-hardlinks "{finished.as_posix()}" "{folder.as_posix()}"', BASE)
    git(f"clone -q {build.SOURCE} {build.NEAR}", folder)
    path = folder / place / name
    text = path.read_text(encoding="utf-8").replace('"../app/page"', '"@/app/page"') + f"{'#' if name.endswith('.py') else '//'} My own words\n"
    if reader == "a test of their own":
        if take.part == "example" and take.eco == "typescript":  # the test of the part runs the reader's own files
            [ending] = re.findall(r"the test needs a `?(.+?)`? file directly in `examples/`", said) or [".md"]
            (folder / place / f"examples/mine{ending}").write_text('export const mine = "mine";\n', encoding="utf-8")
        else:
            path = path.with_name(re.sub(r"^(test_)?[^._]+", r"\1mine", path.name))
            path.write_text(text.replace("Test_itWorks", "Test_mine").replace("Example_itWorks", "Example_mine"), encoding="utf-8")
    elif reader == "our test after an edit":
        path.write_text(text, encoding="utf-8")
    commit(folder)
    words = path.read_bytes()
    if not stay or path.name != Path(name).name:  # part.sh keeps each file that was changed
        _, *undo, _ = [item for item in section if isinstance(item, build.Do) and not item.run.startswith("git commit ")]
        works(f"{label}: part remove", adds(take, action="remove"), folder)
        for item in undo:
            follow(label, item, folder, {take})
        works(f"{label}: git commit", 'git commit -m "Remove a part"', folder)
    note(f"{label}: it is there word for word", path.is_file() and path.read_bytes() == words and git("status --short", folder) == "", f"{path.is_file()} {git('status --short', folder)}")
    if not (stay and reader == "our test"):  # then nothing has changed, and the round "on another computer" has seen it
        still_works(label, folder)


def once_more(label: str, finished: Path, take: build.Take) -> None:
    """Remove a part that has steps in the workflow, and add it again. Meanwhile the reader ignores files such as those that it writes."""
    label = f"{label}, {take} removed and added again"
    folder = new_folder(label) / "project"
    git(f'clone -q --no-hardlinks "{finished.as_posix()}" "{folder.as_posix()}"', BASE)
    git(f"clone -q {build.SOURCE} {build.NEAR}", folder)
    mine = {folder / "web" / "api-types" / name: "mine\n" for name in ("notes.txt", ".env.local")} if take.part == "api-types" else {}
    for path, words in mine.items():
        path.write_text(words, encoding="utf-8")
    if mine:
        note(f"{label}: Git shows one file of the reader, and ignores the other", status(folder) == ["?? web/api-types/notes.txt"], str(status(folder)))
    for item in build.asked(*take.key, "checks"):  # the reader has worked with it, so its packages are there
        works(f"{label}: npm ci", "npm ci", folder / item.get("in", ""))
    take_out(label, folder, take, real=True)
    note(f"{label}: files of the reader survive the removal", all(path.exists() and path.read_text(encoding="utf-8") == words for path, words in mine.items()))
    if mine:
        [look] = re.findall(r"`(git ls-files [^`]*)` prints nothing", build.say(take, "needs"))
        there, away = folder / "web" / "api-types", new_folder(f"moved {label}")
        left = sorted(path.name for path in there.iterdir())
        note(f"{label}: only the packages and the files of the reader are left", left == sorted(["node_modules", *[path.name for path in mine]]), str(left))
        for name in left:
            (there / name).rename(away / name)
        for name in left:  # each of them alone stops the reader
            (away / name).rename(there / name)
            code, out = run(look, folder)
            note(f"{label}: the page stops the reader who still has {name}", code == 0 and out != "", out)
            (there / name).rename(away / name)
        code, out = run(look, folder)
        note(f"{label}: the page stops the reader who still has the empty folder", code == 0 and out != "", out)
        there.rmdir()
        other = folder / "web" / "API-Types"
        other.mkdir()
        code, out = run(look, folder)
        note(f"{label}: the page stops the reader who has {other.name} in another case", code == 0 and out != "", out)
        other.rmdir()
        note(f"{label}: without the folder, the page lets the reader go on", run(look, folder) == (0, ""))
    with (folder / ".gitignore").open("a", encoding="utf-8") as file:
        file.write("*.d.ts\npackage-lock.json\n")
    works(f"{label}: git commit", 'git add .gitignore; git commit -m "Remove a part"', folder)
    from_its_page(label, folder, take)
    still_works(label, folder)
    copy = copy_of(folder, f"changed {label}")
    steps = workflow_steps(copy)
    note(f"{label}: the workflow checks it again", all(any(line in step for step, _ in steps) for item in build.asked(*take.key, "checks") for line in item["run"]), str(steps))
    if take.part == "api-types":
        contract(label, copy, steps)


OWN_ROW = "| Our release | `scripts/release.sh` |"  # it names the same folder as a row of ours


def prepare(item: build.Edit, repo: Path) -> None:
    """The file of the reader that a page wants to change."""
    before = f"## {item.under}\n| New thing | Goes in |\n|---|---|\n{OWN_ROW}\n{item.replace}\n" if item.under else f"before\n{item.replace}\nafter\n" if item.replace else ""
    there = (repo / item.file).read_text(encoding="utf-8") if (repo / item.file).exists() else ""
    if before and not (item.under and f"## {item.under}\n" in there):  # in a set, another part may have brought the table
        write(repo / item.file, before)


def in_folder(label: str, sections: list[build.Section], repo: Path, take: build.Take) -> None:
    """A project in packages/ui: the page says to write =packages/ui behind the part, and the folder before each name of a file."""
    folder = "packages/ui"
    (repo / folder).mkdir(parents=True)
    wanted = build.files_of(take, PATCHES)
    files = [*wanted, *[item.file for section in sections for item in section.items if isinstance(item, build.Edit)], ".env"]
    word = f"{take.word}={folder}"
    for section in sections:
        for item in section.items if section.step and section.key not in ("clone", "finish") else []:
            if isinstance(item, build.Edit) and not item.under:
                edit(item, repo / folder)
            elif isinstance(item, build.Do) and item.run.startswith("git ") and not (section.key.startswith("shared") and "AGENTS.md" in item.run):
                line = f"{item.run.rsplit(' ', 1)[0]} {word}" if item.run.startswith(f"{build.PART} ") else " ".join(f"{folder}/{one}" if one in files else one for one in item.run.split(" "))
                code, out = run(line, repo)
                note(f"{label} in {folder}: {line}", code == 0, out)
                if "FILL_ME_IN" in line:
                    fill_blanks(repo)
    note(f"{label} in {folder}: all files and the note are there and saved", all((repo / folder / name).is_file() for name in wanted) and (repo / build.note_of(take.word, folder)).is_file() and not status(repo), str(status(repo)))
    loose_kept(f"{label} in {folder}", repo)
    theirs = [*build.blanks(PATCHES[take.key]), *[item.file for section in sections for item in section.items if isinstance(item, build.Edit)]]
    mine = next((name for name in wanted if name not in theirs and Path(name).name not in build.PARTS[take.part].get("stay", [])), None)
    if mine:
        write(repo / folder / mine, (repo / folder / mine).read_bytes() + b"# My own words\n")
        words = (repo / folder / mine).read_bytes()
        commit(repo)
    code, out = run(f"{build.PART} remove {word}", repo)
    note(f"{label} in {folder}: removed", code == 0, out)
    if mine:
        note(f"{label} in {folder}: a changed file stays, word for word", f"kept, because you changed it or took it out of Git: {folder}/{mine}" in out.splitlines() and (repo / folder / mine).read_bytes() == words, out)
    left = [name for name in wanted if name != mine and name not in theirs and Path(name).name not in build.PARTS[take.part].get("stay", []) and (repo / folder / name).exists()]
    note(f"{label} in {folder}: only the files with the reader's words are left", not left, str(left))


def is_ours(page: Path) -> bool:
    """A starter may write an AGENTS.md too, but never this heading."""
    return page.exists() and "## Where new things go" in page.read_text(encoding="utf-8")


def script_note(folder: Path, take: build.Take) -> list[Path]:
    """The notes that part.sh wrote for this part, wherever it put it."""
    return list(folder.glob(f"**/.parts/{take.word.replace('/', '.')}.*.toml")) + list(folder.glob(f".parts/{take.word.replace('/', '.')}.*.toml"))


def has_take(folder: Path, take: build.Take) -> bool:
    """Whether the project has this part."""
    return (folder / build.note_of(take.word, build.base(take))).exists()


def files_of(take: build.Take) -> set[str]:
    """What a part brings: its files and its note. part.sh names the note after the part and the path."""
    return {*build.files_of(take, PATCHES), build.note_of(take.word, build.base(take))} if PATCHES[take.key] else set()


def by_hand(components: list[build.Component], chosen: set[build.Take]) -> set[str]:
    """Files that the page tells this reader to write in, or to create."""
    return {item.file for section in build.kind_sections(components, PATCHES) for item in section.items if isinstance(item, build.Edit) and item.add and item.when.every and item.when.fits(chosen)}


def like_the_tree(label: str, components: list[build.Component], chosen: set[build.Take], files: list[str], other: dict, other_way: bool = False) -> None:
    """The tree on the page says what comes out: each line is there, and nothing else is."""
    shown = [place for place in build.places(components, PATCHES) if not place.by or chosen & set(place.by)]
    ways = [way for part in components if part.start for way in build.ECOSYSTEMS[part.eco][part.start].get("ways", [])]
    shown = [place for place in shown if place.name not in {way.get("makes") or way["write"][0] for way in ways if "makes" in way or "write" in way} - {other.get("makes"), *other.get("write", [])}]
    shown += [build.Place(name) for name in [*other.get("adds", []), *by_hand(components, chosen)]]
    taken = {take.part for take in chosen}
    for file, sign in build.made(components, build.kind_sections(components, PATCHES), PATCHES).items():
        with_, without = (set(re.findall(r"`([^`]+)`", text)) for text in (sign.partition("without")[0], sign.partition("without")[2]))
        if with_ <= taken and not without & taken:
            shown.append(build.Place(file))
    if not chosen and not any(part.start for part in components):  # this reader does not get to the step that writes it
        shown = [place for place in shown if place.name != ".gitignore"]
    if not chosen:  # uv writes this file with the first package, and the starter of a Python package installs none
        shown = [place for place in shown if place.name != "uv.lock"]
        files = [file for file in files if file != "uv.lock"]
    empty = [place.name for place in shown if not any(place.holds(file) for file in files) and not (place.only and other_way)]
    unsaid = [file for file in files if not any(place.holds(file) for place in shown)]
    note(f"{label}: the project looks like the tree on the page", not empty and not unsaid, f"only on the page: {empty}, only in the project: {unsaid}")


def walk(name: str, way: str, chosen: set[build.Take], other: dict | None = None, inside: str = "") -> Path | None:
    running = Running()
    try:
        return steps_of_a_kind(running, name, way, chosen, other, inside)
    finally:
        running.stop()


EACH = " --untracked-files=all"  # each loose file, not only its folder
SECRETS = (".env", ".env.local", ".env.production")
KEYS = ("server.pem", "server.key")  # private keys: only an ignore file of ours has lines for them


def write_secrets(folder: Path, places: list[str], names: tuple[str, ...] = SECRETS) -> None:
    for place in places:
        for name in names:
            (folder / place / name).write_text("KEY=dummy\n")


# The pages whose reader must end up with private keys out of Git. Written here: the file under trial does not say.
KEEP_KEYS = (
    "app-nextjs", "app-web-api", "backend-fastapi", "backend-go", "collection", "engine-rust", "monorepo", "novel",
    "package-go", "package-python", "package-rust", "package-typescript", "research", "service-go", "service-python-app",
)
PAGE_KEEPS_KEYS = ("python-app",)  # the page has the reader add the lines in step 1, so a copy has them with any parts
# Pages with several folders, without the part `gitignore`: the folders that an ignore file in Git still covers. At the
# top folder such a page writes into .git/info/exclude alone, which a copy does not have.
KEPT_BELOW = {"app-web-api": ("api", "web")}


def copy_keeps_keys(components: list[build.Component], chosen: set[build.Take]) -> bool:
    """Whether the files that Git holds name private keys. .git/info/exclude is not in a copy."""
    programs = [part for part in components if part.start]
    if not (chosen or programs):  # such a reader stops after step 1
        return False
    if any(take.part in ("gitignore", "env-example") for take in chosen) or any(part.eco in PAGE_KEEPS_KEYS for part in programs):
        return True
    return not any(take.part == "gitignore" for take in build.offered(components))  # the page writes the lines itself


def alembic(label: str, folder: Path, words: str) -> None:
    """Put the two lines into env.py, as the page says, and let Alembic write the SQL of a first change without a database."""
    env = folder / "migrations" / "env.py"
    code = env.read_text(encoding="utf-8")
    lines = re.findall(r"`(import os|config\.set_main_option\([^`]+)`", words)
    below = "config = context.config\n"
    note(f"{label}: env.py has the line that the page names", len(lines) == 2 and code.count(below) == 1, str(lines))
    env.write_text(code.replace(below, below + "".join(f"{line}\n" for line in lines)), encoding="utf-8")
    write(folder / ".env", "DATABASE_URL=postgresql://user:dummy%40secret@localhost/db\n")
    before = re.findall(r"write `([^`]+)` before each of its `alembic` commands", words)
    note(f"{label}: the page says what to write before an alembic command", len(before) == 1, str(before))
    before = before[0] if before else ""
    works(f"{label}: a first change of the tables", f'{before} alembic revision -m "first"', folder)
    status, out = run(f"{before} alembic upgrade head --sql", folder)
    note(f"{label}: Alembic reads the address from .env and writes the SQL", status == 0 and "CREATE TABLE alembic_version" in out, out)


def env_file(label: str, folder: Path, words: str) -> None:
    """The command that the page names for a project with a .env file hands the program what stands in that file."""
    said = re.findall(r"If you have a `\.env` file, start with `([^`]+)`", words)
    if not note(f"{label}: the page names the command for a .env file", len(said) == 1, str(said)):
        return
    rows = [line for name, _, line in table_of(folder / "AGENTS.md") if name.startswith("Start,")] if is_ours(folder / "AGENTS.md") else said
    note(f"{label}: the page and AGENTS.md name the same command for a .env file", rows == said, f"{said} {rows}")
    program, kept = folder / "main.py", (folder / "main.py").read_bytes()
    program.write_bytes(kept + b'\nimport os\n\nprint(os.environ.get("TRIAL_VALUE", "not set"))\n')
    write(folder / ".env", "TRIAL_VALUE=from-the-env-file\n")
    code, out = run(said[0], folder)
    note(f"{label}: {said[0]} gives the program the values of .env", code == 0 and "from-the-env-file" in out, out)
    program.write_bytes(kept)
    (folder / ".env").unlink()


def ends_on_sigterm(label: str, folder: Path, item: build.Do) -> None:
    """A server stops the built program with SIGTERM: it has to say its last word and end well."""
    built = folder / "bin" / "my-project"
    if not note(f"{label}: there is a built program", built.exists(), str(built)):
        return
    program = subprocess.Popen([str(built)], cwd=folder, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        first = program.stdout.readline()  # it listens for the signal before it writes this
        program.send_signal(signal.SIGTERM)
        rest = program.communicate(timeout=30)[0]
        note(f"{label}: the built program ends well on SIGTERM", item.sees in first and item.stops in rest and program.returncode == 0, f"{program.returncode} {first}{rest}")
    except subprocess.TimeoutExpired:
        note(f"{label}: the built program ends well on SIGTERM", False, "it runs on")
    finally:
        program.kill()
        program.wait()


def no_secrets(label: str, folder: Path, places: list[str], keys: bool = False, below: tuple[str, ...] = ()) -> None:
    """None may land in the commit. A fresh copy has only the ignore files that Git holds, not .git/info/exclude."""
    held = [name for name in git("ls-files", folder).splitlines() if Path(name).name in SECRETS + KEYS]
    note(f"{label}: no .env and no key in the commit", not held, str(held))
    copy = new_folder(f"secrets {label}")
    code, out = run(f'git clone -q --no-hardlinks "{folder.as_posix()}" .', copy, "")
    note(f"{label}: a fresh copy can be made", code == 0, out)
    covered = [place for place in places if (copy / ".gitignore").exists() or (copy / place / ".gitignore").exists()]
    write_secrets(copy, covered, SECRETS)
    if keys:
        write_secrets(copy, list(below) or sorted({"", *covered}), KEYS)
    out = git("status --short --untracked-files=all", copy)
    note(f"{label}: in a fresh copy, no .env{' and no key' if keys else ''} is shown in {covered}", not out, out)


ABOVE = {  # a project of somebody else in the folder above
    "pyproject.toml": '[project]\nname = "above"\nversion = "0"\nrequires-python = ">=3.11"\n',
    "package.json": '{"name": "above", "version": "0.0.0", "private": true}\n',
    "go.mod": "module above\n",
    "Cargo.toml": '[workspace]\nresolver = "3"\nmembers = []\n',
}


def said_of(sections: list[build.Section]) -> str:
    """The words of a page, without its commands."""
    return " ".join(item for section in sections for item in section.items if isinstance(item, str))


def steps_of_a_kind(running: Running, name: str, way: str, chosen: set[build.Take], other: dict | None, inside: str) -> Path | None:
    """Follow the page of a kind from an empty folder to the first commit, as a reader who takes these parts."""
    components, other = build.pages_of_all()[name], other or {}
    sections, label = build.kind_sections(components, PATCHES), f"{name}, {way}"
    home = folder = new_folder(f"kind {label}")
    served, asked, printed = set(), [], []
    programs = [part for part in components if part.start]
    places = ["", *{part.folder for part in programs} - {""}] if any("answer" in build.ECOSYSTEMS[part.eco] for part in programs) or any(build.PARTS[take.part].get("ignores") for take in build.offered(components)) or any("ignore_lacks" in build.ECOSYSTEMS[part.eco][part.start] and "must_ignore" in build.ECOSYSTEMS[part.eco][part.start] for part in programs) else []
    if inside:
        (home / inside).write_text(ABOVE[inside])
        kept = (home / inside).read_text()
    for section in sections:
        if not section.step or (not chosen and build.skipped(components, section.key)):
            continue
        if section.key == "save":
            write_secrets(folder, places, SECRETS)
            if name in KEEP_KEYS:
                write_secrets(folder, sorted({"", *places}), KEYS)
        for item in section.items:
            if isinstance(item, str) or not item.when.fits(chosen):
                continue
            if isinstance(item, build.Edit):
                if section.key == "create" and "write" in other:
                    written, item = item, item._replace(file=other["write"][0], add=other["write"][1])
                if item.say == build.PRINTED_ROWS:  # what `add` printed just now
                    item = item._replace(add=rows_printed("\n".join(printed)))
                    if not item.add:
                        continue
                    note(f"{label}: {item.file} takes the rows that `add` printed", edit(item, folder))
                    continue
                note(f"{label}: {item.file} can be changed as the page says", edit(rows_for(item, chosen), folder))
                continue
            if isinstance(item, build.Ask):
                asked.append(item.url)
                if not note(f"{label}: {item.url} shows {item.shows}", *ask(item, running)):
                    return
                continue
            if inside and item.fails and item.run in ("uv workspace dir", "cargo locate-project --workspace"):
                code, out = run(item.run, folder)
                note(f"{label}: the page stops the reader before anything is written", code == 0 and item.sees not in out and (home / inside).read_text() == kept and {p.name for p in home.iterdir()} == {inside}, out)
                return
            if item.serves and item.stops:  # a service: it has no address, and says that it runs and that it has stopped
                running.start(item.run, folder)
                note(f"{label}: {item.run} writes {item.sees}", running.writes(item.sees), running.output())
                if os.name != "nt":  # a script cannot press Ctrl and C for a program on Windows, so there it is only ended
                    note(f"{label}: Ctrl and C end it, and it writes {item.stops}", running.interrupt() and item.stops in running.output(), running.output())
                running.stop()
                served.add(item.run)
                continue
            if item.serves:
                address = next(later.url for later in section.items[section.items.index(item) + 1:] if isinstance(later, build.Ask))
                if not running.started and not wait_until_free(address):
                    note(f"{label}: {item.run}", False, f"another program uses {address}")
                    return
                running.start(item.run, folder)
                served.add(item.run)
                continue
            if running.started:
                running.stop()
                note(f"{label}: nothing is left running", all(wait_until_free(address) for address in asked))
            if item.takes and not chosen & {*item.takes, *item.more}:
                if chosen and len(programs) > 1:
                    continue  # a page with several programs says to skip a command without a name
                note(f"{label}: no command is left without the name of a part", False, item.run)
                return None
            line = with_parts(item, chosen)
            if other.get("swap") and section.key == "create":
                line = line.replace(*other["swap"])
            if section.key == "save" and line == "git add --all":
                before_commit(label, folder, components, chosen, served)
            if section.key == "save" and line.startswith("git status "):
                shown = [name for name in run(line, folder)[1].splitlines() if Path(name[3:]).name in SECRETS + KEYS]
                note(f"{label}: Git shows no .env and no key before the commit", not shown, str(shown))
            if not follow(label, item, folder, chosen, line, printed if line.startswith(f"{build.PART} add ") else None):
                return None
            if item.starts:
                served.add(line)
            if line.startswith("mkdir "):
                note(f"{label}: stops if the folder exists", run(line, folder)[0] != 0)
            if line.startswith("cd "):
                folder = (folder / line[3:]).resolve()
            if "FILL_ME_IN" in line:
                fill_blanks(folder)
                note(f"{label}: no blank is left", run(line, folder) == (1, ""))
        if section.key == "create" and programs:
            ignore_locks(label, folder)
        if section.key == "create":
            for line in other.get("also", []):
                works(f"{label}: {line}", line, folder)
            if "uv add alembic" in other.get("also", []):
                alembic(label, folder, other["say"])
            if "first_line" in other:
                path = folder / other["first_line"][0]
                path.write_text(other["first_line"][1] + "\n" + path.read_text(encoding="utf-8"), encoding="utf-8")
        if section.key == "blanks" and "write" in other:  # the tests of the parts begin with the line of the code beside them
            for path in [folder / file for take in chosen for file in build.own_files(PATCHES[take.key])]:
                first, *rest = path.read_text(encoding="utf-8").splitlines(keepends=True)
                if first.strip() == written.add.splitlines()[0]:
                    path.write_text(other["write"][1] + "\n" + "".join(rest), encoding="utf-8")
        if section.key == "check":
            words = " ".join(item for item in section.items if isinstance(item, str))
            builds = re.findall(r"`(go build -o bin/ [^`]*)` puts", said_of(sections))
            if any(part.eco == "go" for part in programs):
                note(f"{label}: the page says once how to build the program", len(builds) == 1, str(builds))
            for build_line in builds:
                if build_line.endswith(" .") and not (folder / "main.go").exists():  # a library builds no program
                    continue
                rule = re.findall(r"The line `([^`]+)` leaves it out: is it in neither `([^`]+)` nor `([^`]+)`\?", words)
                if note(f"{label}: the page names the line that leaves the program out", len(rule) == 1, str(rule)):
                    line, ignore, private = rule[0]
                    if any(take.part == "gitignore" for take in chosen):
                        note(f"{label}: our {ignore} has the line {line}", line in (folder / ignore).read_text(encoding="utf-8").splitlines())
                    else:  # the reader has no such line yet, and adds it as the page says
                        with (folder / private).open("a", encoding="utf-8") as file:
                            file.write(f"\n{line}\n")
                code, out = run(build_line, folder)
                built = names(folder / "bin") if (folder / "bin").exists() else set()
                seen = status(folder, EACH)
                note(f"{label}: Git does not see the program that {build_line} writes", code == 0 and any(one.startswith("my-project") for one in built) and not [one for one in seen if " bin/" in one], f"{out} {built} {seen}")
            says = " ".join(item for part in sections for item in part.items if isinstance(item, str))  # the notes too
            if any(part.eco == "python-app" for part in components):
                env_file(label, folder, says)
            if any(isinstance(item, build.Do) and item.stops for item in section.items) and (folder / "cmd/my-project/main.go").exists():
                named = re.findall(r"such as the message `([^`]+)`", says)
                code = (folder / "cmd/my-project/main.go").read_text(encoding="utf-8")
                note(f"{label}: the program writes the message that the page names", len(named) == 1 and f'log.Println("{named[0]}")' in code, str(named))
                if os.name != "nt":  # Windows has no SIGTERM
                    ends_on_sigterm(label, folder, next(item for item in section.items if isinstance(item, build.Do) and item.stops))
            for line in other.get("try", []):
                works(f"{label}: {line}", line, folder)
    if not chosen and not programs:
        note(f"{label}: an empty Git repository, as the page says", not names(folder) and may_start(folder) and (folder / ".git").is_dir())
        return None
    if (folder / ".parts").is_dir() and any(take.part == "agents-file" for take in chosen):  # without it, a reader skips `part check`
        code, out = run(f"{build.PART} check", folder)
        note(f"{label}: `part check` reminds of no row", code == 0 and "does not contain" not in out, out)
    below = () if any(take.part == "gitignore" for take in chosen) else KEPT_BELOW.get(name, ())
    no_secrets(label, folder, places, name in KEEP_KEYS and copy_keeps_keys(components, chosen), below)
    if "uv add alembic" in other.get("also", []):
        note(f"{label}: the password of the database is not in the commit", run("git grep -n dummy%40secret HEAD", folder, "") == (1, ""))
    if "later" in other:
        (second_member if name == "monorepo" else third_part)(label, folder, other["later"])
    for take in other.get("after", []):
        from_its_page(label, folder, take)
    more = [take for take in other.get("more", []) if not has_take(folder, take)]
    if "more" in other:  # the check of links, and the frame for documentation
        from_its_page(label, folder, build.Take("text-check", None))
        from_its_page(label, folder, *build.set_pages("docs")["docs"])
        before_commit(f"{label}, and more", folder, components, chosen, served)
        line = build.say(build.Take("text-check", None), "check")
        note(f"{label}: AGENTS.md names the check of links", line in [found for _, _, found in table_of(folder / "AGENTS.md")])
        still_works(f"{label}, and more", folder)
        for take in more:
            take_out(label, folder, take, real=True)
            works(f"{label}: {take} removed again", 'git commit -m "Remove a part"', folder)
    if "after" in other:
        chosen = chosen | set(other["after"])
        before_commit(f"{label}, and more", folder, components, chosen, served)
    if (folder / "Cargo.toml").exists():
        rust_only(label, folder)
        if way == "as printed" and (folder / "engine").is_dir():
            finds_assets(label, folder)
    locks_kept(label, folder)
    if way in ("as printed", "all but .gitignore"):
        still_works(f"{label}, saved", folder)
    out = git("ls-files", folder)
    if inside == "" and (way == "code-folders alone" or not way.endswith(" alone")):  # of the ways to arrange the code, the tree shows this one
        like_the_tree(label, components, chosen, [file for file in out.splitlines() if not ("later" in other and file.startswith(("worker/", "apps/my-app/")))], other, way.startswith("way "))  # the tree is of the day before
    for take in [*build.offered(components), *build.added_after(components)]:
        there = {file for file in files_of(take) if (folder / file).exists() or file in out.splitlines()} - ({"AGENTS.md"} if take not in chosen and not is_ours(folder / "AGENTS.md") else set()) - (by_hand(components, chosen) if take not in chosen else set())
        note(f"{label}: {take} {'is there' if take in chosen else 'was not taken, and none of its files is there'}", there == (files_of(take) if take in chosen else set()), str(there))
    note(f"{label}: only a few files in the commit, and none forgotten", len(out.splitlines()) < 120 and git("status --short", folder) == "", out)
    note(f"{label}: no installed package and no build result in the commit", not re.search(r"(?m)^(.*/)?(node_modules|dist|\.venv|\.next)/", out), out)
    note(f"{label}: no email address and no blank in the commit", run("git grep -n -e example.invalid -e FILL_ME_IN HEAD", folder, "") == (1, ""))
    if way == "all parts":  # the reader has used the project, and now removes a part, or one after the other
        takes = [take for take in reversed([*build.offered(components), *build.added_after(components)]) if take in chosen]
        finished = copy_of(folder, f"finished {label}")
        # The browser of the tests is not in the project, so a fresh copy on another computer lacks it too.
        begin(still_works, f"{label}, on another computer", finished, PLAYWRIGHT_BROWSERS_PATH=str(new_folder(f"browsers {label}")))
        for take in [take for take in takes if build.asked(*take.key, "checks")]:
            begin(once_more, label, finished, take)
        for some in (takes, *[[take] for take in takes]):
            begin(without, label, finished, *some)
        for take in [take for take in takes if take.part == "e2e" or take.part in ("first-test", "example") and build.has(take, "tests")]:
            for reader in ("our test", "our test after an edit", "a test of their own"):
                begin(keeps_a_test, label, finished, take, reader)

        def late(take: build.Take) -> int:  # the page with the commands and the checks last: they have to fit what is left
            return 1 if any(build.PARTS[take.part].get(key) for key in ("commands", "test_tool")) and not build.has(take, "tests") else 0

        for number, take in enumerate(takes := sorted(takes, key=late)):
            if late(take) and not late(takes[number - 1]):
                still_works(f"{label}, all other parts removed", folder)
            take_out(label, folder, take, real=True)
            works(f"{label}: without {take}", 'git commit -m "Remove a part"', folder)
            no_traces(label, folder, take)
    if inside:
        note(f"{label}: the project above is as it was", (home / inside).read_text() == kept and {p.name for p in home.iterdir() if not p.name.startswith("repo-parts-")} <= {inside, "my-project", "repo-parts"})
    return folder


def from_its_page(label: str, folder: Path, *takes: build.Take) -> None:
    """Add a part to the finished project, as the page of the part says. The page of the kind says that this works.

    With several parts, follow the page of their set, and leave out those that the project has already.
    """
    chosen = {take for take in takes if not has_take(folder, take)} if len(takes) > 1 else {*takes}
    label = f"{label}, then {' and '.join(str(take) for take in takes if take in chosen)}"
    note(f"{label}: starts from saved work", may_start(folder))
    place, near, loose = folder, build.NEAR, status(folder, EACH)
    for section in build.part_sections([*takes], PATCHES):
        if not section.step:
            continue
        if section.key == "clone":  # the clones for earlier parts are still there, so take another name, as the page says
            [clone] = [item for item in section.items if isinstance(item, build.Do)]
            taken = [name for name in (near, *re.findall(r"such as `([^`]+)`", clone.after)) if (folder / name).exists()]
            if taken:
                code, out = run(clone.run, folder)
                note(f"{label}: {clone.run} fails with words that the page explains", code != 0 and "already exists" in out and "`already exists`" in clone.after, out)
                if "any name that is not taken yet" in clone.after and "in all later commands" in clone.after:
                    near = next(name for number in range(2, 99) if not (folder / (name := f"{build.NEAR}-{number}")).exists())
                else:
                    near = re.findall(r"`(\.\./[^`]+)`", clone.after)[0]
            follow(label, clone, folder, chosen, clone.run.replace(build.NEAR, near))
            continue
        skipped = False
        for item in section.items:
            if isinstance(item, build.Edit) and (item.add or item.drop):
                skipped = bool(item.under) and not (folder / item.file).exists()  # as the page says
                if not skipped and item.under and len(takes) > 1:
                    item = rows_for(item, chosen)
                    skipped = not item.add
                if not skipped:
                    note(f"{label}: {item.file} can be changed as the page says", edit(item, folder))
            if not isinstance(item, build.Do) or skipped or item.run.startswith("git commit "):  # one commit for all of them, below
                continue
            line = with_parts(item, chosen).replace(build.NEAR, near)
            if line.startswith("git add ") and len(takes) > 1:  # without a file that was left out
                gone = {name for take in takes if take not in chosen for name in files_of(take)}
                line = " ".join(word for word in line.split(" ") if word not in gone)
            follow(label, item, place, chosen, line)
            place = (place / item.run[3:]).resolve() if item.run.startswith("cd ") else place
            if "FILL_ME_IN" in item.run:
                fill_blanks(folder)
    note(f"{label}: all is chosen for the commit", run("git diff --exit-code", folder, "") == (0, "") and not [line for line in status(folder, EACH) if line.startswith("??") and line not in loose], git("status --short", folder))
    works(f"{label}: git commit", 'git commit -m "Add a part"', folder)


def add_tool(label: str, take: build.Take, eco: str, place: Path, top: Path) -> None:
    """Install a missing test tool as the page says: Git shows what changed, and the reader chooses that."""
    line = build.ECOSYSTEMS[eco]["test_tool"]["add"]
    note(f"{label}: the page says what to do about a missing tool", f"`{line}`, {build.CHANGED}" in build.say(take, "needs"))
    (top / LOOSE).write_text("mine\n")
    works(f"{label}: {line}", line, place)
    changed = [line[3:] for line in status(top) if not line.endswith("/")]
    note(f"{label}: Git shows what the installation changed", bool(changed))
    for name in changed:
        works(f"{label}: git add {name}", f"git add {name}", top)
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
            write(top / name, content)
        for line in start:
            works(f"{label}: {line}", line, top)
        commit(top)
        git(f"clone -q {build.SOURCE} {build.NEAR}", top)
        add_tool(label, take, eco, top / take.folder, top)
        for line in (adds(take), 'git commit -q -m "Add a part"'):
            works(f"{label}: {line}", line, top)
        out = git("show --name-only --format= HEAD", top)
        note(f"{label}: the lock file in the top folder is in the commit, and nothing is left out", lock in out.splitlines() and status(top) in ([], ["?? node_modules/"]), out)
        copy = copy_of(top, f"copy {label}")
        for line, place in ((install, copy), (build.ECOSYSTEMS[eco]["commands"]["test"], copy / take.folder)):
            works(f"{label}, in a fresh copy: {line}", line, place)


def try_later(name: str, components: list[build.Component]) -> None:
    """Add each part with a test tool to a project that lacks the tool. A fresh copy of the commit has to pass the checks."""
    project = walk(name, "parts that come later", set())
    if not project:
        return
    git(f"clone -q {build.SOURCE} {build.NEAR}", project)
    start = git("rev-parse HEAD", project).strip()
    for take in [*build.offered(components), *build.added_after(components)]:
        if not take.eco or not (build.has(take, "tests") or build.has(take, "test_tool")):
            continue
        programs = build.ECOSYSTEMS[take.eco].get("together", {take.folder: take.eco})
        label = f"{name}, {take} later"
        for place, eco in programs.items():
            if "add" in build.ECOSYSTEMS[eco]["test_tool"]:
                add_tool(label, take, eco, project / place, project)
        for line in (adds(take), 'git commit -q -m "Add a part"'):
            works(f"{label}: {line}", line, project)
        note(f"{label}: nothing is left out of the commit", not status(project), str(status(project)))
        copy = copy_of(project, f"copy {label}")
        for line, place in [(line, copy / place) for place, eco in programs.items() for line in build.ECOSYSTEMS[eco]["ci"]["run"]]:
            code, out = run(line, place, "bash")  # as on GitHub
            note(f"{label}, in a fresh copy: {line}", code == 0, out)
        git(f"reset -q --hard {start}", project)


def third_part(label: str, folder: Path, lines: list[str]) -> None:
    """The page says that a third part goes beside the others, and that nothing moves."""
    before, new = git("ls-files", folder).splitlines(), lines[0].split(" ")[-1]
    note(f"{label}: the page says how to add a third part", all(f"`{line}`" in build.KINDS["app-web-api"]["later"] for line in lines))
    for line in lines:
        works(f"{label}: a third part: {line}", line, folder)
    code, out = run("uv sync --locked", folder / new)  # as in the workflow
    note(f"{label}: a third part: uv sync --locked", code == 0, out)
    write_secrets(folder, [new])
    changes = git("status --short --untracked-files=all", folder).splitlines()
    note(f"{label}: a third part changes nothing in the others", bool(changes) and all(line.startswith(f"?? {new}/") for line in changes) and not (folder / new / ".git").exists(), str(changes))
    for part, line in (("web", "npx vitest run"), ("api", "uv run python -m pytest")):
        code, out = run(line, folder / part)
        note(f"{label}: beside a third part, in {part}: {line}", code == 0 and "passed" in out, out)
    commit(folder)
    no_secrets(f"{label}, a third part", folder, [new])
    note(f"{label}: all files are where they were", set(before) <= set(git("ls-files", folder).splitlines()))


def second_member(label: str, folder: Path, lines: list[str]) -> None:
    """Do what the page says for a new member, and nothing else. Then a fresh copy has to pass, and each member in a copy of its own."""
    label, take = f"{label}, a second member", build.Take("first-test", "python", "apps/my-app")
    note(f"{label}: starts from saved work", may_start(folder))
    save = [item.run for item in by_key(build.kind_sections(build.pages_of_all()["monorepo"], PATCHES))["save"] if isinstance(item, build.Do)]
    write_secrets(folder, ["packages/my-lib"])
    for line in [*lines, *save, adds(take), 'git commit -q -m "Add a part"']:
        works(f"{label}: {line}", line, folder)
    no_secrets(label, folder, [take.folder])
    copies = [copy_of(folder, f"copy {number} {label}") for number in range(3)]
    members, commands = ("packages/my-lib", take.folder), build.ECOSYSTEMS["uv-workspace"]["commands"]
    for member, copy in zip(members, copies):  # in one copy, the tool of the first would hide that the second has none
        line = commands["test_one"].replace("MEMBER_FOLDER", member)
        works(f"{label}, alone in a fresh copy: {line}", line, copy)
    line = commands["run_one"].replace("MEMBER_FOLDER", take.folder).replace("COMMAND_NAME", "my-app")
    works(f"{label}: AGENTS.md, for one member: {line}", line, copies[1])
    for own_tests in (False, True):
        if own_tests:  # a project that was there before the workspace names the folder of its tests
            (copies[2] / "tests").mkdir()
            (copies[2] / "tests" / "test_top.py").write_text("def test_top():\n    assert True\n", encoding="utf-8")
            with (copies[2] / "pyproject.toml").open("a", encoding="utf-8") as file:
                file.write('\n[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
        for line in build.ECOSYSTEMS["uv-workspace"]["ci"]["run"]:
            code, out = run(line, copies[2], BASH)  # as on GitHub
            all_run = "pytest" not in line or all(f"{member}/tests/test_package.py" in out.replace("\\", "/") for member in members)
            note(f"{label}, in a fresh copy{', with testpaths at the top' if own_tests else ''}: {line}", code == 0 and all_run, out)


def before_commit(label: str, folder: Path, components: list[build.Component], chosen: set[build.Take], served: set[str]) -> None:
    """Every command that AGENTS.md names has to work with the parts that were taken."""
    for take in [take for take in build.offered(components) if build.PARTS[take.part].get("commands")]:
        page = folder / take.folder / "AGENTS.md"
        ours = is_ours(page)
        note(f"{label}: our AGENTS.md only if it was chosen", ours == (take in chosen))
        for name, place, line in table_of(page):
            where = (Path(take.folder) / place).as_posix()
            if name == "Start":
                note(f"{label}: AGENTS.md names the command that was started, in {where}: {line}", build.within("" if where == "." else where, line) in served, str(served))
            elif name.startswith("Start,"):  # it serves until it is stopped: try_own_test runs it, with a .env
                note(f"{label}: AGENTS.md starts with .env what was started, in {where}: {line}", build.within("" if where == "." else where, line.replace("--env-file .env ", "")) in served, str(served))
            elif "_NAME" not in line:
                works(f"{label}: AGENTS.md, in {where}: {line}", line, folder / where)


JOINS = {  # what a page says about a program that joins later
    "app-web-api": ["uv init --no-workspace --author-from none worker", "uv --directory worker sync"],
    "monorepo": re.findall(r"`(uv [^`]+)`", build.KINDS["monorepo"]["later"]),
}


def walks(name: str, components: list[build.Component]) -> list[tuple]:
    """The ways through a page: as printed, some choices that have steps of their own, and each other way that it offers."""
    ticked, every = {take for part in components for take in part.ticked}, set(build.in_place_of(build.offered(components)))
    after = build.added_after(components)

    def having(*keys: str) -> set[build.Take]:
        return {take for take in every if any(build.has(take, key) for key in keys)}

    found = {
        "as printed": (ticked, {"later": JOINS[name]} if name in JOINS else {}),
        "all parts": (every, {"after": after} if after else {}),
        "no part at all": (set(), {}),
        "no tests": (ticked - having("tests", "test_tool"), {}),
        "checks and AGENTS.md without tests": (having("test_tool", "commands"), {}),
        "all but AGENTS.md": (every - having("commands"), {}),
    }
    if having("ignores"):
        found["all but .gitignore"] = (every - having("ignores"), {})
    if name.startswith("package-") or name in JOINS:
        found["with documentation"] = (ticked, {"more": [*build.set_pages("docs")["docs"], build.Take("text-check", None)]})
    programs = [part for part in components if part.start]
    if not programs:  # no part of it has tests, so these would be the same ways again
        found = {way: found[way] for way in ("as printed", "all parts", "no part at all", "all but AGENTS.md")}
    tasks = [(name, way, chosen, other) for way, (chosen, other) in found.items()]
    for part in programs if len(programs) == 1 else []:
        ways = list(enumerate(build.ECOSYSTEMS[part.eco][part.start].get("ways", []), 1))
        tasks += [(name, f"way {number}", ticked, way) for number, way in ways]
        tasks += [(name, f"way {number} without tests", ticked - having("tests", "test_tool"), way) for number, way in ways if "makes" in way]
    above = build.ECOSYSTEMS[programs[0].eco]["test_tool"]["manifest"] if len(programs) == 1 else "pyproject.toml"
    return [*tasks, (name, "below another project", ticked, {}, above)]


def try_inside(name: str, components: list[build.Component]) -> None:
    """In a folder of a Git repository, the page shows the reader a folder and says stop."""
    sections = build.kind_sections(components, PATCHES)
    same_commands(name, f"kinds/{name}.md", sections)
    folder = repository(new_folder(f"inside {name}") / "outer") / "projects"
    folder.mkdir()
    code, out = run(sections[0].items[0].run, folder)
    note(f"{name}: inside a repository the check shows its folder", code == 0 and "outer" in out, out)


def choices(components: list[build.Component]) -> list[tuple[set[build.Take], dict[str, set[build.Take]]]]:
    """Every choice, in groups that can be tried side by side: each needs a project of its own.

    The parts that change what the page installs come in every combination. A group has a project that was
    started as the page says for one of its choices, so nothing is there that only another choice installs.
    """
    takes = [*build.offered(components), *build.added_after(components)]
    need = [take for take in build.offered(components) if (build.has(take, "tests") or build.has(take, "test_tool"))]
    every = set(build.in_place_of(takes))
    sets = {"none": set(), "all": every, **{f"only {take}": {take} for take in takes}, **{f"all but {take}": every - {take} for take in takes if take in every}}
    others = [take for take in takes if take not in every]
    sets |= {f"all with {part}": set(build.in_place_of(takes, *[take for take in others if take.part == part])) for part in dict.fromkeys(take.part for take in others)}
    sets |= {"only " + " and ".join(map(str, some)): set(some) for count in range(2, len(need) + 1) for some in combinations(need, count)}
    create = [item.when for item in build.kind_sections(components, PATCHES)[0].items if isinstance(item, build.Do)]
    groups: dict[tuple[bool, ...], list[tuple[str, set[build.Take]]]] = {}
    for key, chosen in sets.items():
        groups.setdefault(tuple(when.fits(chosen) for when in create), []).append((key, chosen))
    found = []
    for some in groups.values():
        count = -(-len(some) // 8)
        found += [(some[0][1], dict(some[number::count])) for number in range(count)]
    return found


def try_choices(name: str, components: list[build.Component], reader: set[build.Take], sets: dict[str, set[build.Take]]) -> None:
    """Each part alone and each part missing, in a project that was started for a reader who takes these parts.

    Then what the part itself says to run, and what the part "ci" would run on GitHub.
    """
    takes = [*build.offered(components), *build.added_after(components)]
    need = [str(take) for take in takes if take in reader and (build.has(take, "tests") or build.has(take, "test_tool"))]
    label = f"{name}, started for {' and '.join(need) or 'no tests'}"
    folder = new_folder(f"choices {label} {next(iter(sets))}")
    for item in build.kind_sections(components, PATCHES)[0].items:
        if isinstance(item, build.Edit) and item.when.fits(reader):
            edit(item, folder)
        if isinstance(item, build.Do) and item.when.fits(reader):
            if not follow(label, item, folder, set()):
                return
            folder = (folder / item.run[3:]).resolve() if item.run.startswith("cd ") else folder
    git(f"clone -q {build.SOURCE} {build.NEAR}", folder)
    exclude = folder / ".git" / "info" / "exclude"
    always = exclude.read_text() + "node_modules/\n.venv/\n__pycache__/\n"
    exclude.write_text(always)
    ignored = {take: "\n".join(path.read_text(encoding="utf-8") for path, _ in build.sources(*take.key).values()) for take in takes if build.PARTS[take.part].get("ignores")}
    commit(folder)
    base = set(git("ls-files", folder).splitlines())
    for key, chosen in sets.items():
        installed: set[Path] = set()
        exclude.write_text(always + "\n".join(lines for take, lines in ignored.items() if take not in chosen))  # as the page says
        with_patch = [take for take in takes if take in chosen and PATCHES[take.key]]
        trouble = []
        own = {file for take in with_patch for file in files_of(take) - stay_names(take)}
        applies = [adds(*with_patch)] if with_patch else []
        removes = [adds(*with_patch, action="remove")] if with_patch else []
        for line in applies:
            trouble += failed(line, folder)
        placed = git("write-tree", folder).strip()  # what Git holds now, before anything runs
        offered = {file for take in takes for file in files_of(take)}  # whoever declines a part does not write its files either
        for take, item in [(take, item) for take in chosen for item in build.shared(take) if not item["under"] and f"{take.folder}/{item['file']}".lstrip("/") not in offered]:
            if not edit(build.Edit(item["file"], "", item["add"], replace=item["replace"]), folder / take.folder):
                trouble.append(f"{item['file']} has no line {item['replace']}")
        for take in [take for take in takes if take in chosen]:  # what the page of the part installs
            place = folder / take.folder
            for item in build.steps_of(take, alone=True):
                if item.run.startswith("npm install "):
                    installed.add(place)
                code, out = run(item.run, place)
                trouble += [f"{item.run}: {out}"] if code or item.sees not in out or (item.silent and out) else []
                place = (place / item.run[3:]).resolve() if item.run.startswith("cd ") else place
            left = [line for line in status(folder) if line[1] != " "] if build.steps_of(take, alone=True) else []
            left = [line for line in left if line[3:] not in {f"{other.folder}/{item['file']}".lstrip("/") for other in chosen for item in build.shared(other)}]
            trouble += [f"the page names not every file that its steps write: {left}"] if left else []
        lines = {(build.say(take, "check"), take.folder) for take in chosen if build.say(take, "check")}
        for take in chosen:
            ecosystem = build.ECOSYSTEMS.get(take.eco, {})
            for file in [file for file in build.own_files(PATCHES[take.key]) if file.startswith("examples/")]:
                line = ecosystem["commands"].get("run") or re.search(r"Run it with `([^`]+)`", ecosystem["places"]["examples"])[1]
                lines.add((line.replace("FILE_NAME", file).replace("EXAMPLE_NAME", Path(file).stem), take.folder))
        for line, place in sorted(lines):
            trouble += failed(line, folder / place)
        steps = workflow_steps(folder)
        if any(build.PARTS[take.part].get("test_tool") for take in chosen) and len(steps) < 2:
            trouble.append("found no commands in the workflow")
        trouble += [": ".join(found) for found in [run_workflow(folder, steps)] if found]
        extra = {file for take in takes if take not in chosen for file in files_of(take) if (folder / file).exists()} - base - (set() if is_ours(folder / "AGENTS.md") else {"AGENTS.md"})
        trouble += [f"not taken, but there: {extra}"] if extra else []
        if key == "all" and any(take.part == "api-types" for take in chosen):
            contract(label, folder, steps)
        if key == "all" or key.startswith("all with "):
            use_folders(label, folder, steps)
        code, out = run(f"git read-tree --reset -u {placed}", folder, "")  # as it was when Git placed the files, so that Git can take them out again
        trouble += [out] if code else []
        for line in removes:
            trouble += failed(line, folder)
        left = own & set(git("ls-files", folder).splitlines())
        trouble += [f"left over: {left}"] if left else []
        git("reset -q --hard", folder)
        git("clean -fdq", folder)
        shutil.rmtree(folder / "web" / "api-types", ignore_errors=True)  # Git leaves the installed packages, which it ignores
        for place in installed:
            run("npm install", place)  # takes out the packages that are no longer in package.json
        trouble += [] if git("status --short", folder) == "" else ["the project is not as it was"]
        note(f"{label}, {key}: {len(lines) + len(steps)} commands", not trouble, "\n".join(trouble))


def workflow_steps(folder: Path) -> list[tuple[str, Path]]:
    """What GitHub would run, and where. A step with "if" counts only when its file is there."""
    found = []
    for path in sorted((folder / ".github" / "workflows").glob("*.yml")):
        usual = re.search(r"defaults: { run: { working-directory: (\S+) } }", path.read_text(encoding="utf-8"))
        for step in re.findall(r"^      - ((?:.*\n)(?:        .*\n)*)", path.read_text(encoding="utf-8"), re.M):
            keys = dict(re.findall(r"^ *(if|run|working-directory): (.+)$", step, re.M))
            needs = re.fullmatch(r"hashFiles\('([^']+)'\) != ''", keys.get("if", ""))
            if "if" in keys and not needs:
                raise RuntimeError(str(keys))
            if "run" in keys and (not needs or (folder / needs[1]).exists()):
                found.append((keys["run"], folder / keys.get("working-directory", usual[1] if usual else "")))
    return found


def run_workflow(folder: Path, steps: list[tuple[str, Path]]) -> tuple[str, str] | None:
    """The first step that fails, and what it printed."""
    for line, place in steps:
        if (line.startswith("pipx ") or "--with-deps" in line) and (os.name == "nt" or not os.environ.get("CI")):
            continue  # installs a tool for the whole computer
        code, out = run(line, place, BASH)  # GitHub runs the lines of a workflow in bash
        if code:
            return line, out
    return None


def contract(label: str, folder: Path, steps: list[tuple[str, Path]]) -> None:
    """Change a field of the API: the check has to fail until the types are written again."""
    path = folder / "api" / "routers" / "health.py"
    before = path.read_text(encoding="utf-8")
    path.write_text(before.replace("status", "state"), encoding="utf-8")
    failed = run_workflow(folder, steps)
    note(f"{label}: the check fails when a field of the API changes, and says which command helps", before != path.read_text(encoding="utf-8") and failed is not None and "npm run check" in failed[0] and "run write" in failed[1], str(failed))
    # The example in types.js, in the code of the web page, with the settings of the starter.
    example = "".join(line.removeprefix("//   ") for line in (folder / "web" / "api-types" / "types.js").read_text(encoding="utf-8").splitlines(keepends=True) if line.startswith("//   "))
    page = folder / "web" / "src" / "health.ts"
    for field, right in (("status", True), ("state", False)):
        page.write_text(f"{example}export const word: string = health.{field}\n", encoding="utf-8")
        for line in ("npm run build", "npm run lint") if right else ("npm run build",):
            code, out = run(line, folder / "web")
            note(f"{label}: web/src/ uses the types, field {field}, {line}", (code == 0) == right and (right or "'state' does not exist" in out), out)
    page.unlink()
    code, out = run("npm run write", folder / "web" / "api-types")
    failed = run_workflow(folder, steps)
    note(f"{label}: it passes when the types are written again", code == 0 and failed is None, f"{out} {failed}")


WORDS = "Written in the folder for other code"
# What a reader could write: files in the folders of each way to arrange the code, each used by the next.
IN_FOLDERS = {
    "code-folders": {
        "vite": {
            "src/lib/words.ts": f"export const words = '{WORDS}'\n",
            "src/components/WordCard.tsx": "import { words } from '../lib/words'\n\nexport default function WordCard() {\n  return <p>{words}</p>\n}\n",
            "src/pages/Words.tsx": "import WordCard from '../components/WordCard'\n\nexport default function Words() {\n  return <WordCard />\n}\n",
            "src/App.tsx": "import Words from './pages/Words'\n\nexport default function App() {\n  return <Words />\n}\n",
        },
        "go": {
            "internal/words/words.go": f'package words\n\nconst Words = "{WORDS}"\n',
            "cmd/my-project/words_test.go": 'package main\n\nimport (\n\t"testing"\n\n\t"example.com/my-project/internal/words"\n)\n\nfunc TestWords(t *testing.T) {\n\tif words.Words == "" {\n\t\tt.Fatal("no words")\n\t}\n}\n',
        },
        "fastapi": {
            "models/words.py": "from pydantic import BaseModel\n\n\nclass Words(BaseModel):\n    words: str\n",
            "services/__init__.py": "from services.words import find\n",  # the reader changes a file of the part
            "services/words.py": f'from models.words import Words\n\n\ndef find() -> Words:\n    return Words(words="{WORDS}")\n',
            "routers/words.py": 'from fastapi import APIRouter\n\nfrom models.words import Words\nfrom services import find\n\nrouter = APIRouter()\n\n\n@router.get("/words")\ndef read() -> Words:\n    return find()\n',
        },
        "nextjs": {
            "lib/words.ts": f'export const words = "{WORDS}";\n',
            "components/word-card.tsx": 'import { words } from "../lib/words";\n\nexport function WordCard() {\n  return <p>{words}</p>;\n}\n',
            "app/words/page.tsx": 'import { WordCard } from "../../components/word-card";\n\nexport default function Page() {\n  return <WordCard />;\n}\n',
            "app/api/words/route.ts": 'import { words } from "../../../lib/words";\n\nexport function GET() {\n  return Response.json({ words });\n}\n',
        },
    },
    "code-by-feature": {
        "vite": {
            "src/shared/words.ts": f"export const words = '{WORDS}'\n",
            "src/features/reading/WordCard.tsx": "import { words } from '../../shared/words'\n\nexport default function WordCard() {\n  return <p>{words}</p>\n}\n",
            "src/features/reading/Page.tsx": "import WordCard from './WordCard'\n\nexport default function Page() {\n  return <WordCard />\n}\n",
            "src/App.tsx": "import Page from './features/reading/Page'\n\nexport default function App() {\n  return <Page />\n}\n",
        },
        "fastapi": {
            "shared/words.py": f'WORDS = "{WORDS}"\n',
            "features/reading/__init__.py": "",
            "features/reading/routes.py": 'from fastapi import APIRouter\n\nfrom shared.words import WORDS\n\nrouter = APIRouter()\n\n\n@router.get("/words")\ndef read() -> str:\n    return WORDS\n',
        },
        "nextjs": {
            "shared/words.ts": f'export const words = "{WORDS}";\n',
            "features/reading/word-card.tsx": 'import { words } from "../../shared/words";\n\nexport function WordCard() {\n  return <p>{words}</p>;\n}\n',
            "app/words/page.tsx": 'import { WordCard } from "../../features/reading/word-card";\n\nexport default function Page() {\n  return <WordCard />;\n}\n',
            "app/api/words/route.ts": 'import { words } from "../../../shared/words";\n\nexport function GET() {\n  return Response.json({ words });\n}\n',
        },
    },
    "code-ports-adapters": {
        "fastapi": {
            "ports/words.py": "from typing import Protocol\n\n\nclass Words(Protocol):\n    def find(self) -> str: ...\n",
            "core/reading.py": "from ports.words import Words\n\n\ndef read(words: Words) -> str:\n    return words.find()\n",
            "adapters/fixed_words.py": f'class FixedWords:\n    def find(self) -> str:\n        return "{WORDS}"\n',
            "adapters/api.py": 'from fastapi import APIRouter\n\nfrom adapters.fixed_words import FixedWords\nfrom core import reading\n\nrouter = APIRouter()\n\n\n@router.get("/words")\ndef read() -> str:\n    return reading.read(FixedWords())\n',
        },
    },
}
# Tests that a reader could write there: two with the same name. They need the tool that the part "first-test" installs.
TESTS_IN_FOLDERS = {
    "code-by-feature": {
        "vite": {f"src/features/{name}/Page.test.tsx": "import { expect, test } from 'vitest'\n\ntest('a feature can be tested', () => {\n  expect(1).toBe(1)\n})\n" for name in ("reading", "writing")},
        "nextjs": {f"features/{name}/page.test.tsx": 'import { expect, test } from "vitest";\n\ntest("a feature can be tested", () => {\n  expect(1).toBe(1);\n});\n' for name in ("reading", "writing")},
        "fastapi": {
            "features/writing/__init__.py": "",
            **{f"features/{name}/test_main.py": "from main import app\n\n\ndef test_the_feature_is_there():\n    assert app\n" for name in ("reading", "writing")},  # tests/test_main.py has this name too
        },
    },
}
ROUTES = {"code-folders": ("from routers import words", "words.router"), "code-by-feature": ("from features.reading import routes", "routes.router"), "code-ports-adapters": ("from adapters import api", "api.router")}


def answer(url: str) -> tuple[int, str]:
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(url, timeout=60) as found:
            return found.status, found.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as error:
        return error.code, ""


def arranged(folder: Path) -> list[tuple[str, str, Path]]:
    """The ways to arrange the code that this project took: the part, the language and the folder of the program."""
    places = (("nextjs", ""), ("vite", "web"), ("fastapi", "api"), ("fastapi", ""), ("go", ""))  # "": a program alone, at the top
    found = [(part, eco, folder / place) for part in IN_FOLDERS for eco, place in places]
    # part.sh keeps each note at the top, and its name ends with the folder of the program.
    return [one for one in found if (folder / build.note_of(build.Take(one[0], one[1]).word, one[2].relative_to(folder).as_posix())).exists()]


def use_folders(label: str, folder: Path, steps: list[tuple[str, Path]] = ()) -> None:
    """Import one file from each folder of a way to arrange the code, with the settings of the starter. No README.md gets an address."""
    for part, eco, app in arranged(folder):
        name, held, files = f"{label}, {part}, {eco}", build.own_files(PATCHES[part, eco]), IN_FOLDERS[part][eco]
        for file, words in {**files, **(TESTS_IN_FOLDERS.get(part, {}).get(eco, {}) if steps else {})}.items():
            write(app / file, words)
        note(f"{name}: a file in each folder", {Path(file).parent for file in held} <= {parent for file in files for parent in Path(file).parents})
        shown = git("status --short --untracked-files=all --ignored", app)
        note(f"{name}: Git ignores none of these files", not [file for file in files if f"!! {file}" in shown], shown)
        if eco == "go":
            works(f"{name}: go test ./...", "go test ./...", app)
            continue
        if eco == "fastapi":
            main = app / "main.py"
            main.write_text(main.read_text(encoding="utf-8").replace("app = FastAPI()", "{}\n\napp = FastAPI()\napp.include_router({})".format(*ROUTES[part])), encoding="utf-8")
        else:
            for line in ("npm run lint", "npm run build"):
                works(f"{name}: {line}", line, app)
        if eco == "vite":
            built = "".join(path.read_text(encoding="utf-8", errors="replace") for path in (app / "dist").rglob("*") if path.suffix in (".js", ".css", ".html"))
            note(f"{name}: the finished page has the words, and no README.md", WORDS in built and "Not here:" not in built and not list((app / "dist").rglob("*.md")))
            continue
        start, base = ("npx next start", "http://localhost:3000") if eco == "nextjs" else ("uv run fastapi dev", "http://127.0.0.1:8000")
        running = Running()
        try:
            if not note(f"{name}: the address is free", wait_until_free(base)):
                continue
            running.start(start, app)
            for path in ("/words", "/api/words") if eco == "nextjs" else ("/words",):
                note(f"{name}: {path} answers", *ask(build.Ask(base + path, WORDS, ""), running))
            places = ["/" + path for file in held for path in (file, Path(file).parent.as_posix(), file.removeprefix("app/"), Path(file.removeprefix("app/")).parent.as_posix())]
            found = [path for path in dict.fromkeys(places) if answer(base + path)[0] != 404]
            note(f"{name}: no folder and no README.md has an address", not found, str(found))
        finally:
            running.stop()
            wait_until_free(base)
    if steps:
        failed = run_workflow(folder, [step for step in steps if "api-types" not in step[1].as_posix()])  # the API has a new address, so its types are old
        note(f"{label}: the checks pass with a file in each folder", failed is None, str(failed))


def try_folders(name: str, components: list[build.Component], part: str) -> None:
    """One way to arrange the code, alone: use its folders, then remove the part. The files of the reader stay and still work."""
    takes = [take for take in build.offered(components) if take.part == part]
    label = f"{name}, {part} alone"
    project = walk(name, f"{part} alone", set(takes)) if takes else None
    if not project:
        return
    use_folders(label, project)
    commit(project)
    for take in takes:
        app, eco = project / take.folder, take.eco
        take_out(f"{label}, {take} used", project, take, theirs=frozenset(app / file for file in IN_FOLDERS[part][eco]))
        commit(project)
        gone = [file for file in IN_FOLDERS[part][eco] if not (app / file).is_file()]
        note(f"{label}: the files of the reader stay", not gone, str(gone))
        works(f"{label}: the app works without the part, {eco}", {"fastapi": 'uv run python -c "import main"', "go": "go test ./..."}.get(eco, "npm run build"), app)


def try_tests_by_kind(name: str, components: list[build.Component]) -> None:
    """Tests in both folders, and beside them. One folder alone can run. Then remove the part: the tests stay."""
    for take in [take for take in build.added_after(components) if take.part == "tests-by-kind"]:
        label = f"{name}, {take} used"
        ticked = {other for part in components for other in part.ticked}
        project = walk(name, f"with {take.part}", ticked)
        if not project:
            continue
        from_its_page(label, project, take)
        app, python = project / take.folder, take.eco in ("python", "fastapi")
        words = "def test_one():\n    assert True\n" if python else 'import { expect, test } from "vitest";\n\ntest("one", () => {\n  expect(1).toBe(1);\n});\n'
        if take.eco == "fastapi":  # with a file that has the name of our folder
            (app / "unit.py").write_text("MINE = True\n", encoding="utf-8")
            words = "from main import app\nfrom unit import MINE\n\n\ndef test_one():\n    assert app and MINE\n"
        for place, file in {"tests": "price", "tests/unit": "price_rules", "tests/integration": "price_api"}.items():  # each has its own name, as our README.md says
            (app / place / (f"test_{file}.py" if python else f"{file}.test.ts")).write_text(words, encoding="utf-8")
        said = (app / "tests/unit/README.md").read_text(encoding="utf-8")
        [alone] = re.findall(r"Run only them with `([^`]+)`", said)
        passed = r"(?m)^\s*Tests\s+1 passed|\b1 passed in "
        code, out = run(alone, app)
        note(f"{label}: {alone} runs one test", code == 0 and re.search(passed, out) is not None, out)
        commit(project)
        still_works(label, project)
        take_out(label, project, take)
        test = build.ECOSYSTEMS[take.eco]["commands"]["test"]
        works(f"{label}, removed: {test}", test, app)


def try_first_tests() -> None:
    """The first test asks only for what its page asks for: no certain name, and no export."""
    other_name = '\n[tool.uv.build-backend]\nmodule-name = "import_name"\n'
    starts = {
        "python, --lib": ("python", ["uv init --lib --name Another-Name"], {}),
        "python, --package": ("python", ["uv init --package --name Another-Name"], {}),
        "python, another import name": ("python", ["uv init --lib --name Another-Name"], {"pyproject.toml": other_name}),
        "typescript, no exports": ("typescript", ["npm init --yes", "npm pkg set type=module"], {"src/index.ts": "export type Only = string;\n"}),
        "go, doc comment first": ("go", ["go mod init example.com/other"], {"main.go": "// Package main.\npackage main\n\nfunc main() {}\n"}),
        "rust, a program": ("rust", ["cargo init --bin --name another-name"], {}),
    }
    for label, (eco, start, more) in starts.items():
        data = build.ECOSYSTEMS[eco]
        folder = new_folder(f"first test {label}")
        for line in start:
            works(f"first-test {label}: {line}", line, folder)
        if "pyproject.toml" in more:
            (folder / "src/another_name").rename(folder / "src/import_name")
        for name, content in more.items():
            write(folder / name, ((folder / name).read_text(encoding="utf-8") if (folder / name).exists() else "") + content)
        for name, (path, _) in build.sources("first-test", eco).items():
            write(folder / name, path.read_bytes())
        for line in filter(None, (data["test_tool"].get("add"), data["commands"]["test"])):
            code, out = run(line, folder)
            note(f"first-test {label}: {line}", code == 0 and (line != data["commands"]["test"] or data["test_tool"]["passed"] in out), out)
        name, content = {
            "python": ("tests/test_fails.py", "def test_fails():\n    assert False\n"),
            "typescript": ("tests/fails.test.ts", 'import { expect, test } from "vitest";\n\ntest("fails", () => expect(1).toBe(2));\n'),
            "go": ("fails/fails_test.go", 'package fails\n\nimport "testing"\n\nfunc TestFails(t *testing.T) { t.Fail() }\n'),
            "rust": ("tests/a_fails.rs", "#[test]\nfn fails() {\n    panic!();\n}\n"),
        }[eco]
        write(folder / name, content)
        code, out = run(data["commands"]["test"], folder, in_order="yes")
        note(f"first-test {label}: beside a test that fails, the words of the page are not there", code != 0 and not says(out, data["test_tool"]["passed"], data["test_tool"].get("last", "")), out)


def try_own_test() -> None:
    """A backend of FastAPI whose reader writes the first test himself: the workflow passes without our conftest.py.

    And the command of AGENTS.md for a project with a .env file: the app gets a value from that file.
    """
    folder = new_folder("own test")
    git("init -q", folder)
    takes = [build.Take(part, "fastapi") for part in ("ci", "agents-file")]
    for line in ("uvx fastapi-new", "uv add --dev pytest", f"git clone -q {build.SOURCE} {build.NEAR}", adds(*takes)):
        works(f"own test: {line}", line, folder)
    write(folder / "tests" / "test_main.py", build.sources("first-test", "fastapi")["tests/test_main.py"][0].read_bytes())
    failed_step = run_workflow(folder, workflow_steps(folder))
    note("own test: the workflow runs it without a conftest.py", not failed_step, str(failed_step))
    write(folder / ".env", "TRIAL_VALUE=from-the-env-file\n")
    with (folder / "main.py").open("a", encoding="utf-8") as file:
        file.write('\n\nimport os\n\n\n@app.get("/trial-value")\ndef trial_value():\n    return os.environ.get("TRIAL_VALUE", "not set")\n')
    [row] = [line for name, _, line in table_of(folder / "AGENTS.md") if name.startswith("Start,")]
    page = (Path(__file__).resolve().parent.parent / "kinds" / "backend-fastapi.md").read_text(encoding="utf-8")
    said = re.findall(r"start the API with `([^`]+)` in place of the command below", page)
    note("own test: the page and AGENTS.md name the same command for a .env file", said == [row], f"{said} {row}")
    line = said[0] if said else row
    answer = build.ECOSYSTEMS["fastapi"]["answer"]
    running = Running()
    try:
        if note("own test: the address is free", wait_until_free(answer["url"])):
            running.start(line, folder)
            note(f"own test: {line}", *ask(build.Ask(f"{answer['url'].rstrip('/')}/trial-value", "from-the-env-file", ""), running))
    finally:
        running.stop()
        wait_until_free(answer["url"])


def timed(function: Callable, *rest: object, **env: str) -> None:
    start = time.monotonic()
    function(*rest, **env)
    SECONDS.append((time.monotonic() - start, " ".join([function.__name__, *[str(item) for item in rest if isinstance(item, (str, build.Take))]])))


def begin(*trial: object, **env: str) -> None:
    TRIALS.append(POOL.submit(timed, *trial, **env))


def said_output(page: str) -> dict[str, list[str]]:
    """What a page says that a command prints, under that command."""
    return {command: block.splitlines() for command, block in re.findall(r"^```shell\n([^\n]+)\n```\n\nYou see:\n\n```text\n(.*?)\n```$", page, re.M | re.S)}


def section_text(page: str, title: str) -> str:
    """One section of a page, also a numbered step."""
    found = re.search(rf"^## (?:\d+\. )?{re.escape(title)}\n(.*?)(?=^## |\Z)", page, re.M | re.S)
    return found[1] if found else ""


def section_commands(page: str, title: str) -> list[str]:
    """The commands of one section, as the page prints them."""
    return commands(section_text(page, title))


FREE_AGENTS = "# Mine\n\n## Where new things go\n\n| Thing | Place |\n|---|---|\n| Code | `src/` |\n\n## Other\n"


def try_free(part: str) -> None:
    """A page whose reader chooses the path: at the usual one, at another one, and twice in one project."""
    free, label = build.PARTS[part]["free"], f"free part {part}"
    same_commands(label, build.page_name(part, None), build.free_sections(part))
    page = (ROOT / build.page_name(part, None)).read_text(encoding="utf-8")
    own, other = list(build.sources(part)), free["others"][0][0]
    at, content = build.at, free.get("readme")
    table = build.free_rows(part)  # empty for a part without a row
    filled = [name for name, (file, _) in build.sources(part).items() if b"FILL_ME_IN" in file.read_bytes()]
    readmes_of = [] if content else [name for name in own if name.rpartition("/")[2] == "README.md"]

    taking_out = "Take the README files out again" if len(readmes_of) > 1 else "Take the README file out again"

    def note_of(path: str) -> str:
        return f".parts/{part}.{'top' if path == '.' else path.replace('/', '.')}.toml"

    def own_rows(path: str) -> str:
        """Rows of the reader's own, with each name of each row of the part, so that `add` prints none."""
        names = ([word.replace("{}", path).removeprefix("./") for word in re.findall(r"`([^`]*)`", raw) if "{}" in word] for raw in build.free_rows(part))
        return "".join(f"| Our own words | {' and '.join(f'`{word}`' for word in row)} |\n" for row in names)

    # The page prints what each command says at the usual path. For another path, only build.py can tell.
    shown, compared = said_output(page), set()
    printing = {item.run for section in build.free_sections(part) for item in section.items if isinstance(item, build.Do) and item.prints}
    note(f"{label}: the page shows what each of these commands prints", set(shown) == printing, str(set(shown) ^ printing))

    usual = {item.run: item for section in build.free_sections(part) for item in section.items if isinstance(item, build.Do)}

    def expected(item: build.Do, line: str) -> list[str]:
        if usual.get(line) != item or line not in shown:  # another path: `check` is the same command there
            return list(item.prints)
        compared.add(line)
        return shown[line]

    titles = {section.key: section.title for section in build.free_sections(part)}

    def says_it(key: str, words: str) -> bool:
        """A step that the trial takes only because this section of the page asks for it."""
        return note(f"{label}: the section \"{titles.get(key)}\" says: {words}", words in section_text(page, titles.get(key, "")))

    def reader(name: str, agents: bool = True) -> tuple[Path, Path]:
        home = new_folder(f"{label}, {name}")
        repo = own_project(home / "project")
        if agents:
            write(repo / "AGENTS.md", FREE_AGENTS)
        commit(repo)
        return home, repo

    def do(repo: Path, item: build.Do, line: str = "", without: tuple[str, ...] = ()) -> str:
        line = line or item.run
        code, out = run(line, repo, in_order=True)
        # `check` prints a line for each path that the reader has taken, and the page shows one.
        wanted = [words for words in expected(item, line) if words not in without]
        # A reader who takes a part a second time may also be reminded of the first folder.
        lines = [words for words in out.splitlines() if not words.startswith("You have `") or words in wanted]
        printed = set(wanted) <= set(lines) if item.run.endswith(" check") else lines == wanted
        good = code == 0 and not (item.silent and out) and (not wanted or printed)
        note(f"{label}: {line}", good, out)
        return out

    def steps(path: str) -> dict[str, list]:
        return by_key(build.free_sections(part, path))

    def one(path: str, key: str, start: str) -> build.Do:
        return next(item for item in steps(path)[key] if isinstance(item, build.Do) and start in item.run)

    def add(home: Path, repo: Path, path: str, rows: bool = True, without: tuple[str, ...] = ()) -> None:
        """Each step of the page, from the download to the commit."""
        found = steps(path)
        if not (home / "repo-parts").exists():
            [clone] = [item for item in found["clone"] if isinstance(item, build.Do)]
            do(repo, clone)
        before = names(repo)
        saved = status(repo)
        do(repo, found["look"][0], without=without)
        note(f"{label}: look at {path} changes nothing", names(repo) == before and status(repo) == saved, str(status(repo)))
        if table:
            says_it("add", f"Do not commit yet: the {'rows' if len(table) > 1 else 'row'} for `AGENTS.md` {'come' if len(table) > 1 else 'comes'} first.")
        do(repo, one(path, "add", " add "), without=without)
        for key in ("row", "godot"):
            for item in found.get(key, []):
                if isinstance(item, build.Edit) and rows:
                    note(f"{label}: AGENTS.md gets the row for {path}", edit(item, repo))
                elif isinstance(item, build.Do) and (rows or key != "row"):
                    if ".gdignore" in item.run and says_it("godot", f"Make an empty file named `.gdignore` in `{free['path']}/`"):
                        write(repo / path / ".gdignore", "")
                    do(repo, item)
        for item in found.get("blanks", []):
            if isinstance(item, build.Do):
                do(repo, item)
                if " grep " in item.run:
                    fill_blanks(repo)
        if rows and table:
            do(repo, one(path, "check", " check"))
        chosen = status(repo, " --untracked-files=no")
        do(repo, one(path, "check", "git status"))
        note(f"{label}: all of {path} is chosen for the commit", all(line[:2] in ("A ", "M ") for line in chosen) and {at(path, name) for name in own} <= {line[3:] for line in chosen}, str(chosen))
        do(repo, one(path, "check", "git commit"))

    def remove(repo: Path, path: str, kept: tuple[str, ...] = (), never: tuple[str, ...] = (), rows: bool = True) -> None:
        item = one(path, "remove", " remove ")
        code, out = run(item.run, repo, in_order=True)
        wanted = expected(item, item.run)
        kept = (*kept, *[line.rpartition(": ")[2] for line in wanted if line.startswith("kept")])
        said = [line for line in wanted if not line.startswith("kept") and (not line.startswith("removed: ") or line[9:] not in (*kept, *never))]
        note(f"{label}: {item.run}", code == 0 and sorted(line for line in out.splitlines() if not line.startswith("kept")) == sorted(said), out)
        note(f"{label}: names each file that it keeps at {path}", all(f"kept, because you changed it or took it out of Git: {name}" in out.splitlines() for name in kept), out)
        for item in steps(path)["remove"]:
            if isinstance(item, build.Edit) and rows:
                note(f"{label}: the row of {path} can be taken out", edit(item, repo))
            elif isinstance(item, build.Do) and " remove " not in item.run and (rows or "AGENTS.md" not in item.run):
                if ".gdignore" not in item.run or (repo / path / ".gdignore").exists():
                    do(repo, item)
            elif item == build.DEAD and says_it("remove", build.DEAD):
                unlink(f"{label} at {path}", repo, set(git("ls-files", repo).splitlines()) - {"AGENTS.md"})
        note(f"{label}: no saved page has a dead link after {path} is removed", not dead_links(repo), str(dead_links(repo)))

    for path in (free["path"], other):
        home, repo = reader(path.replace("/", " "))
        add(home, repo, path)
        loose_kept(f"{label} at {path}", repo)
        remove(repo, path)
        left = [at(path, name) for name in own if name not in filled and (repo / at(path, name)).exists()]
        note(f"{label}: nothing of {path} is left, and the row is gone", not left and (path == "." or bool(filled) or not (repo / path).exists()) and (repo / "AGENTS.md").read_text(encoding="utf-8") == FREE_AGENTS and not status(repo), str([left, status(repo)]))

    home, repo = reader("two paths")
    second = free["others"][-1][0]  # not one that differs from the usual path only by capitals
    add(home, repo, free["path"])
    add(home, repo, second)
    if table:
        code, out = run(one(free["path"], "check", " check").run, repo)
        says_it("check", "Then you see a line for each that has a row for `AGENTS.md`.")
        note(f"{label}: check names both paths", code == 0 and len(out.splitlines()) == 2 and "does not contain" not in out, out)
    remove(repo, second)
    note(f"{label}: the first path stays when the second goes", all((repo / at(free["path"], name)).exists() for name in own) and not any((repo / at(second, name)).exists() for name in own if name not in filled))

    if table:
        for path in (free["path"], other):
            home, repo = reader(f"without the row {path.replace('/', ' ')}")
            add(home, repo, path, rows=False)
            command = one(path, "check", " check").run
            code, out = run(command, repo)
            note(f"{label}: without the row, check of {path} prints it and ends with an error", code == 1 and set(build.free_rows(part, path)) <= set(out.splitlines()) and "does not contain" in out, out)
            # Rows that only look like it: other names, and the same names below another folder.
            names_there = [at(path, name) for name in own if at(path, name) != "README.md"]
            wrong = [words for name in names_there for words in (f"{name}.bak", f"{name}5", f"old-{name}", at(at(path, "sub"), name.removeprefix(f"{path}/")))]
            write(repo / "AGENTS.md", FREE_AGENTS + "".join(f"| Ours | `{words}` |\n" for words in wrong))
            code, out = run(command, repo)
            note(f"{label}: wrong rows do not count for check of {path}", code == 1 and "does not contain" in out, out)

        home, repo = reader("no AGENTS.md", agents=False)
        if says_it("row", "No `AGENTS.md`? Skip this step and the command `part check`."):
            add(home, repo, free["path"], rows=False)

        # The reader's own row names the folder already: `add` prints no row, and no row is taken out at the end.
        home, repo = reader("own row")
        agents = FREE_AGENTS.replace("| Code | `src/` |\n", f"| Code | `src/` |\n{own_rows(free['path'])}")
        write(repo / "AGENTS.md", agents)
        commit(repo)
        if says_it("row", "Did `add` print no row? Then `AGENTS.md` holds its paths already: go on to the next step."):
            add(home, repo, free["path"], rows=False, without=(build.ADD_ROW, build.ADD_ROW.replace("this row", "these rows"), *build.free_rows(part, free["path"])))
            do(repo, one(free["path"], "check", " check"))
        if says_it("remove", f"only the {'rows' if len(table) > 1 else 'row'} that you added in step") and says_it("remove", "Did you add none? Then change nothing."):
            remove(repo, free["path"], rows=False)
        note(f"{label}: the reader's own row stays", (repo / "AGENTS.md").read_text(encoding="utf-8") == agents and not status(repo), str(status(repo)))

        # AGENTS.md is a link to a shared file: the reader sees it, and leaves it alone. Git's own record of a link, so that this needs no link on disk.
        home, repo = reader("linked AGENTS.md", agents=False)
        write(repo / "AGENTS.md", "../shared.md")
        git("config core.symlinks false", repo)
        blob = git("hash-object -w AGENTS.md", repo).strip()
        git(f"update-index --add --cacheinfo 120000,{blob},AGENTS.md", repo)
        works(f"{label}: commit the link", "git commit -qm link", repo)
        if says_it("row", "Must you leave `AGENTS.md` as it is") and says_it("before", "Do not change such a file through this page."):
            before = section_text(page, titles["before"])
            looks = re.search(r"Look first with `(git ls-files -s NAME)`", before)
            link = re.search(r"a line that begins with `(\d+)` for a link", before)
            code, out = run(looks[1].replace("NAME", "AGENTS.md"), repo) if looks and link else (1, "the page gives no command")
            note(f"{label}: the page's command shows that AGENTS.md is a link", code == 0 and out.startswith(f"{link[1]} "), out)
            add(home, repo, free["path"], rows=False)

    if content:
        # The reader has a page of their own where ours would go, writes into it as the page says, and follows the blanks step.
        home, repo = reader("own content page")
        front = at(free["path"], next(name for name in own if (ROOT / "parts" / part / "files" / name).read_bytes().count(b"FILL_ME_IN")))
        write(repo / front, "# My question\n")
        commit(repo)
        [clone] = [item for item in steps(free["path"])["clone"] if isinstance(item, build.Do)]
        do(repo, clone)
        works(f"{label}, own page: add", one(free["path"], "add", " add ").run, repo)
        for row in [item for item in steps(free["path"])["row"] if isinstance(item, build.Edit)]:
            note(f"{label}, own page: AGENTS.md gets the row", edit(row, repo))
        git("add AGENTS.md", repo)
        write(repo / front, "# My question\n\nSee the findings.\n")
        if says_it("before", "unless it is saved in Git, is no link, and you want in it what a step says"):
            do(repo, one(free["path"], "blanks", "git add"))
        works(f"{label}, own page: commit", one(free["path"], "check", "git commit").run, repo)
        note(f"{label}: the commit holds the words that the reader wrote into their own page", not status(repo, " --untracked-files=no") and "See the findings." in git(f"show HEAD:{front}", repo), str(status(repo)))

    if content:
        # A file of the reader that Git does not hold stands where ours would go, and a page of ours links to it.
        loose = at(free["path"], next(name for name in own if not (ROOT / "parts" / part / "files" / name).read_bytes().count(b"FILL_ME_IN")))
        for way, words in (("others may see it", "If others may see that file, add it with `git add` and its name."), ("it stays private", "If it stays private, take each link to it out of the other pages, and run `git add` with the names of those pages.")):
            home, repo = reader(f"own loose file, {way}")
            write(repo / loose, "# Mine\n")
            [clone] = [item for item in steps(free["path"])["clone"] if isinstance(item, build.Do)]
            do(repo, clone)
            works(f"{label}, {way}: add", one(free["path"], "add", " add ").run, repo)
            note(f"{label}, {way}: a link leads to what Git does not hold", bool(dead_links(repo)), str(status(repo)))
            if says_it("check", "is still only on this computer") and says_it("check", words):
                if way == "others may see it":
                    works(f"{label}: git add {loose}", f"git add {loose}", repo)
                else:
                    unlink(f"{label}, {way}", repo, set(git("ls-files", repo).splitlines()))
            works(f"{label}, {way}: commit", one(free["path"], "check", "git commit").run, repo)
            note(f"{label}, {way}: no saved page links to what Git does not hold", not dead_links(repo), str(dead_links(repo)))
            note(f"{label}, {way}: the file is in Git only if the reader said so", (f"?? {loose}" in status(repo)) == (way == "it stays private"), str(status(repo)))
        # With nothing to add, a page of the reader may link to such a file all the same.
        private = at(free["path"], "sources.md")
        for way, words in (("others may see it", "If others may see that file, add it with `git add` and its name."), ("it stays private", "If it stays private, take each link to it out of the other pages, and run `git add` with the names of those pages.")):
            home, repo = reader(f"nothing to add, own link, {way}")
            for name in own:
                write(repo / at(free["path"], name), "[Sources](sources.md)\n" if name in readmes_of or name == "README.md" else "mine\n")
            git(f"rm -q --cached --ignore-unmatch {private}", repo)
            git(f"add {' '.join(at(free['path'], name) for name in own if at(free['path'], name) != private)}", repo)
            git("commit -qm mine", repo)
            [clone] = [item for item in steps(free["path"])["clone"] if isinstance(item, build.Do)]
            do(repo, clone)
            code, out = run(one(free["path"], "look", " look ").run, repo, in_order=True)
            note(f"{label}, {way}: look ends with `Nothing to add.`, and a link leads to what Git does not hold", code == 0 and out.splitlines()[-1] == "Nothing to add." and bool(dead_links(repo)), out)
            if says_it("look", "A link to a file of yours that Git does not hold leads nowhere for other people.") and says_it("look", words):
                if way == "others may see it":
                    works(f"{label}: git add {private}", f"git add {private}", repo)
                else:
                    unlink(f"{label}, nothing to add, {way}", repo, set(git("ls-files", repo).splitlines()))
                works(f"{label}, nothing to add, {way}: commit", "git commit -qm links", repo)
            note(f"{label}, nothing to add, {way}: no saved page links to what Git does not hold", not dead_links(repo), str(dead_links(repo)))
            note(f"{label}, nothing to add, {way}: the file is in Git only if the reader said so", (f"?? {private}" in status(repo)) == (way == "it stays private"), str(status(repo)))

    # The reader has a file in each folder: there is nothing to add.
    home, repo = reader("nothing to add")
    for name in own:
        write(repo / at(free["path"], name).rpartition("/")[0] / "mine.bin", "mine\n")
        if name not in readmes_of:
            write(repo / at(free["path"], name), "mine\n")
    commit(repo)
    [clone] = [item for item in steps(free["path"])["clone"] if isinstance(item, build.Do)]
    do(repo, clone)
    code, out = run(one(free["path"], "look", " look ").run, repo, in_order=True)
    note(f"{label}: with a file in each folder, look ends with `Nothing to add.`", code == 0 and out.splitlines()[-1] == "Nothing to add.", out)
    godot = says_it("look", "With Godot, do step") if free.get("godot") else False
    these = ("rows", "them") if len(table) > 1 else ("row", "it")
    if not table:
        says_it("look", "**Does it end with `Nothing to add.`?** Then no note is written. You are done: skip all other steps.")
        note(f"{label}: no note is written", not (repo / ".parts").exists() and not status(repo), str(status(repo)))
    elif says_it("look", f"**Does it end with `Nothing to add.`?** Then no note is written. If you want the {these[0]} that it printed, put {these[1]} into `AGENTS.md`"):
        [row] = [item for item in steps(free["path"])["row"] if isinstance(item, build.Edit)]
        note(f"{label}, nothing to add: AGENTS.md gets the row", set(build.free_rows(part, free["path"])) <= set(out.splitlines()) and edit(row, repo))
        if godot:
            write(repo / free["path"] / ".gdignore", "")
            for item in steps(free["path"])["godot"]:
                if isinstance(item, build.Do):
                    do(repo, item)
        works(f"{label}, nothing to add: commit", "git commit -qam row", repo)
        note(f"{label}, nothing to add: `.gdignore` is saved where Godot needs it", not free.get("godot") or git(f"ls-files {free['path']}/.gdignore", repo).strip() != "", str(status(repo)))
        note(f"{label}: no note is written", not (repo / ".parts").exists() and not status(repo), str(status(repo)))

    path = free["path"]
    if readmes_of:
        # The reader has a file in one folder, and writes into one README.md.
        mine = at(at(path, Path(readmes_of[-1]).parent.as_posix().lstrip(".")), "mine.bin")
        home, repo = reader("own file")
        write(repo / mine, "mine\n")
        commit(repo)
        [clone] = [item for item in steps(path)["clone"] if isinstance(item, build.Do)]
        do(repo, clone)
        code, out = run(one(path, "look", " look ").run, repo)
        added = [line[6:] for line in out.splitlines() if line.startswith("  add ")]
        taken = at(path, readmes_of[-1])
        note(f"{label}: leaves out the README.md of a folder with a file of the reader", code == 0 and taken not in added and f"  leave out {taken}:" in out, out)
        if added:
            works(f"{label}, own file: add", one(path, "add", " add ").run, repo)
            for row in [item for item in steps(path).get("row", []) if isinstance(item, build.Edit)]:
                note(f"{label}, own file: AGENTS.md gets the row", edit(row, repo))
            commit(repo)
            write(repo / added[-1], "my own words\n")
            commit(repo)
            remove(repo, path, kept=(added[-1],), never=tuple(at(path, name) for name in own if at(path, name) not in added))
            note(f"{label}: the file and the words of the reader stay", (repo / mine).read_text() == "mine\n" and (repo / added[-1]).read_text() == "my own words\n")

        # Take the README files out, and remove the note that is left.
        home, repo = reader("README files out")
        add(home, repo, path)
        if says_it("readmes", "holds a file of yours that is saved in Git (committed): Git keeps no empty folder"):
            for name in own:
                write(repo / at(path, name).rpartition("/")[0] / "mine.bin", "mine\n")
            commit(repo)
        words = at(path, readmes_of[0])
        write(repo / words, "my own words\n")
        commit(repo)
        [_, rm, save] = [item for item in steps(path)["readmes"] if isinstance(item, build.Do)]
        # The commands as the page prints them, with the names taken out where the page says so.
        _, printed_rm, printed_save = (section_commands(page, taking_out) + ["", "", ""])[:3]
        note(f"{label}: the page takes out each README.md and no other file", sorted(printed_rm.split()[2:]) == sorted(at(path, name) for name in readmes_of), printed_rm)
        line = printed_rm
        if says_it("readmes", "each `README.md` in which you or anybody else wrote"):
            line = " ".join(word for word in line.split() if word != words)
        if line != "git rm":
            do(repo, rm, line)
            do(repo, save, printed_save)
        note(f"{label}: the README files are gone, and the files of the reader stay", (repo / words).is_file() and (repo / words).read_text() == "my own words\n" and not [name for name in readmes_of[1:] if (repo / at(path, name)).exists()])
        if len(readmes_of) == 1:
            write(repo / words, (ROOT / "parts" / part / "files" / readmes_of[0]).read_bytes())
            commit(repo)
        do(repo, rm, f"git rm {words}")
        works(f"{label}: save", "git commit -qm out", repo)
        code, out = run(one(path, "remove", " remove ").run, repo)
        note_file = note_of(path)
        if len(readmes_of) == len(own) and says_it("readmes", f"run `git rm {note_file}` and commit"):
            note(f"{label}: with all README files out, remove stops", code != 0 and f"None of its files is at `{path}`" in out, out)
            works(f"{label}: git rm {note_file}", f"git rm {note_file}", repo)
            note(f"{label}: no note is left", not (repo / note_file).exists())

        # Somebody else writes into a README.md, on a branch that is merged. The reader does not know, and follows the page.
        home, repo = reader("a teammate")
        add(home, repo, path)
        for name in own:
            write(repo / at(path, name).rpartition("/")[0] / "mine.bin", "mine\n")
        commit(repo)
        readmes = [at(path, name) for name in readmes_of]
        theirs = readmes[0]
        git("checkout -qb mate", repo)
        write(repo / theirs, "the words of a teammate\n")
        works(f"{label}: a teammate saves", "git -c user.name=mate -c user.email=mate@example.invalid commit -qam words", repo)
        git("checkout -q -", repo)
        git("merge -q --no-ff --no-edit mate", repo)
        look, takes, save = (section_commands(page, taking_out) + ["", "", ""])[:3]
        code, out = run(look, repo)
        seen = out.splitlines()
        note(f"{label}: the look before `git rm` names each README.md, and the changed one twice", code == 0 and look.split(" -- ")[-1].split() == takes.split()[2:] and [seen.count(name) for name in readmes] == [2] + [1] * (len(readmes) - 1), out)
        # The words of the page, written out here: they keep the file of the teammate.
        safe = [says_it("readmes", "A name that you see more than once was changed by somebody."), says_it("readmes", "A name that you do not see is not saved, or not there. Leave both out of the next command."), says_it("readmes", "each `README.md` in which you or anybody else wrote")]
        left = [name for name in takes.split()[2:] if not all(safe) or seen.count(name) == 1]
        if left:
            works(f"{label}: {takes}", " ".join([*takes.split()[:2], *left]), repo)
            works(f"{label}: {save}", save, repo)
        note(f"{label}: the file of the teammate stays, and the other README files are gone", (repo / theirs).is_file() and (repo / theirs).read_text() == "the words of a teammate\n" and not any((repo / name).exists() for name in readmes[1:]) and not status(repo), str(status(repo)))

    # A stop in the middle of "add": the files are there, and there is no note. The reader wrote a file of their own after `look`.
    home, repo = reader("stopped")
    [clone] = [item for item in steps(path)["clone"] if isinstance(item, build.Do)]
    do(repo, clone)
    do(repo, one(path, "look", " look "))
    mine = at(path, own[0]) if len(own) > 1 else ""
    if mine:
        write(repo / mine, "my own words\n")
    before = status(repo)
    script = home / "repo-parts/part.sh"  # the trial's own download: the script dies right after it has written the files
    whole, last = script.read_text(encoding="utf-8"), 'stop "Git could not add the files. Its message is above."\n'
    write(script, whole.replace(last, last + "kill -9 $$\n"))
    _, out = run(one(path, "add", " add ").run, repo, in_order=True)  # on Windows, Git ends with 0 after a killed script
    write(script, whole)
    printed = [line[6:] for line in out.splitlines() if line.startswith("  add ")]
    note(f"{label}: a stopped add has printed its names, and left no note", "Added." not in out and printed and mine not in printed and all((repo / name).is_file() for name in printed) and not (repo / ".parts").exists(), out)
    git(f"rm -q --cached {printed[-1]}", repo)  # as a stop between the files leaves them: some chosen, some loose
    shows, choose, drop = (section_commands(page, "If something goes wrong") + ["", "", ""])[:3]
    [show, *_] = [item for item in steps(path)["wrong"] if isinstance(item, build.Do)]
    out = do(repo, show, shows)
    # Written out here, not taken from build.py: these words keep the reader's files safe.
    safe = [says_it("wrong", "Write only the names that `add` printed with `add` and that `git status` shows"), says_it("wrong", "Is the list gone from your screen, or are you not sure whether you wrote in a file? Then leave that file alone.")]
    if all(safe):
        left = [name for name in printed if any(line.endswith(f" {name}") for line in out.splitlines())]
        note(f"{label}: git status shows each file that a stop has left", left == printed, out)
        for line, start in ((choose, 2), (drop, 3)):
            listed = line.split()[start:]
            note(f"{label}: the page names the files of the part: {line}", sorted(listed) == sorted(at(path, name) for name in own), line)
            works(f"{label}, stopped: {line}", " ".join([*line.split()[:start], *(name for name in listed if name in left)]), repo)
    note(f"{label}: after that the project is as before, with the reader's file", status(repo) == before and (not mine or (repo / mine).read_text() == "my own words\n") and not any((repo / name).exists() for name in printed), str(status(repo)))
    if mine:
        (repo / mine).unlink()
    do(repo, one(path, "look", " look "))
    do(repo, one(path, "add", " add "))

    command = one(path, "check", " check") if table else one(path, "look", " look ")
    code, out = run(command.run.replace(build.NEAR, "../nothere"), repo)
    note(f"{label}: a wrong place of the collection shows an error that names part.sh", code != 0 and "part.sh" in out and "stop:" not in out and says_it("wrong", "An error that names `part.sh`, without `stop:`"), out)
    for name, was in build.older_notes(part).items():
        try_without_a_path(part, name, was, label, page, reader)
    note(f"{label}: each output on the page was compared with a real one", set(shown) <= compared, str(set(shown) - compared))


def try_without_a_path(part: str, old: str, was: str, label: str, page: str, reader) -> None:
    """A reader of an older page, or of a page for a whole project, has a note without a path, and follows the page of the part."""
    note_file, label = f".parts/{old}.toml", f"{label}, note {old}"
    title = "Added it without a path?"
    # What all old notes share stands first. With several, the steps of each begin with its name.
    intro, *blocks = re.split(r"(?m)^(?=\*\*The note )", section_text(page, title))
    steps_of = next((block for block in blocks if block.startswith(f"**The note `{note_file}`")), "") if len(build.older_notes(part)) > 1 else intro

    def says_it(words: str, where: str = steps_of) -> bool:
        return note(f"{label}: its steps say: {words}", words in where)

    rows = build.old_rows(part, old)
    another = "| Words of another part | `notes/` |"
    files = {build.at(was, name): file.read_bytes() for name, (file, _) in build.sources(part).items()}
    filled = [name for name, data in files.items() if b"FILL_ME_IN" in data]
    # A project of several keeps some parts in a folder, with a note there.
    several = len([data for data in files.values() if b"FILL_ME_IN" not in data]) > 1
    for folder, partial in [("", False), *([("packages/ui", False)] if build.PARTS[part]["place"] == "package" else []), *([("", True), *([("packages/ui", True)] if build.PARTS[part]["place"] == "package" else [])] if several else [])]:
        if folder and not says_it(f"Then write `{folder}/` before each name in the commands below.", intro):
            continue
        home, repo = reader(f"without a path {old} {folder.replace('/', ' ')}{' partial' if partial else ''}")
        here = repo / folder
        # Somebody who had a file of the part before taking it: older pages left it out, and told them to leave out the note.
        mine = next(name for name in files if name not in filled)
        if partial:
            write(here / mine, "my own words\n")
            commit(repo)
        here.mkdir(parents=True, exist_ok=True)
        for name, data in files.items():
            if not (partial and name == mine):
                write(here / name, data)
        if not partial:
            write(here / note_file, "files = []\n")
        fill_blanks(repo) if filled else None
        if rows:
            write(repo / "AGENTS.md", FREE_AGENTS.replace("| Code | `src/` |\n", "| Code | `src/` |\n" + "".join(f"{row}\n" for row in [*rows, another])))
        commit(repo)
        # Somebody has written in one of the files since.
        theirs = next(name for name in files if name not in filled and not (partial and name == mine))
        write(here / theirs, "the words of a teammate\n")
        commit(repo)
        # A page with several old notes has the three commands for each of them, in their order.
        start = 3 * list(build.older_notes(part)).index(old)
        look, takes, save = (section_commands(page, title)[start:] + ["", "", ""])[:3]
        put = (lambda name: f"{folder}/{name}") if folder else (lambda name: name)
        look, takes = (" ".join([*line.split()[:start], *map(put, line.split()[start:])]) for line, start in ((look, line_start(look)), (takes, 2)))
        code, out = run(look, repo)
        seen = out.splitlines()
        note(f"{label}: the page's look names each file of a reader without a path", code == 0 and all(put(name) in seen for name in files if name not in filled) and seen.count(put(theirs)) == 2, out)
        left = takes.split()[2:]
        if says_it("Take out of the next command each such name, and each file in which you or anybody else wrote"):
            left = [name for name in left if name != put(theirs)]
        if partial and says_it(f"**No `{note_file}`?** Older pages told some readers to leave it out. Then leave it out of the command, and also each file that you had before you took these"):
            left = [name for name in left if name not in (put(note_file), put(mine))]
        note(f"{label}: the command takes no file with blanks to fill in", not any(put(name) in left for name in filled), takes)
        if left:
            works(f"{label}, without a path: git rm", " ".join(["git", "rm", *left]), repo)
        if rows:
            [drop] = [item for item in by_key(build.free_sections(part))["older"] if isinstance(item, build.Edit) and f"came with `{old}`" in item.say]
            note(f"{label}: the page prints the rows that came with it, and they can be taken out", all(says_it(row) for row in rows) and edit(drop, repo))
            note(f"{label}: the row of another part stays", another in (repo / "AGENTS.md").read_text(encoding="utf-8").splitlines())
            if says_it("If you changed it, run `git add AGENTS.md`."):
                git("add AGENTS.md", repo)
        if says_it(build.DEAD):
            unlink(label, repo, set(git("ls-files", repo).splitlines()) - {"AGENTS.md"})
        works(f"{label}, without a path: {save}", save, repo)
        note(f"{label}: no saved page has a dead link afterwards", not dead_links(repo), str(dead_links(repo)))
        stay = [theirs, *filled, *([mine] if partial else [])]
        note(f"{label}: after the section, only files with somebody's words are left", all((here / name).is_file() for name in stay) and not any((here / name).exists() for name in files if name not in stay) and not (here / note_file).exists() and not status(repo), str(status(repo)))


def line_start(line: str) -> int:
    """Where the names begin in a command of Git that ends with ` -- ` and names."""
    words = line.split()
    return words.index("--") + 1 if "--" in words else len(words)


def main() -> int:
    global BASE, ENV, PATCHES, POOL
    PATCHES = {(part, eco): (ROOT / build.patch_name(part, eco)).read_bytes() if build.sources(part, eco) else b"" for part in build.PARTS for eco in build.ecosystems_of(part)}
    first, tasks = [], []
    if "shell" in WHAT:
        tasks.append((try_shell,))
    if {"parts", "cases"} & set(WHAT):
        tasks += [(try_start,), (try_kept_env,), (try_kept_ignore,), (try_certificate,), (try_loose_env,), (try_words,), (try_ignored,), (try_own_ignores,), (try_contributing,), (try_text, "Unix", b"\n"), (try_text, "Windows", b"\r\n"), (try_docs,), (try_arrangements,), (try_notes,), (try_work_tracker,), (try_ci_in_a_folder,), (try_older_rows,), (try_go_names,), (try_cargo_workspace,), (try_rust_example,)]
    if {"parts", "pages"} & set(WHAT):
        tasks += [(try_page, f"{part} {eco or ''}".strip(), build.page_name(part, eco), build.Take(part, eco)) for part, eco in PATCHES if "free" not in build.PARTS[part]]
        tasks += [(try_set, page, f"sets/{page}.md", takes) for name in build.SETS for page, takes in build.set_pages(name).items()]
    if {"parts", "cases", "free"} & set(WHAT):
        tasks += [(try_free, part) for part, data in build.PARTS.items() if "free" in data]
    for name, components in [page for kind in ONLY or build.KINDS for page in build.pages_of(kind).items()]:
        if "kinds" in WHAT:
            tasks.append((try_inside, name, components))
            ways = [(walk, *way) for way in walks(name, components)]
            first.append(ways[0])
            tasks += ways[1:]
        if "choices" in WHAT:
            groups = [(try_choices, name, components, *group) for group in choices(components)]
            first += [] if "kinds" in WHAT else groups[:1]
            tasks += [*(groups if "kinds" in WHAT else groups[1:]), (try_later, name, components), *[(try_folders, name, components, part) for part in IN_FOLDERS], (try_tests_by_kind, name, components)]
    if "choices" in WHAT:
        tasks += [(try_first_tests,), (try_own_test,), (try_workspaces,)]
    first, tasks = first[SLICE - 1::SLICES], tasks[SLICE - 1::SLICES]
    for task in list(tasks):  # the first trial of this page is in another slice, so another one fills the stores
        if task[0] is walk and task[1] not in {trial[1] for trial in first}:
            first.append(task)
            tasks.remove(task)
    # On GitHub the folder for scratch is on the faster drive of Windows. The stores of npm and uv go there too.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True, dir=os.environ.get("RUNNER_TEMP")) as temporary:
        BASE = Path(temporary).resolve()

        def ended(number: int, _) -> None:  # a run that is stopped would leave gigabytes of trial projects behind
            subprocess.Popen = None  # the trials in the other threads start no program any more
            for _ in range(10):  # one that already runs may still write into the folder
                time.sleep(1)
                shutil.rmtree(BASE, ignore_errors=True)
                if not BASE.exists():
                    break
            os._exit(128 + number)

        signal.signal(signal.SIGTERM, ended)
        config = BASE / "gitconfig"
        # Git would tidy up in the background after a commit, and a clone made just then lacks files.
        config.write_text(f'[gc]\n\tauto = 0\n[maintenance]\n\tauto = false\n[user]\n\tname = t\n\temail = t@example.invalid\n[core]\n\tautocrlf = {CRLF}\n[safe]\n\tdirectory = *\n[url "{ROOT.as_uri()}"]\n\tinsteadOf = {build.SOURCE}\n', encoding="utf-8")
        ENV = {**os.environ, "GIT_CONFIG_GLOBAL": str(config), "GIT_CONFIG_NOSYSTEM": "1", "NO_COLOR": "1", "NEXT_TELEMETRY_DISABLED": "1", "PLAYWRIGHT_BROWSERS_PATH": str(BASE / "browsers")}
        if "RUNNER_TEMP" in os.environ:
            ENV |= {"npm_config_cache": str(BASE / "npm"), "UV_CACHE_DIR": str(BASE / "uv")}
        for key in ("VIRTUAL_ENV", "FORCE_COLOR"):
            ENV.pop(key, None)
        with ThreadPoolExecutor(max_workers=4) as POOL:
            for trial in first:  # one after the other: they fill the stores of npm and uv for all others. npx fails when four fetch the same program
                timed(*trial)
            for trial in tasks:
                begin(*trial)
            for done in TRIALS:  # the list grows meanwhile
                done.result()
    print("The slowest trials, with the time that they waited for a port:", *[f"{seconds:5.0f} s  {name}" for seconds, name in sorted(SECONDS, reverse=True)[:10]], sep="\n")
    print(f"{SHELL} autocrlf={CRLF} {' '.join([*WHAT, *ONLY])}{f' {SLICE}of{SLICES}' if SLICES > 1 else ''}: {sum(results)} of {len(results)} passed")
    return 0 if results and all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
