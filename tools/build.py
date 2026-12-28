"""Write the patches and all pages. With --check, fail if one is out of date.

Written by hand: parts/<part>/part.toml and its files, ecosystems/<name>.toml, kinds/<kind>.toml, sets/<set>.toml.
A part has `files/` for everybody and `files-<ecosystem>/` for one ecosystem. A file there takes the place of the
one with the same name in `files/`. A part that has such folders, or a <<marker>> in a file, gets one patch per
ecosystem. Every other part gets a single patch. A kind of text has an ecosystem without commands.

The pages in MOVED_KIND_PAGES and MOVED_PAGES use part.sh for every part. The others still use `git apply` until they are moved.

A part with a table [free] goes to any path: its files are named from inside that folder, its patch in
patches/folder/ has no receipt, for the script part.sh, and its page prints the commands of that script.
`was` is the folder where older pages put such a part, and `older` says the same for parts that had other names.
"""

import os
import re
import subprocess
import sys
import tempfile
import tomllib
from collections.abc import Callable, Iterable
from functools import cache
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://github.com/nguyenquocduyloc/template-draft"
RAW = f"{SOURCE.replace('github.com', 'raw.githubusercontent.com')}/main"  # single files
NEAR = "../template-draft"  # where a reader has the collection, seen from the project
APPLY = "git --git-dir=.git apply --index"  # both options together make Git stop outside the top folder
FITS = f"{APPLY} --check"  # with --index: Git stops in a wrong folder, and at a file that only the index has
LOOK = "git --git-dir=.git apply --check --summary"  # without --index: only then does Git see that a folder is a link that it does not track
RUNS = f"{SOURCE}/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess"
MADE = "<!-- Written by tools/build.py. Change {}, not this page. -->"
MARKER = re.compile(r"<<(\w+)>>")
MOVED_KIND_PAGES = {"package-python"}
MOVED_PAGES = {("agents-file", "python"), ("first-test", "python"), ("ci", "python"), ("example", "python")}


class Wrong(Exception):
    """Something in the sources that a person has to repair."""


def load(path: Path) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8"))


ECOSYSTEMS = {path.stem: load(path) for path in sorted((ROOT / "ecosystems").glob("*.toml"))}
SETS = {path.stem: load(path) for path in sorted((ROOT / "sets").glob("*.toml"))}
KINDS = {path.stem: load(path) for path in sorted((ROOT / "kinds").glob("*.toml"), key=lambda path: path.stem)}
ECOSYSTEMS = dict(sorted(ECOSYSTEMS.items(), key=lambda item: "only" in item[1]))  # "Another language" comes last
PARTS = {path.parent.name: load(path) for path in sorted((ROOT / "parts").glob("*/part.toml"))}


# No names of files here: in a workspace the lock file is in the top folder, and some projects do not keep it in Git.
# No folder: that would be node_modules/, in a project that does not ignore it.
CHANGED = "then `git status --short`, and `git add` each file it made or changed, but no folder."


NAMES = {"install": "Install", "start": "Start", "run": "Run a file", "test": "Test", "check": "Check", "build": "Build",
         "test_one": "Test one member", "run_one": "Start the program of one member", "add_one": "Install a package for one member"}
PLACES = {"code": "Code", "tests": "Test, if no other row fits", "examples": "Runnable example"}


def within(folder: str, line: str) -> str:
    """The same command, run in the top folder instead of in the folder of the program."""
    if not folder:
        return line
    tool, rest = line.split(" ", 1)
    if tool not in ("npm", "npx", "uv"):
        raise Wrong(f"how does `{line}` run for another folder? Say it in within(), in tools/build.py")
    # npx finds the tool in that folder, but starts it here. So Vitest has to hear where the tests are.
    return f"{tool} {'--directory' if tool == 'uv' else '--prefix'} {folder} {rest}" + (f" --root {folder}" if line.startswith("npx vitest ") else "")


def ci_lines(run: list[str], folder: str = "", only_with: str = "") -> list[str]:
    """Steps of a workflow."""
    if only_with and not folder:  # hashFiles looks from the top of the repository, and the project may be in a folder below it
        return [f"- run: if [ -f {only_with} ]; then {line}; fi" for line in run]
    before = f"if: hashFiles('{only_with}') != ''\n  " if only_with else ""
    return [f"- {before}run: {line}" + (f"\n  working-directory: {folder}" if folder else "") for line in run]


def programs_of(eco: str) -> dict[str, dict]:
    """The folder of each program in an ecosystem, and what we know about it. A single program is at the top."""
    return {folder: ECOSYSTEMS[other] for folder, other in ECOSYSTEMS[eco].get("together", {"": eco}).items()}


class Row(NamedTuple):
    """A row of a table in AGENTS.md. Without its owner, the row goes."""
    under: str
    line: str
    owner: str = ""  # a part, or "tests": any part that brings tests. Nothing: the program itself
    folder: str = ""


def rows_of(eco: str) -> list[Row]:
    """The rows of the part "agents-file" that a reader may have to delete, and for code all that it brings."""
    if is_text(eco):  # its AGENTS.md is written by hand, with the rows of parts that fit every project
        return [Row(item["under"], item["add"].strip(), part) for part in PARTS for item in asked(part, None, "shared") if item.get("brought") and item["file"] == "AGENTS.md"]
    found = []
    for folder, one in programs_of(eco).items():
        place = f" `{folder}/` |" if folder else ""
        found += [Row("Commands", f"| {NAMES[key]} |{place} `{line}` |", "tests" if key.startswith("test") else "", folder) for key, line in one["commands"].items()]
        found += [Row("Where new things go", f"| {PLACES[key]} | {words.replace('`', f'`{folder}/', 1) if folder else words} |", "", folder) for key, words in one["places"].items()]
    return found + [Row(item["under"], line, part) for part in PARTS for item in asked(part, eco, "shared") if item.get("brought") for line in item["add"].strip().splitlines()]


def asked(part: str, eco: str | None, key: str) -> list[dict]:
    """The entries of a list in part.toml that are for this ecosystem."""
    return [item for item in PARTS[part].get(key, []) if eco in ecosystems_of(part) and item.get("only", eco) == eco]


def is_text(eco: str | None) -> bool:
    """Whether projects of this ecosystem hold text and no program, so that nothing is installed, tested or built."""
    return bool(eco) and not {"commands", "together"} & set(ECOSYSTEMS[eco])


FIT_EXAMPLE = ", such as \"Test\" without tests"


def values(eco: str) -> dict[str, str]:
    """What the markers stand for in one ecosystem, or in several that stand together, each in its folder."""
    data = ECOSYSTEMS[eco]
    if is_text(eco):
        return {"name": data["name"], "fit_example": ""}
    programs, rows = programs_of(eco), rows_of(eco)
    several = "together" in data
    tables = {
        "command_table": "\n".join([*(["| To | In | Run |", "|---|---|---|"] if several else ["| To | Run |", "|---|---|"]), *[row.line for row in rows if row.under == "Commands"]]),
        "members": f"\n\n## Members\n{data['members']['table'].strip()}" if "members" in data else "",
        "place_rows": "\n".join(row.line for row in rows if row.under != "Commands"),
    }
    if "only" in data:  # we know no tools of this language
        return {**tables, "fit_example": FIT_EXAMPLE}
    known = {} if several else {
        **data["places"], "passed": data["test_tool"]["passed"],
        "importable": data.get("first_test", {}).get("needs", f"Your project has its code in {data['places']['code']}."),
        "example_needs": data.get("example", {}).get("needs") or f"Your project has its code in {data['places']['code']}. The test runs every program directly in `examples/`, also those that you have already: make sure that none of them sends or deletes something.",
        "example_exists": data.get("example", {}).get("exists") or "Keep your own file. Take the other one, so that your examples are tested too.",
        "first_test_checks": data.get("first_test", {}).get("checks", "It loads your code."),
        "example_tested": data.get("example", {}).get("tested", "Your tests run it, so you see when it no longer works."),
        "example_check": data.get("example", {}).get("check", data["commands"]["test"]),
        "example_sees": data.get("example", {}).get("sees", data["test_tool"]["passed"]),
        "test_fit": data["test_tool"].get("fit", ""),
    }
    return {
        **next(iter(programs.values()))["commands"],  # of the first program: examples of a command
        **known, "fit_example": FIT_EXAMPLE, "name": data["name"], "lock": "` and `".join(f"{folder}/{one['lock']}".lstrip("/") for folder, one in programs.items()),
        "test_tool_ready": " ".join(f"If {one['test_tool']['name']} is missing, {f'go into `{folder}`, ' if folder else ''}run `{one['test_tool']['add']}`, {CHANGED}" for folder, one in programs.items() if "add" in one["test_tool"]),
        **tables,
        "ci_first": f"Are your programs not in {listing([f'{folder}/' for folder in programs], 'and')}? Use your own folders instead, in all that follows." if several else "",
        "in_folders": f"Your programs are in {listing([f'{folder}/' for folder in programs], 'and')}." if several else "",
        "ci_folder": "With other folders than these, write yours in each `working-directory` and each `hashFiles`." if several else "Is your project in a folder, such as `backend/`? Below `runs-on: ubuntu-latest`, add the line `defaults: { run: { working-directory: backend } }`, as far to the right. For several such projects, copy the whole job `check`, each with a name and a folder of its own.",
        "ci_setup": "\n".join(dict.fromkeys("\n".join(one["ci"]["setup"]) for one in programs.values())),
        "ci_run": "\n".join([
            *[step for folder, one in programs.items() for step in ci_lines(one["ci"]["run"], folder)],
            *[step for part in PARTS for item in asked(part, eco, "checks") for step in ci_lines(item["run"], item.get("in", ""), item["file"])],
        ]),
    }


def manifests(eco: str) -> list[str]:
    """The files that change when a test tool is added. None in a language that brings its own."""
    return [f"{folder}/{name}".lstrip("/") for folder, one in programs_of(eco).items() if "add" in one["test_tool"] for name in (one["test_tool"]["manifest"], one["lock"])]


def fill(text: str, eco: str | None, where: str) -> str:
    """Replace the markers. A value of several lines keeps the indentation of its marker."""
    def one(match: re.Match) -> str:
        known = values(eco) if eco else {}
        if match[1] not in known:
            raise Wrong(f"{where}: unknown marker {match[0]}")
        before = text[: match.start()].rpartition("\n")[2]
        return known[match[1]].replace("\n", "\n" + (before if before.isspace() else ""))
    return MARKER.sub(one, text)


@cache  # asked thousands of times in one run
def sources(part: str, eco: str | None = None) -> dict[str, tuple[Path, str]]:
    """Name in the project -> (file here, mode). Only files that Git tracks have a mode."""
    folder, found = ROOT / "parts" / part, {}
    for top in ["files", f"files-{eco}"] if eco else ["files"]:
        if not (folder / top).is_dir():
            continue
        listed = subprocess.run(["git", "ls-files", "-s", "-z", "--", f"parts/{part}/{top}"], cwd=ROOT, check=True, capture_output=True).stdout
        for line in filter(None, listed.decode().split("\0")):
            meta, path = line.split("\t", 1)
            found[path.removeprefix(f"parts/{part}/{top}/")] = (ROOT / path, meta.split()[0])
    return found


def is_marked(data: bytes) -> bool:
    """Whether a file holds a marker. A file that is not text has none."""
    try:
        return bool(MARKER.search(data.decode()))
    except UnicodeDecodeError:
        return False


def ecosystems_of(part: str) -> list[str | None]:
    """The ecosystems that have a patch of their own for this part, or [None] for one patch for all."""
    folder = ROOT / "parts" / part
    marked = any(is_marked(path.read_bytes()) for path, _ in sources(part).values())
    own = [eco for eco in ECOSYSTEMS if (folder / f"files-{eco}").is_dir()]
    own_code = [eco for eco in own if not is_text(eco)]
    return [eco for eco, data in ECOSYSTEMS.items() if eco in own or (marked and not own_code and not is_text(eco) and "in" not in data and part in data.get("only", [part]))] or [None]


def kept(part: str) -> bool:
    """A free part that a page in kinds/ or sets/ still adds at its old place, with a patch of the old sort too."""
    listed = [one.get(key, []) for data in KINDS.values() for one in [data, *data.get("components", [])] for key in ("ticked", "listed", "after")]
    return "free" in PARTS.get(part, {}) and any(part in names for names in [*listed, *[data["parts"] for data in SETS.values()]])


def folder_patch(part: str, eco: str | None = None) -> str:
    """The patch that part.sh reads."""
    return f"patches/folder/{eco}/{part}.patch" if eco else f"patches/folder/{part}.patch"


def patch_name(part: str, eco: str | None) -> str:
    """The patch that the commands of a page name."""
    if "free" in PARTS.get(part, {}) and not kept(part):
        return folder_patch(part)
    return f"patches/{eco}/{part}.patch" if eco else f"patches/{part}.patch"


def before_files(part: str) -> bytes:
    """The lines that part.sh reads in a patch, before its files. A part with fixed places goes to the top folder."""
    if "free" not in PARTS[part]:  # its README.md is what the reader wants where there are blanks to fill in
        content = any(b"FILL_ME_IN" in path.read_bytes() for path in (ROOT / "parts" / part).glob("files*/**/README.md"))
        return "".join(["path: .\n", f"source: {SOURCE}\n", "top: yes\n", "readme: yes\n" if content else ""]).encode()
    free = PARTS[part]["free"]
    found = {"path": free["path"], "also": " ".join(free["also"]), "source": SOURCE, "top": "yes" if free.get("top") else "", "readme": "yes" if free.get("readme") else ""}
    return "".join([*[f"row: {line}\n" for line in free_rows(part)], *[f"{key}: {value}\n" for key, value in found.items() if value]]).encode()


def free_rows(part: str, path: str = "{}") -> list[str]:
    """The rows for AGENTS.md of a free part, at a path. Some parts have none."""
    return PARTS[part]["free"].get("row", "").replace("{}", path).replace("`./", "`").strip().splitlines()


def at(folder: str, name: str) -> str:
    """The name of a file in a folder, also in the top folder, "."."""
    return name if folder in ("", ".") else f"{folder}/{name}"


def single(part: str, eco: str | None) -> str:
    """Where a reader puts the patch who downloads only that: in a new folder, so that nothing is replaced. Two languages fit side by side."""
    return f"{'-'.join([NEAR, *filter(None, [eco]), part])}/{part}.patch"


def check_tracked() -> None:
    """A file that Git does not know would be left out of the patch without a word."""
    listed = subprocess.run(["git", "ls-files", "--others", "-z", "--", "parts"], cwd=ROOT, check=True, capture_output=True).stdout.decode()
    new = [name for name in listed.split("\0") if re.match(r"parts/[^/]+/files", name) and "__pycache__" not in name and not name.endswith(".DS_Store")]
    if new:
        raise Wrong("Git does not track these files yet, so they would be missing from the patch:\n  " + "\n  ".join(new) + "\nRun `git add --force` with their names, then build again.")
    for part in PARTS:
        for eco in ecosystems_of(part):
            if not sources(part, eco) and not PARTS[part].get("shared"):  # a part may only ask for a change to a file of the reader
                raise Wrong(f"parts/{part} holds no files. Put them in parts/{part}/files/ and run `git add` with their names.")
            strange = [name for name in sources(part, eco) if not re.fullmatch(r"[\w./-]+", name, re.ASCII)]
            if strange:
                raise Wrong(f"parts/{part}: use only letters, digits and . _ - in file names: {strange}")


def git(*args: str, cwd: Path, env: dict[str, str], data: bytes | None = None) -> bytes:
    return subprocess.run(["git", *args], cwd=cwd, env=env, input=data, check=True, capture_output=True).stdout


def at_old_place(part: str, eco: str | None) -> dict[str, tuple[Path, str]]:
    """The files of a part where the patch of the old sort puts them, as the pages in kinds/ and sets/ add them."""
    was = PARTS[part].get("free", {}).get("was", "")
    return {at(was, name): value for name, value in sources(part, eco).items()}


def build(part: str, eco: str | None, free: bool) -> bytes:
    """Place the files and a receipt in an empty repository and return the difference. A part without files has none."""
    if not sources(part, eco):
        return b""
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder) / "work"
        work.mkdir()
        config = Path(folder) / "config"
        config.write_text("[core]\n\tautocrlf = false\n\tsafecrlf = false\n", encoding="utf-8")
        env = {**os.environ, "GIT_CONFIG_GLOBAL": str(config), "GIT_CONFIG_NOSYSTEM": "1"}
        git("init", "-q", cwd=work, env=env)

        def place(name: str, mode: str, data: bytes) -> None:
            blob = git("hash-object", "-w", "--stdin", cwd=work, env=env, data=data).decode().strip()
            git("update-index", "--add", "--cacheinfo", f"{mode},{blob},{name}", cwd=work, env=env)

        found = sources(part, eco) if free else at_old_place(part, eco)
        for name, (path, mode) in found.items():
            data = path.read_bytes()
            place(name, mode, fill(data.decode(), eco, f"parts/{part}: {name}").encode() if eco and is_marked(data) else data)
        if not free:  # part.sh writes the note itself, with the path that the reader chose
            lines = [f'part = "{part}"', *([f'ecosystem = "{eco}"'] if eco else []), f'source = "{SOURCE}"', "files = ["]
            place(f".parts/{part}.toml", "100644", "\n".join([*lines, *[f'    "{name}",' for name in sorted(found)], "]", ""]).encode())
        difference = git("diff", "--cached", "--binary", *(["--full-index"] if free else []), "--no-ext-diff", "--no-color", "--default-prefix", cwd=work, env=env)
        return before_files(part) + difference if free else difference


def placed(patch: bytes) -> list[tuple[str, str]]:
    """Name and mode of every new file, in the order in which Git prints them."""
    names, name = [], ""
    for line in patch.decode(errors="replace").splitlines():
        if line.startswith("diff --git a/"):
            name = line.rsplit(" b/", 1)[1]
        elif line.startswith("new file mode "):
            names.append((name, line.removeprefix("new file mode ")))
    return names


def shell(command: str) -> list[str]:
    return ["```shell", command, "```", ""]


def text(*lines: str) -> list[str]:
    return ["```text", *lines, "```", ""]


Patches = dict[tuple[str, str | None], bytes]  # by part and ecosystem


class Take(NamedTuple):
    """A part on a page, with its ecosystem (None: the same for all) and the folder that it goes into."""
    part: str
    eco: str | None
    folder: str = ""

    @property
    def key(self) -> tuple[str, str | None]:
        return self.part, self.eco

    @property
    def near(self) -> str:
        return f"{NEAR}/{patch_name(*self.key)}"

    @property
    def word(self) -> str:
        """The name that part.sh knows it by."""
        return self.part if "free" in PARTS[self.part] or not self.eco else f"{self.eco}/{self.part}"

    def __str__(self) -> str:
        return f"`{self.part}`" + (f" in `{self.folder}`" if self.folder else "")


class When(NamedTuple):
    """Which readers a step is for, by the parts that they take."""
    every: tuple[Take, ...] = ()
    some: tuple[Take, ...] = ()
    none: tuple[Take, ...] = ()

    def fits(self, chosen: set[Take]) -> bool:
        return set(self.every) <= chosen and (not self.some or bool(set(self.some) & chosen)) and not set(self.none) & chosen

    def __str__(self) -> str:
        wanted = ", and with ".join(filter(None, [listing(self.every, "and"), listing(self.some, "or")]))
        return "Only " + ", but ".join(filter(None, [f"with {wanted}" if wanted else "", f"without {listing(self.none, 'and')}" if self.none else ""])) + ": "


class Do(NamedTuple):
    """A command on a page, and what it prints. The trials run it and check each of these claims."""
    run: str
    say: str = ""
    sees: str = ""  # words that it prints
    files: tuple[str, ...] = ()  # git status names these too, besides the files of the parts
    prints: tuple[str, ...] = ()  # all lines that it prints
    silent: bool = False
    fails: bool = False  # it ends with an error, and that is right here
    after: str = ""
    when: When = When()
    takes: tuple[Take, ...] = ()  # the parts in the command; a reader deletes names ...
    more: tuple[Take, ...] = ()  # ... or adds one of these
    indent: bool = False
    serves: bool = False  # it runs until the reader stops it
    last: str = ""  # where "sees" has to stand, such as "in the last line", and the words that must not


class Ask(NamedTuple):
    """An address to open while the app runs, and words that the answer holds."""
    url: str
    shows: str
    say: str
    when: When = When()


class Edit(NamedTuple):
    """A change that the reader makes by hand: add lines, below a heading or at the end, or replace a line, or drop rows of a table.

    Without add and drop, the reader decides what to change.
    """
    file: str
    say: str
    add: str = ""
    under: str = ""
    drop: tuple[str, ...] = ()
    replace: str = ""
    after: str = ""
    when: When = When()


class Section(NamedTuple):
    key: str
    title: str
    items: list[str | Do | Edit | Ask]
    step: bool = True


def listing(names: Iterable, last: str) -> str:
    names = [f"`{name}`" if type(name) is str else str(name) for name in names]
    return f" {last} ".join(filter(None, [", ".join(names[:-1]), *names[-1:]]))


def upper(words: str) -> str:
    return words[:1].upper() + words[1:]


def lines_of(item: str | Do | Edit | Ask) -> list[str]:
    if isinstance(item, str):
        return [item, ""]
    if isinstance(item, Ask):
        words = f"open `{item.url}` in your browser. {upper(item.say)}"
        return [f"{item.when}{words}" if any(item.when) else upper(words), ""]
    say = f"{item.when}{item.say}" if any(item.when) else item.say
    lines = [say, ""] if say else []
    if isinstance(item, Edit):
        return [*lines, *(text(item.add) if item.add else []), *([item.after, ""] if item.after else [])]
    lines += shell(item.run)
    if item.prints:
        lines += ["You see:", "", *text(*item.prints)]
    seen = " ".join(filter(None, ["This prints nothing." if item.silent and not item.run.startswith("cd ") else f"You see `{item.sees}`{f' {item.last}' if item.last else ''}." if item.sees and not item.fails else "", item.after]))
    lines += [seen, ""] if seen else []
    return [f"  {line}" if line else "" for line in lines] if item.indent else lines


def render(top: list[str], sections: list[Section], end: list[str]) -> bytes:
    """Number the steps, and put the numbers where the text says [[key]]."""
    numbers = {section.key: str(number) for number, section in enumerate([s for s in sections if s.step], 1)}
    lines = list(top)
    for section in sections:
        lines += [f"## {numbers[section.key]}. {section.title}" if section.step else f"## {section.title}", ""]
        for item in section.items:
            lines += lines_of(item)
    page = "\n".join([*lines, *end]).replace("\n  ```\n\n- ", "\n  ```\n- ")
    # Bullets stand together.
    page = re.sub(r"(?m)^(- .*)\n\n(?=- )", r"\1\n", page)
    return re.sub(r"\[\[(\w+)\]\]", lambda match: numbers[match[1]], page).encode()


def page_name(part: str, eco: str | None) -> str:
    """One page per ecosystem. A part with a single page has it as its README.md."""
    return f"parts/{part}/{eco if len(ecosystems_of(part)) > 1 else 'README'}.md"


def has(take: Take, key: str) -> bool:
    """Whether a part brings tests, a test tool and so on. A list names the languages in which it does."""
    value = PARTS[take.part].get(key)
    return take.eco in value if isinstance(value, list) else bool(value)


def own_files(patch: bytes) -> list[str]:
    return [name for name, _ in placed(patch) if not name.startswith(".parts/")]


def brings(take: Take, patches: Patches) -> str:
    """What the reader gets, in words."""
    return listing(own_files(patches[take.key]), "and") or f"a section in {listing([item['file'] for item in shared(take)], 'and')}"


def preview(takes: Iterable[Take], patches: Patches) -> tuple[str, ...]:
    """What Git prints for these parts."""
    return tuple(f" create mode {mode} {take.folder + '/' if take.folder else ''}{name}" for take in takes for name, mode in placed(patches[take.key]))


def say(take: Take, key: str) -> str:
    raw = PARTS[take.part].get(key, "")
    return " ".join(fill(raw.get(take.eco, "") if isinstance(raw, dict) else raw, take.eco, f"parts/{take.part}/part.toml").split())


def shared(take: Take) -> list[dict]:
    """The changes to files of the reader that a part asks for."""
    found = [{"under": "", "replace": ""} | item | {"add": item["add"].strip("\n")} for item in asked(*take.key, "shared")]
    if take.folder:  # a row names each file as it is called in the program. AGENTS.md at the top needs the folder too
        found = [item | {key: re.sub(r"`([^`]+)`", rf"`{take.folder}/\1`", item[key]) for key in ("add", "replace")} if item["under"] and "in" in ECOSYSTEMS.get(take.eco, {}) else item for item in found]
    return found


def steps_of(take: Take, alone: bool) -> list[Do]:
    """What the reader runs after the files are there. A page for a whole project leaves out what its last step does."""
    return [
        Do(item["run"], upper(item["say"]) if alone else item["say"], item.get("sees", ""), silent=item.get("silent", False), after=item.get("after", ""), when=When() if alone else When(every=(take,)), last=item.get("last", ""))
        for item in asked(*take.key, "steps") if alone or not item.get("alone")
    ]


def inside(eco: str | None) -> str:
    """The folder of this program in a project of several, or an example of one."""
    whole = ECOSYSTEMS.get(ECOSYSTEMS.get(eco, {}).get("in"), {})
    return next((folder for folder, other in whole.get("together", {}).items() if other == eco), "packages/ui")


def replaced(item: dict, folder: str) -> str:
    """What a page calls the row of AGENTS.md whose place a part takes."""
    where = f" of `{folder}/`" if folder else ""
    return f"put {'these rows' if chr(10) in item['add'] else 'this row'} in the place of the row \"{item['replace'].split('|')[1].strip()}\"{where} in the table under \"{item['under']}\":"


def ends_with_it(eco: str | None) -> str:
    """Where the words for tests that passed have to stand, if they do not count everywhere."""
    return ECOSYSTEMS.get(eco, {}).get("test_tool", {}).get("last", "")


def undo_of(take: Take) -> list[str | Do]:
    """What the reader does to remove a part, after Git has taken out its files. All of it goes into one commit."""
    word, rows = PARTS[take.part].get("named"), [line for item in shared(take) if item["under"] and not item["replace"] for line in item["add"].splitlines()]
    if [line for line in rows if not word or word not in line]:
        raise Wrong(f"parts/{take.part}/part.toml: `named` is the word that stands in each of its rows")
    changed = "If you changed it, run `git add AGENTS.md`."
    cells = " and ".join(dict.fromkeys('"' + line.split("|")[1].strip() + '"' for line in rows))
    named = f"Take the row{'s' if len(rows) > 1 else ''} {cells} with `{word}` out of `AGENTS.md`. {changed}"
    which = f" With several projects in one repository, only that of `{inside(take.eco)}/`." if take.eco and "in" in ECOSYSTEMS[take.eco] else ""
    tests = f"Was this the last test that `{say(take, 'check')}` runs? Take its row \"Test\" out of `AGENTS.md`, from the table \"Commands\".{which} A row that you worded yourself stays as you wrote it. {changed}"
    sections = [f"Take the lines that you added in step [[shared{number}]] out of `{item['file']}`, or delete the file if nothing else is in it. If you changed or deleted it, run `git add {item['file']}`." for number, item in enumerate(shared(take)) if item["add"].startswith("## ")]
    lines = {item["file"]: f"[[shared{number}]]" for number, item in enumerate(shared(take)) if item["replace"] and not item["under"]}
    back = [f"In `{item['file']}`, put this row in the place of the rows from step [[shared{number}]]. A row that you worded yourself stays as you wrote it: then only take out the rows from that step. If you changed it, run `git add {item['file']}`.\n\n```text\n{item['replace']}\n```" for number, item in enumerate(shared(take)) if item["replace"] and item["under"]]
    return [
        *([Do(f"git add {' '.join(lines)}", f"In {listing(list(lines), 'and')}, change back what you did in step{'s' if len(lines) > 1 else ''} {' and '.join(lines.values())}. Then run:")] if lines else []),
        *[Do(item["run"], item["say"], item.get("sees", ""), after=item.get("after", "")) for item in asked(*take.key, "undo")],
        *([named] if rows else []), *back, *sections, *([tests] if has(take, "tests") else []),
    ]


def added(patch: bytes, name: str) -> list[str]:
    """The lines of one file in a patch."""
    found = patch.decode(errors="replace").partition(f"diff --git a/{name} ")[2].partition("\ndiff --git ")[0]
    return [line[1:] for line in found.splitlines() if line.startswith("+") and not line.startswith("+++ ")]


def here(names: list[str], eco: str | None, folder: str = "") -> list[Take]:
    """Those of the named parts that exist for this ecosystem. A part for the whole repository stays at the top."""
    return [
        Take(part, eco if eco in ecosystems_of(part) else None, folder if PARTS[part]["place"] == "package" else "")
        for part in names if part in PARTS and {eco, None} & set(ecosystems_of(part))
    ]


FREE = f"No credit needed ([MIT-0]({{}}LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass]({RUNS})."
GIT = "- `git --version` shows a version number. Git keeps the history of your files."
START = "git status --short --untracked-files=all"
SAVED = f"- `{START}` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first{{}}, but never `.env`."
CHOSEN = "git status --short --untracked-files=no"  # without the loose files of the reader
IGNORED = "- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command."
REFUSED = "**If you see `error`, nothing was removed.** Each line such as `error: FILE_NAME: patch does not apply` names a file that you changed, renamed or deleted. Begin this section again, and write `--exclude=FILE_NAME` after `--index` for each of them, with the name as the error shows it. That file stays yours. If you do not want it, delete it and run `git add` with its name."
DEAD = "Does a page that stays link to one that is gone? Take that link out, and run `git add` with the name of the page that stays."
LINKED = "- `is beyond a symbolic link`: a folder of yours is a link to another place, and Git could overwrite files there. Do not go on. This needs a real folder with that name."
OUTSIDE = "- `'--index' outside a repository`: this is not the top folder of a Git repository."
STOPS = "Stop if one does not show what the page says."
ENDS = "If step [[look]] fails, leave out only this part. Stop if any other step does not show what the page says."
STOP = "**Stop if you see `error`, or no list.** See [If something goes wrong](#if-something-goes-wrong)."
CLONE = Do(f"git clone {SOURCE} {NEAR}", after=f"If it says `already exists`, write any name that is not taken yet, such as `{NEAR}-2`, here and in all later commands.")
TOP = Do("git rev-parse --show-prefix", "Open a terminal, the window where you type commands. Go to your project and run:", after="You see an empty line. If not, go to the folder above and repeat.")
PART = f"git -c alias.part='!sh {NEAR}/part.sh' part"  # the same line in PowerShell and in bash
ADD_ROW = "Put this row into the table \"Where new things go\" in AGENTS.md:"
ONLY_YOURS = "Write only the names that `add` printed with `add` and that `git status` shows: `add` prints this list before it writes. Is the list gone from your screen, or are you not sure whether you wrote in a file? Then leave that file alone. Any other file is yours."
LEAVE_OUT = "Take out of the command each name that `look` did not show with `add`, and each `README.md` in which you or anybody else wrote: Git would delete that file."
SHIPS = [  # where a README.md would be published, built in or refused
    "`public/` of [Vite](https://vite.dev/guide/assets) and [Next.js](https://nextjs.org/docs/app/api-reference/file-conventions/public-folder): the file gets an address on your website.",
    "`res/` of [Android](https://developer.android.com/guide/topics/resources/providing-resources): the app does not build. Its `assets/` folder is another thing: [its files go into the app](https://developer.android.com/studio/projects).",
    "A folder that `pubspec.yaml` of [Flutter](https://docs.flutter.dev/ui/assets/assets-and-images) lists: the files directly in it go into the app.",
    "[`Resources/`](https://docs.unity3d.com/Manual/LoadingResourcesatRuntime.html) and [`StreamingAssets/`](https://docs.unity3d.com/Manual/StreamingAssets.html) of Unity: their files go into the game.",
    "Resources of a [Swift package](https://developer.apple.com/documentation/xcode/bundling-resources-with-a-swift-package): several files named `README.md` can stop the build.",
]
EDITS = "- A later step may ask you to change a file by hand. Look first with `git ls-files -s NAME`, with the name of that file for `NAME`. It prints nothing for a file that is not saved in Git, and a line that begins with `120000` for a link to another place. Do not change such a file through this page."
PRIVATE = "If others may see that file, add it with `git add` and its name. If it stays private, take each link to it out of the other pages, and run `git add` with the names of those pages."
BLANKS = "Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing."


NO_STOP = "**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do."
NO_SCRIPT = f"- An error that names `part.sh`, without `stop:`: the folder from step [[clone]] is not at `{NEAR}`. Write its real place in the command."
SCRIPT = "The commands below run the script [`part.sh`]({}part.sh) from that folder. It uses Git and the tools that come with Git. You can read it first."


def note_of(word: str, folder: str = "") -> str:
    """The note that part.sh writes."""
    return f".parts/{word.replace('/', '.')}.{folder.replace('/', '.') or 'top'}.toml"


def looked(takes: Iterable[Take], patches: Patches) -> tuple[str, ...]:
    """What part.sh prints for these parts in a new project."""
    lines = []
    for take in takes:
        free = PARTS[take.part].get("free")
        rows = free_rows(take.part, free["path"]) if free and free.get("row") else []  # printed for an AGENTS.md that lacks them
        lines += [f"{take.word} at {free['path'] if free else take.folder or 'the top folder'}", *[f"  add {at(take.folder, name)}" for name in own_files(patches[take.key])], *([ADD_ROW, *rows] if rows else [])]
    return tuple(lines)


def stopped(names: list[str], note: str) -> list[str | Do]:
    return [
        "- Did you or your computer stop `add` in the middle? Files may be there with no note. This shows them, with `A` or `??`:",
        Do(START, indent=True),
        f"  Choose them and take them out. {ONLY_YOURS} If it shows the note, `{note}` (with another path, its name holds your path), add that name to both commands too. Then begin again at step [[look]].",
        Do(f"git add {' '.join(names)}", indent=True),
        Do(f"git rm -f {' '.join(names)}", indent=True),
    ]


def without_a_path(name: str, names: list[str], filled: list[str], several: str = "") -> list[str | Do]:
    """Take out with Git what an older page added, whose note is `.parts/<name>.toml`."""
    gone = Do(f"git rm {' '.join([*names, f'.parts/{name}.toml'])}", "")
    if not names:  # an empty list would show the log of every file
        return [f"{several}{''.join(f'`{file}` may hold your own words, so keep it. ' for file in filled)}Only the note goes. **No `.parts/{name}.toml`?** Then skip the command.", gone]
    return [
        Do(f"git --no-pager log --oneline --name-only -- {' '.join(names)}", f"{several}In the top folder of your project, first look whether anybody changed one of them. This only reads:",
           after="A name that you see more than once was changed by somebody. A name that you do not see is not saved, or not there."),
        "Take out of the next command each such name, and each file in which you or anybody else wrote: Git would delete that file. The note stays in the command."
        + "".join(f" `{file}` may hold your own words, so it is not in the command." for file in filled),
        f"**No `.parts/{name}.toml`?** Older pages told some readers to leave it out. Then leave it out of the command, and also each file that you had before you took these: it is yours. No name left? Then skip the command.",
        gone,
    ]


def only_this(take: Take) -> Section:
    """One file instead of the collection. Not in a pipe: a download that breaks off could then place a part of the files."""
    file = single(*take.key)
    return Section("only", "Only this part?", [
        Do(f"mkdir {file.rpartition('/')[0]}", "Skip step [[clone]]. Make a new folder:", after="**Stop if you see an error:** the name is taken. Write another one, here and in all later commands."),
        Do(f"curl -fsSL -o {file} {RAW}/{patch_name(*take.key)}", "Download one file into it. On Windows, write `curl.exe` instead of `curl`:", silent=True,
           after=f"**Stop if you see an error:** the file may be cut off. Delete that new folder and begin this section again.\n\nIn all later commands, write `{file}` instead of `{take.near}`. Keep the file: you need it to remove this part."),
    ], step=False)


def aimed(line: str, folder: str) -> str:
    """The command for a project in a folder, as its page says."""
    return line.replace(" apply ", f" apply --directory={folder} ", 1)


def part_sections(takes: list[Take], patches: Patches, script: bool | None = None) -> list[Section]:
    """How to add one part to a project, or several at once."""
    one = takes[0] if len(takes) == 1 else None
    moved = one and (one.key in MOVED_PAGES if script is None else script)  # False: as older pages added it, for the trials
    placing = tuple(take for take in takes if patches[take.key])  # the others only ask for a change to a file of the reader
    near = " ".join(take.near for take in placing)
    own = [name for take in takes for name in own_files(patches[take.key])]
    alone = one and PARTS[one.part]["place"] == "package" and "together" not in ECOSYSTEMS.get(one.eco, {})
    parted = one and len(own) > 1 and not PARTS[one.part].get("whole")  # it makes sense to take only some of its files
    changes: list[dict] = []
    for item in [item for take in takes for item in shared(take)]:
        same = next((other for other in changes if not one and item["under"] and (other["file"], other["under"]) == (item["file"], item["under"])), None)
        if same:  # one step for all rows of a table
            same["add"] += "\n" + item["add"]
        else:
            changes.append(item)
    blank = [name for take in takes for name in blanks(patches[take.key])]
    fits = []
    for take in [take for take in takes if say(take, "fit")]:
        name = next(name for name in own_files(patches[take.key]) if name.endswith(say(take, "fit_file")))
        fits.append(Edit(name, f"In `{name}`, {say(take, 'fit')}"))
    changed = list(dict.fromkeys([*[item.file for item in fits], *blank]))
    needs = [f"- {'' if one else f'For {take}: '}{say(take, 'needs')}" for take in takes if say(take, "needs")]
    finish = [step for take in takes for step in steps_of(take, alone=True)]
    tools = [name for take in takes if "<<test_tool_ready>>" in PARTS[take.part].get("needs", "") for name in manifests(take.eco)]
    place = ""
    for step in finish:
        place = "" if step.run == "cd .." else step.run[3:] + "/" if step.run.startswith("cd ") else place
        tools += [f"{place}package.json", f"{place}package-lock.json"] if step.run.startswith("npm install --save-dev ") else []
    touched = list(dict.fromkeys([*[item["file"] for item in changes], *tools]))  # files of the reader that this page changes
    found = [
        Section("before", "Before you start", [
            GIT, *[f"- {say(take, 'first')}" for take in takes if say(take, "first")], SAVED.format(f", and {listing(touched, 'and')} if {'it has' if len(touched) == 1 else 'they have'} `??`" if touched else ""), *needs,
            *(["- Several projects in one repository? See [how the commands change](#several-projects-in-one-repository)."] if alone else []),
        ], step=False),
        Section("top", "Go to the top folder of your project", [TOP]),
        *([
            Section("clone", "Download the parts next to your project", [*(["Do you want only this part? Skip this step, and [download one file](#only-this-part)."] if one else []), CLONE]),
            *([only_this(one)] if one else []),
            Section("look", "See what will be added", [
                Do(f"{FITS} {near}", "This looks whether the files fit, and changes nothing:", silent=True, takes=placing),
                Do(f"{LOOK} {near}", "This shows them, and changes nothing:", prints=preview(takes, patches), takes=placing),
                *([] if one else ["No part is required. To leave one out, delete its name in both commands and in step [[add]], and skip what is for it below. Skip a command that then has nothing left to do: `git apply` without a name, or `git add` of a file that you do not have."]),
                STOP,
            ]),
            Section("add", "Add the files", [Do(f"{APPLY} {near}", silent=True, takes=placing)]),
        ] if placing else []),
    ]
    edits: list[str | Do | Edit | Ask] = []  # changes to a file that another part of the set brings
    for number, item in enumerate(changes):
        if item["replace"] and item["under"]:
            edit = Edit(item["file"], f"In `{item['file']}`, {replaced(item, one.folder if one else '')}", item["add"], item["under"], replace=item["replace"], after=f"A row that you worded yourself stays as you wrote it: add these below it. No such row? Say the same in your own words. {item['note'] + ' ' if 'note' in item else ''}No `{item['file']}`? Skip this step.")
        elif item["replace"]:
            edit = Edit(item["file"], f"In `{item['file']}`, look for the line `{item['replace'].strip()}`. Put this in its place:", item["add"], replace=item["replace"], after="Does your line hold more? Keep that, and add only what is new here.")
        elif item["under"]:
            rows = "the rows for the parts that you took" if not one and chr(10) in item["add"] else ("these rows" if chr(10) in item["add"] else "this row")
            edit = Edit(item["file"], f"In `{item['file']}`, add {rows} at the end of the table under \"{item['under']}\":", item["add"], item["under"], after=f"{item['note'] + ' ' if 'note' in item else ''}No such table? Say the same in your own words." + ("" if item["file"] in changed else f" No `{item['file']}`? Skip this step."))
        else:
            edit = Edit(item["file"], f"Add this at the end of `{item['file']}`, or create the file:", item["add"], after=item.get("after", "").strip())
        if item["file"] in changed:
            edits.append(edit)
            continue
        found.append(Section(f"shared{number}", f"{'Change a line in' if item['replace'] else 'Add to'} `{item['file']}`", [edit, Do(f"git add {item['file']}", "Then run:")]))
    if changed:  # what the reader changes after "git apply --index" has to be chosen again
        both = [name for name in changed if name in touched]
        title = "Fill in the blanks" if blank else "Make it fit your project"
        found.append(Section("blanks", f"Add to {listing(both, 'and')}, and {title[0].lower()}{title[1:]}" if both else title, [
            *edits, *fits,
            *([Do(f"git grep FILL_ME_IN -- {' '.join(blank)}", "This shows where your own words belong:", after=BLANKS)] if blank else []),
            Do(f"git add {' '.join(changed)}", "Then choose your changes, without a file that you left out:" if parted or not one else "Then choose your changes for the next commit:"),
        ]))
    if finish:
        found.append(Section("finish", "Install what it needs", list(finish)))
    if not placing:
        [name] = dict.fromkeys(item["file"] for item in changes)
        return [*found, Section("check", "Check the result", [
            Do(CHOSEN, files=(name,), after=f"You see `A`, for added, or `M`, for changed, before `{name}`."), "Commit only this file.",
        ]), Section("wrong", "If something goes wrong", [f"{IGNORED.partition(' Drop')[0]} The section then stays on your computer, and nobody else gets it."], step=False), Section("remove", "Remove it again", [
            *undo_of(takes[0]), Do(CHOSEN, "Then:", after=f"You see `M` before `{name}`, or `D`, for deleted. Then commit."),
        ], step=False)]
    always, perhaps = [item["file"] for item in changes if not item["under"]], [item["file"] for item in changes if item["under"]]
    also = (" and before the note" if moved else "") + (f", and `A` or `M` before {listing(list(dict.fromkeys(always + perhaps)), 'and')} if you changed it" if changes else "") + (". The files from step [[finish]] are in the list too" if finish else "")
    found.append(Section("check", "Check the result", [
        Do(CHOSEN, files=tuple(always), after=f"You see a single `A`, for added, before each file from step [[look]]{also}."),
        *[Do(say(take, "check"), "Then run:", sees=say(take, "sees"), after="" if say(take, "sees") else "It ends without an error.", last=ends_with_it(take.eco) if has(take, "tests") else "") for take in takes if say(take, "check")],
        "Commit only these files.",
    ]))
    if moved:
        return [*[section for section in found if section.key in ("before", "top")], *moved_sections(one, patches, found)]
    taken = "- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. "
    if one:
        trouble = [taken + (say(one, "exists") or f"Compare it with [the new one](../../{patch_name(*one.key)}) and copy what you miss.")]
        if parted:
            trouble += [
                "  To take the other files of this part, leave out that file and the note in `.parts/`. First look again, for example:",
                *[Do(f"{line} --exclude={own[0]} --exclude=.parts/{one.part}.toml {near}", after=after, takes=tuple(takes), indent=True) for line, after in (
                    (FITS, "This prints nothing. Then:"), (LOOK, "You see only the other files. Stop if you see `error`. Then add them:"), (APPLY, ""))],
            ]
    else:
        rows = "".join(f" Leave out its row for `{name}` too, if it has one." for name in dict.fromkeys(item["file"] for item in changes if item["under"]))
        trouble = [taken + f"Leave out the part that brings it: delete its name in steps [[look]] and [[add]]{', and its file in step [[blanks]]' if set(changed) - set(touched) else ''}, and begin again at step [[look]].{rows} Then open its page from the list above." + "".join(f" Step [[blanks]] is for your own `{name}` too." for name in changed if name in touched)]
    trouble += [*(["- `No valid patches in input`: the downloaded file is not a part. Delete its new folder and [download it again](#only-this-part)."] if one else []), LINKED, OUTSIDE, *([" ".join([IGNORED, *filter(None, [one and say(one, "ignored")])])] if changes or one and len(own) > 1 and changed else []), "- `error` only in step [[add]]: files from step [[look]] may be there already. Remove the cause, move those files out of your project and begin again at step [[look]]."]
    found.append(Section("wrong", "If something goes wrong", trouble, step=False))
    if not one:
        return [*found, Section("remove", "Remove it again", ["Remove one part at a time. The page of each part, in the list above, says how."], step=False)]
    gone = "".join(f" {words}" for words in (say(one, "gone"), DEAD if linked(patches[one.key]) else "") if words)
    undo = undo_of(one)
    out = [name for step in undo if isinstance(step, Do) and step.run.startswith("git rm ") for name in step.run.split(" ")[2:]]
    # The page made the reader change these files. Git would not take them out, nor any other file with them.
    used = [name for name in own if Path(name).name in PARTS[one.part].get("stay", [])]  # the reader's code may need them
    kept = "".join(f" --exclude={name}" for name in [*changed, *used])
    stay = [name for name in changed if name not in out]
    stays = f" {listing(stay, 'and')} may hold your own words, so {'it stays' if len(stay) == 1 else 'they stay'}. If you do not need {'it' if len(stay) == 1 else 'them'}, delete {'it' if len(stay) == 1 else 'them'} and run `git add {' '.join(stay)}`." if stay else ""
    stays += f" {listing(used, 'and')} stay. An empty one does no harm." if used else ""
    also = ", and `M` before those that you changed" if undo else ""
    found.append(Section("remove", "Remove it again", [
        *([say(one, "needed")] if say(one, "needed") else []),
        Do(f"{APPLY} --reverse{kept} {near}", "In the top folder of your project, [check for saved work](#before-you-start). You need the unchanged folder from step [[clone]], or the `.patch` file that you kept.", silent=True, after="If you left out a file, write the same `--exclude` words after `--index`." if parted else "", takes=tuple(takes)),
        REFUSED,
        *undo,
        Do(CHOSEN, "Check the result:" if any(isinstance(step, Do) for step in undo) else "Then:" if undo else "", after=f"You see `D`, for deleted, before each file that you removed{also}.{stays}{gone} Then commit."),
    ], step=False))
    if alone:
        path = inside(one.eco)
        found.append(Section("many", "Several projects in one repository", [
            f"Is your project in a folder such as `{path}`?",
            f"- **Commands that begin with `git`:** run them in the top folder, and `mkdir` and `curl` too. Write `--directory={path}` after `apply`, and `{path}/` before each file of your project, but not before the `.patch` file{' or `AGENTS.md`' if path != 'packages/ui' else ', nor before a file in the top folder, such as the lock file of a workspace'}."
            + (f" The last command then prints `{path}/{say(one, 'sees')}`." if say(one, "check").startswith("git ") else ""),
            *([f"- **Rows for `AGENTS.md`:** write `{path}/` before each file or folder in them."] if [item for item in shared(one) if item["under"]] and path != "packages/ui" else []),
            *([f"- **Other commands**, such as `{say(one, 'check')}`: run them in `{path}`."] if say(one, "check") and not say(one, "check").startswith("git ") else []),
            *([f"- **An `AGENTS.md` in the top folder:** if its row \"Test\" is for all projects, take it and \"Test one member\" out only with the last test of all, not of `{path}`. Run `git add` for each `AGENTS.md` that you changed."] if has(one, "tests") and path == "packages/ui" else []),
            "For example, the first command of step [[look]] when you leave out a file:" if len(own) > 1 else "For example:",
            Do(aimed(FITS if len(own) > 1 else APPLY, path) + " " + (f"--exclude={path}/{own[0]} --exclude={path}/.parts/{one.part}.toml " if len(own) > 1 else "") + near, takes=tuple(takes)),
        ], step=False))
    return found


def moved_sections(take: Take, patches: Patches, old: list[Section]) -> list[Section]:
    """The page of one part with fixed places, with part.sh. The steps about the reader's own files stay as they are in `old`."""
    word, own, note = take.word, own_files(patches[take.key]), note_of(take.word)
    filled = blanks(patches[take.key])
    package = PARTS[take.part]["place"] == "package" and "together" not in ECOSYSTEMS.get(take.eco, {})
    seen = looked([take], patches)
    exists = f" {say(take, 'exists')}" if say(take, "exists") else ""
    undo = undo_of(take)
    after = [section for section in old if section.key not in ("before", "top", "clone", "only", "look", "add", "wrong", "remove")]
    found = [
        Section("clone", "Download the parts next to your project", [CLONE, SCRIPT.format("../../")]),
        Section("look", "See what will be added", [
            Do(f"{PART} look {word}", "This changes nothing:", prints=(*seen, "Nothing was changed.")),
            f"- `keep`: you have a file of that name, and it stays as it is.{exists}",
            "**Does it end with `Nothing to add.`?** Then you have each of these files. No note is written: skip all other steps.",
            NO_STOP,
        ]),
        Section("add", "Add the files", [Do(f"{PART} add {word}", "Do not commit yet: step [[check]] comes first.", prints=(*seen, f"Added. The note is {note}.", "Now run `git commit`."))]),
        *after,
    ]
    found[-1].items.pop()  # "Commit only these files."
    found[-1].items.append(Do(f'git commit -m "Add the files of {take.part}"', "Save them in Git:"))
    found.append(Section("wrong", "If something goes wrong", ["- A line that begins with `stop:` says what to do.", NO_SCRIPT, *stopped(own, note)], step=False))
    used = [name for name in own if Path(name).name in PARTS[take.part].get("stay", [])]
    if used:
        raise Wrong(f"parts/{take.part}: `remove` of part.sh takes out all unchanged files, and {used} must stay")
    gone = "".join(f" {words}" for words in (say(take, "gone"), DEAD if linked(patches[take.key]) else "") if words)
    found.append(Section("remove", "Remove it again", [
        *([say(take, "needed")] if say(take, "needed") else []),
        f"[Check for saved work](#before-you-start). You need the folder from step [[clone]]. Has it gone? Do that step again. Is your note `.parts/{take.part}.toml`, without a path, or is there no note at all? Then see [Added it without a path?](#added-it-without-a-path).",
        Do(f"{PART} remove {word}", "In the top folder of your project:", prints=(*[f"kept, because you changed it or took it out of Git: {name}" for name in filled], *[f"removed: {name}" for name in own if name not in filled])),
        "A line with `kept` names a file that you changed. It stays yours. If you do not need it, delete it and run `git add` with its name. A line with `gone already` names a file that is not there any more.",
        *undo,
        Do(CHOSEN, "Check the result:", after=f"You see `D`, for deleted, before each file that was removed and before the note{', and `M` before those that you changed' if undo else ''}.{gone}"),
        Do(f'git commit -m "Remove the files of {take.part}"', "Then:"),
    ], step=False))
    inside_folder = f" Are they inside a folder of your project, such as `{inside(take.eco)}/`? Then write `{inside(take.eco)}/` before each name in the commands below." if package else ""
    found.append(Section("older", "Added it without a path?", [
        f"Older pages of this collection, and its pages for a whole project, added these files with `git apply`. Then your note is `.parts/{take.part}.toml`, without a path, and `part remove` does not read it. Take the files out with Git, after you [check for saved work](#before-you-start).{inside_folder}",
        *without_a_path(take.part, [name for name in own if name not in filled], filled),
        *undo,
        Do(f'git commit -m "Remove the files of {take.part}"', "Then:"),
    ], step=False))
    if package:
        path = inside(take.eco)
        found.append(Section("many", "Several projects in one repository", [
            f"Is your project in a folder such as `{path}`? Write `={path}` right behind `{word}`, in `look`, `add` and `remove`:",
            Do(f"{PART} look {word}={path}"),
            f"- **Commands that begin with `git`:** run them in the top folder, and write `{path}/` before each file of your project{' but `AGENTS.md`' if path != 'packages/ui' else ', but not before a file in the top folder, such as the lock file of a workspace'}.",
            f"- **The note** is then `{note_of(word, path)}`.",
            *([f"- **Other commands**, such as `{say(take, 'check')}`: run them in `{path}`."] if say(take, "check") and not say(take, "check").startswith("git ") else []),
            *([f"- **An `AGENTS.md` in the top folder:** if its row \"Test\" is for all projects, take it and \"Test one member\" out only with the last test of all, not of `{path}`. Run `git add` for each `AGENTS.md` that you changed."] if has(take, "tests") and path == "packages/ui" else []),
        ], step=False))
    return found


def linked(patch: bytes) -> bool:
    """Whether a page of this part links to another file of it."""
    own = own_files(patch)
    return any(os.path.normpath(Path(name).parent / link).replace(os.sep, "/") in own for name in own if name.endswith(".md") for link in re.findall(r"\]\(([^)#\s:]+)(?:#[^)]*)?\)", "\n".join(added(patch, name))))


def blanks(patch: bytes) -> list[str]:
    """The files of a patch in which the reader fills in words."""
    return [name for name in own_files(patch) if b"FILL_ME_IN" in re.split(rb"(?m)^diff --git ", patch.split(f"diff --git a/{name} ".encode(), 1)[1])[0]]


def one_of(part: str, others: Iterable[str], up: str) -> list[str]:
    """Parts that do the same in different ways, such as ways to arrange the code: for whom each one is."""
    same = [other for other in others if PARTS[other].get("one_of") == PARTS[part].get("one_of", part)]
    lines = [f"- {f'`{other}`' if other == part and up == '../../' else f'[`{other}`]({up}parts/{other}/README.md)'} is for {PARTS[other]['suits']}." for other in same]
    return ["**These are different ways to arrange the same code. Take one of them, or none:**", "", *lines, ""] if len(same) > 1 else []


def older_notes(part: str) -> dict[str, str]:
    """The notes without a path that a reader may have, by their names, each with the folder where its files are."""
    free = PARTS[part]["free"]
    return free.get("older", {part: free["was"]} if "was" in free else {})


def older_rows_step(part: str, name: str) -> list[Edit]:
    """Take out the rows that came with the older part, and no other: a row of another part may name the same file."""
    rows = old_rows(part, name)
    several = len(rows) > 1
    return [Edit("AGENTS.md", f"Take out of `AGENTS.md` only the {'rows' if several else 'row'} that came with `{name}`, if {'they are' if several else 'it is'} there, and no other:",
                 "\n".join(rows), drop=tuple(rows), after="If you changed it, run `git add AGENTS.md`.")] if rows else []


def older_section(part: str) -> Section:
    """For a reader whose note has no path: older pages and the pages in kinds/ and sets/ put the files at one place."""
    found = older_notes(part)
    inside_folder = f" Are they inside a folder of your project, such as `{inside(None)}/`? Then write `{inside(None)}/` before each name in the commands below." if PARTS[part]["place"] == "package" else ""
    notes = " or ".join(f"`.parts/{name}.toml`" for name in found)
    items: list[str | Do] = [
        f"Older pages of this collection{', and its pages for a whole project,' if kept(part) else ''} put the files at one fixed place. Then your note is {notes}, without a path, and `part remove` does not read it. Take the files out with Git, after you [check for saved work](#before-you-start).{inside_folder}"]
    for name, was in found.items():
        files = {at(was, file): path for file, (path, _) in sources(part).items()}
        filled = [file for file, path in files.items() if b"FILL_ME_IN" in path.read_bytes()]
        names = [file for file in files if file not in filled]
        several = f"**The note `.parts/{name}.toml`, with the files in `{was}/`.** " if len(found) > 1 else ""
        items += [
            *without_a_path(name, names, filled, several),
            *older_rows_step(part, name),
            DEAD,
            Do(f'git commit -m "Remove the files of {name}"', "Then:"),
        ]
    return Section("older", "Added it without a path?", items, step=False)


def old_rows(part: str, name: str) -> list[str]:
    """The rows for AGENTS.md that an older page gave a reader, whose note has this name."""
    rows = PARTS[part]["free"].get("older_rows", {}).get(name)
    shared_ = [line for item in PARTS[part].get("shared", []) for line in item["add"].splitlines()]
    return rows.splitlines() if rows else shared_ or free_rows(part, PARTS[part]["free"]["was"])


def free_sections(part: str, path: str = "") -> list[Section]:
    """How to add a part at a path that the reader chooses. The page prints the usual path; the trials try others too."""
    free = PARTS[part]["free"]
    path = path or free["path"]
    own = list(sources(part))
    names = [at(path, name) for name in own]
    rows, note = free_rows(part, path), f".parts/{part}.{'top' if path == '.' else path.replace('/', '.')}.toml"
    content = free.get("readme")  # its README.md is what the reader wants, not only words about a folder
    filled = [at(path, name) for name, (file, _) in sources(part).items() if b"FILL_ME_IN" in file.read_bytes()]
    these = "these rows" if len(rows) > 1 else "this row"
    asked_row = [ADD_ROW.replace("this row", these), *rows] if rows else []
    seen = (f"{part} at {path}", *[f"  add {name}" for name in names], *asked_row)
    readmes = [] if content else [name for name in names if name.rpartition("/")[2] == "README.md"]
    folders = "a folder" if len(readmes) == 1 else "each of these folders"
    script = "You need the folder from step [[clone]]. Has it gone? Do that step again."
    needs = [f"- {say(Take(part, None), 'needs')}"] if say(Take(part, None), "needs") else []
    godot = [Section("godot", "Only with Godot", [
        f"Make an empty file named `.gdignore` in `{path}/`, with your editor, if there is none yet. Without it, Godot [tries to import](https://docs.godotengine.org/en/stable/tutorials/best_practices/project_organization.html#ignoring-specific-folders) the files there. On Windows, the name may need a dot at the end too while you make it: `.gdignore.`",
        Do(f"git add {path}/.gdignore", "Then run:", silent=True),
    ])] if free.get("godot") else []
    ignored = [Do(f"git rm {path}/.gdignore", "Did you make `.gdignore`? It is yours, so `remove` leaves it. To take it out too, run:")] if free.get("godot") else []
    either = "`.` is the top folder itself." if free.get("top") else ""
    taken = [
        "- `keep`: you have a file of that name." + (f" {free['keep']}" if "keep" in free else ""),
        *([] if content else ["- `leave out`: our `README.md`, because the folder holds other files already."]),
        *(["- `You have ... already`: you may keep these files in another folder. Then write that path instead."] if free["also"] else []),
    ]
    nothing = ((f" If you want the {'rows' if len(rows) > 1 else 'row'} that it printed, put {'them' if len(rows) > 1 else 'it'} into `AGENTS.md` as in step [[row]]." if rows else "")
               + (" A link to a file of yours that Git does not hold leads nowhere for other people. " + PRIVATE if content else "")
               + (" With Godot, do step [[godot]] too." if free.get("godot") else "") + (" Then run `git add` with the name of each file that you changed, commit, and skip all other steps." if rows else " You are done: skip all other steps."))
    return [
        Section("before", "Before you start", [GIT, SAVED.format(", and `AGENTS.md` if it has `??`" if rows else ""), EDITS, *needs], step=False),
        Section("top", "Go to the top folder of your project", [TOP]),
        Section("clone", "Download the parts next to your project", [
            CLONE, SCRIPT.format("../../"),
        ]),
        Section("path", "Choose the path", [
            f"**Do you have a folder for this already? Then use its path below, in each command.** If not, take `{free['path']}`{', the top folder' if free['path'] == '.' else ''}. Other paths:",
            *[f"- `{other}`: {when}." for other, when in free["others"]],
            " ".join(filter(None, [either if free["path"] == "." else "", "A path begins at the top folder of your project. It has only the letters a to z, digits and `. _ - /`."])),
            *free.get("notes", []),
            *(["**Not in these places, while the `README.md` files are there:**", *[f"- {line}" for line in SHIPS]] if free.get("ships") else []),
        ]),
        Section("look", "See what will be added", [
            Do(f"{PART} look {part}={path}", "This changes nothing:", prints=(*seen, "Nothing was changed.")),
            "Do you have files there already? Then some lines differ, and all your files stay as they are:",
            "\n".join(taken),
            f"**Does it end with `Nothing to add.`?** Then no note is written.{nothing}",
            NO_STOP,
        ]),
        Section("add", "Add the files", [
            Do(f"{PART} add {part}={path}", f"Do not commit yet: the {'rows' if len(rows) > 1 else 'row'} for `AGENTS.md` {'come' if len(rows) > 1 else 'comes'} first." if rows else "", prints=(*seen, f"Added. The note is {note}.", "Now run `git commit`.")),
        ]),
        *([Section("row", f"Add {'rows' if len(rows) > 1 else 'a row'} to `AGENTS.md`", [
            "Must you leave `AGENTS.md` as it is ([Before you start](#before-you-start))? Then skip this step and the command `part check`.",
            Edit("AGENTS.md", f"`add` printed {'rows' if len(rows) > 1 else 'a row'}. Add {'them' if len(rows) > 1 else 'it'} at the end of the table under \"Where new things go\" in `AGENTS.md`:", "\n".join(rows), "Where new things go",
                 after=f"Did `add` print something else, for another path or fewer rows? Then copy what it printed. No such table? Say the same in your own words. No `AGENTS.md`? Skip this step and the command `part check`. Did `add` print no row? Then `AGENTS.md` holds its paths already: go on to the next step."),
            Do("git add AGENTS.md", "Then run:", silent=True),
        ])] if rows else []),
        *godot,
        *([Section("blanks", "Fill in the blanks", [
            Do(f"git grep FILL_ME_IN -- {' '.join(filled)}", "This shows where your own words belong:", after=f"{BLANKS} Did `add` keep a file of yours in its place? Then skip this command. If you changed that file, run the next one, and if not, skip it too."),
            Do(f"git add {' '.join(filled)}", "Then run:", silent=True),
        ])] if filled else []),
        Section("check", "Check and save", [
            *(["A file of yours that `add` kept and that Git does not hold is still only on this computer, also if a page of this part links to it. " + PRIVATE] if content else []),
            *([Do(f"{PART} check", "This looks in `AGENTS.md` for each path of what you added this way, as its row writes it, between backticks: your own words may differ, the path may not.", prints=(f"AGENTS.md contains the paths of {part} at {'the top folder' if path == '.' else path}.",), after="Did you add several parts this way? Then you see a line for each that has a row for `AGENTS.md`.")] if rows else []),
            Do(CHOSEN, after=f"You see `A`, for added, before each file that `add` named{', before `.gdignore` if you made it,' if free.get('godot') else ''} and before the note{', and `A` or `M` before `AGENTS.md` if you changed it' if rows else ''}{', and `M` before a file of yours that you changed' if filled else ''}."),
            Do(f'git commit -m "Add the files of {part}"', "Save them in Git:"),
        ]),
        *([Section("readmes", "Take the README files out again" if len(readmes) > 1 else "Take the README file out again", [
            f"You may not want {'them' if len(readmes) > 1 else 'it'}. Do this only once {folders} holds a file of yours that is saved in Git (committed): Git keeps no empty folder, so without one, other people would not get it." + (" You may do this for some of the folders only: take the other names out of the command." if len(readmes) > 1 else ""),
            Do(f"git --no-pager log --oneline --name-only -- {' '.join(readmes)}", "First look whether anybody changed one of them. This only reads:",
               after="In the usual case you see one line that begins with letters and digits, for the commit (a saved step) that added the folders, and below it each name once. A name that you see more than once was changed by somebody. A name that you do not see is not saved, or not there. Leave both out of the next command. No name left? Then skip the next two commands."),
            LEAVE_OUT,
            Do(f"git rm {' '.join(readmes)}", ""),
            Do('git commit -m "Take out the README files"', "Then:"),
            f"Took {'them all' if len(readmes) > 1 else 'it'} out? Then " + (f"`part remove` finds no file and says `None of its files is at ...`. To remove the note too, run `git rm {note}` and commit. With another path, take the name of the note that `add` printed." if len(readmes) == len(names) else "the note still lists them, and `part remove` says `gone already` for them."),
        ], step=False)] if readmes else []),
        Section("wrong", "If something goes wrong", [
            "- A line that begins with `stop:` says what to do.",
            NO_SCRIPT,
            *stopped(names, note),
        ], step=False),
        Section("remove", "Remove it again", [
            f"[Check for saved work](#before-you-start). {script}" + (f" Is your note {' or '.join(f'`.parts/{name}.toml`' for name in older_notes(part))}, without a path, or is there no note at all? Then see [Added it without a path?](#added-it-without-a-path)." if older_notes(part) else ""),
            Do(f"{PART} remove {part}={path}", "In the top folder of your project:", prints=(*[f"kept, because you changed it or took it out of Git: {name}" for name in filled], *[f"removed: {name}" for name in names if name not in filled],
                                                                                      *(["AGENTS.md still names it. If you added a row for it, take that row out yourself."] if rows else []))),
            "A line with `kept` names a file that you changed. It stays yours. A line with `gone already` names a file that is not there any more." + "".join(f" You filled in `{name}`, so it stays. If you do not need it, delete it and run `git add {name}`." for name in filled),
            "Did you rename the folder? Then `remove` stops: give the folder its old name back, and run the command again.",
            *ignored,
            *([Edit("AGENTS.md", f"Take out of `AGENTS.md` only the {'rows' if len(rows) > 1 else 'row'} that you added in step [[row]], and no other. Did you add none? Then change nothing. At the usual path, {'they are' if len(rows) > 1 else 'it is'}:", "\n".join(rows), drop=tuple(rows)),
               Do("git add AGENTS.md", "If you changed it, run:", silent=True)] if rows else []),
            DEAD,
            Do(CHOSEN, "Check the result:", after=f"You see `D`, for deleted, before each file that was removed{', before `.gdignore` if you took it out,' if free.get('godot') else ''} and before the note, and `M` before each file that you changed{' here' if rows else ''}."),
            Do(f'git commit -m "Remove the files of {part}"', "Then:"),
        ], step=False),
        *([older_section(part)] if older_notes(part) else []),
    ]


def free_page(part: str) -> bytes:
    """The page of a part whose path the reader chooses."""
    data = PARTS[part]
    shown = tree({at(data["free"]["path"], name): "" for name in sources(part)})
    where = "In the top folder" if data["free"]["path"] == "." else "At the usual path"
    top = [
        MADE.format("part.toml"), f"# Add `{part}` to your project", "", data["free"].get("what", data["what"]), "",
        f"{where} you get this. [Read the files first](../../{folder_patch(part)}): lines with `+` land in your project.", "",
        *text(*shown),
        "You choose the path, and you add only what you do not have: a file of yours is never overwritten.", "",
        "No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell and bash.", "",
        "**Coding agents:** run these commands as they are, with the path that the user chose. Stop at a line that begins with `stop:` or `error`. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.", "",
    ]
    return render(top, free_sections(part), [f"Files in `.parts/` are notes of what you took. {FREE.format('../../')}", ""])


def part_page(title: str, what: str, takes: list[Take], patches: Patches) -> bytes:
    one = len(takes) == 1
    up = "../../" if one else "../"
    adds = f"It adds {brings(takes[0], patches)}. "
    moved = one and takes[0].key in MOVED_PAGES
    if own_files(patches[takes[0].key]):
        adds += f"[Read the files first]({up}{folder_patch(*takes[0].key) if moved else patch_name(*takes[0].key)}): lines with `+` land in your project."
    else:
        adds += "You put it there yourself, in step [[shared0]]."
    top = [
        MADE.format("part.toml" if one else "the file in sets/ that ends in .toml"), f"# {title}", "", what, "",
        *(one_of(takes[0].part, [part for part in PARTS if takes[0].eco in ecosystems_of(part)], up) if one else []),
        *([adds] if one else
          ["It adds these parts:", "", *[f"- [`{take.part}`]({up}{page_name(*take.key)}): {brings(take, patches)}" for take in takes]]), "",
        f"No project yet? [Start a new one]({up}README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.", "",
        f"**Coding agents:** run these commands as they are. {ENDS if one and patches[takes[0].key] else STOPS} Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.", "",
    ]
    note = [f"`{note_of(takes[0].word) if moved else f'.parts/{takes[0].part}.toml'}` is a note of what you took."] if one and patches[takes[0].key] else []
    root = ["Several projects in one repository? Add this part once, at the top."] if one and PARTS[takes[0].part]["place"] == "root" else []
    return render(top, part_sections(takes, patches), [" ".join([*root, *note, FREE.format(up)]), ""])


def choice_page(title: str, what: str, pages: dict[str, str], up: str, more: list[str] = []) -> bytes:
    """The way to the page for one ecosystem."""
    lines = [MADE.format("the .toml file"), f"# {title}", "", what, "", *more, "Choose what you use:", "", *[f"- [{ECOSYSTEMS[eco]['name']}]({page})" for eco, page in pages.items()], ""]
    return "\n".join([*lines, FREE.format(up), ""]).encode()


class Component(NamedTuple):
    """One program of a project, in its own folder or, if there is only one, at the top."""
    eco: str
    start: str  # the table in ecosystems/<eco>.toml that says how it starts, or nothing for the project as a whole
    folder: str
    ticked: list[Take]
    listed: list[Take]
    after: list[Take] = []  # listed too, but the reader adds them after the first commit, each from its own page


def pages_of(kind: str) -> dict[str, list[Component]]:
    """The pages of a kind: one per ecosystem, or a single one if the kind names its components."""
    data = KINDS[kind]

    def program(one: dict, eco: str, start: str, folder: str = "") -> Component:
        writes = set(ECOSYSTEMS[eco][start].get("writes", [])) if start else set()  # a part that brings nothing more is not on the page
        ticked, *others = ([take for take in here(one.get(key, []), eco or None, folder) if not (files := set(at_old_place(*take.key))) or not files <= writes] for key in ("ticked", "listed", "after"))
        return Component(eco, start, folder, ticked, *others)

    if "components" not in data:
        return {f"{kind}-{eco}": [program(data, eco, kind)] for eco in ECOSYSTEMS if kind in ECOSYSTEMS[eco]}
    return {kind: [program(data, data.get("ecosystem", ""), data.get("start", "")), *[program(one, one["ecosystem"], one["start"], one["folder"]) for one in data["components"]]]}


def pages_of_all() -> dict[str, list[Component]]:
    return {name: components for kind in KINDS for name, components in pages_of(kind).items()}


def offered(components: list[Component]) -> list[Take]:
    """The parts that the commands of the page can add."""
    return [take for part in components for take in [*part.ticked, *part.listed]]


def added_after(components: list[Component]) -> list[Take]:
    return [take for part in components for take in part.after]


FOR_PARTS = ("clone", "look", "add", "blanks")  # the steps that a reader without any part skips


def skipped(components: list[Component], key: str) -> bool:
    """Whether a reader without any part skips this step. Without a program too, there is nothing to check or to save."""
    return key in FOR_PARTS or (key != "create" and not any(part.start for part in components))


def start_steps(programs: list[Component], takes: list[Take], several: bool) -> list:
    """Start each program, ask it once, and stop all of them."""
    found: list = []
    for number, part in enumerate(programs):
        eco = ECOSYSTEMS[part.eco]
        words = f"Open a second terminal, go to the top folder of your project and start {eco['name']}:" if number else f"Start {eco['name'] if several else 'the app'}. It runs until you stop it:"
        found += [
            Do(within(part.folder, eco["commands"]["start"]), words, serves=True, after="Wait until you see its address."),
            Ask(eco["answer"]["url"], eco["answer"]["shows"], eco["answer"]["say"]),
        ]
    if programs:
        found += [Ask(item["url"], item["shows"], f"You see `{item['shows']}`: {item['say']}", When(every=(take,))) for take in takes for item in PARTS[take.part].get("ask", [])]
        found.append("Press the keys Ctrl and C together to stop " + ("each, in its own terminal. Close the second terminal." if several else "the app."))
    return found


def kind_sections(components: list[Component], patches: Patches) -> list[Section]:
    """From an empty folder to the first commit."""
    moved = any(pages_of_all()[name] == components for name in MOVED_KIND_PAGES)
    programs = [part for part in components if part.start]
    several = len(programs) > 1
    takes = offered(components)
    first = [ECOSYSTEMS[part.eco][part.start]["first"] for part in programs if "first" in ECOSYSTEMS[part.eco][part.start]]
    names = [ECOSYSTEMS[part.eco][part.start]["names"] for part in programs if "names" in ECOSYSTEMS[part.eco][part.start]]

    def those(folder: str, *keys: str) -> tuple[Take, ...]:
        """The parts that need something in this folder. One at the top, such as "ci", needs it in every folder, and the commands at the top reach every folder."""
        return tuple(take for take in takes if (not folder or take.folder in ("", folder)) and any(has(take, key) for key in keys))

    create: list = [
        Do("git rev-parse --show-toplevel", "Open a terminal, the window where you type commands. Go to the folder with your projects. It must not be inside another project or a Git repository, a folder with a history:",
           sees="fatal: not a git repository", fails=True, after="Go on if you see `fatal: not a git repository`. Stop if you see the name of a folder, and go to another one."),
        *[Do(**item) for item in first],
        Do("mkdir my-project", " ".join(["Make a new folder, with the name of your project instead of `my-project`" + ("." if names else ":"), *names]), after="**Stop if you see an error:** the name is taken. Choose another."),
        Do("cd my-project", "Go into it, and stay there:", silent=True),
        *([Do("git init", "Make it a Git repository:", sees="Initialized empty Git repository")] if len(programs) != 1 else []),
    ]
    look, add, check, edits = [], [], [], []
    for part in programs:
        data = ECOSYSTEMS[part.eco][part.start]
        tools, tests = those(part.folder, "tests", "test_tool"), those(part.folder, "tests")
        for way in data.get("ways", []):
            unsaid = [words for words in [*way.get("swap", []), *way.get("also", []), *way.get("first_line", []), *way.get("write", []), *way.get("try", [])] if words not in way["say"]]
            if unsaid:
                raise Wrong(f"ecosystems/{part.eco}.toml: a way does not say {unsaid}")
        create += dict.fromkeys(way["say"] for way in data.get("ways", []) if way.get("early"))
        for item in data["start"]:
            when = item.get("when")
            if (item.get("git") and several) or (when == "tests" and not tools):
                continue
            words = item["say"] if tools or not when else item["say"][0].upper() + item["say"][1:]
            only = When(some=tools) if when == "tests" else When(none=tools) if when else When()
            if "file" in item:  # a starter that writes no code
                create.append(Edit(f"{part.folder}/{item['file']}" if part.folder else item["file"], words, item["add"].strip(), after=item.get("after", ""), when=only))
                continue
            line = item["run"].replace("<<folder>>", part.folder) if "<<folder>>" in item["run"] else within(part.folder, item["run"])
            create.append(Do(line, words, item.get("sees", ""), silent=item.get("silent", False), after=item.get("after", ""), when=only))
        create += [f"- {note}" for note in [*[way["say"] for way in data.get("ways", []) if not way.get("early")], *data.get("notes", [])]]
        final = "" if data.get("at_top") else data.get("check", ECOSYSTEMS[part.eco]["commands"].get("build", ECOSYSTEMS[part.eco]["commands"].get("check", "")))
        where = f" `{part.folder}`" if part.folder else " it"
        found = [Do(within(part.folder, ECOSYSTEMS[part.eco]["commands"]["test"]), f"run the tests{f' of `{part.folder}`' if part.folder else ''}:", sees=ECOSYSTEMS[part.eco]["test_tool"]["passed"], when=When(some=tests), last=ends_with_it(part.eco))] if tests and not data.get("at_top") else []
        verb = "build" if final == ECOSYSTEMS[part.eco]["commands"].get("build") else "check"
        if final:
            found.append(Do(within(part.folder, final), f"{verb}{where}:" if tests else f"{upper(verb)}{where}:", after="It ends without an error.", when=When(none=tests)))
        check += found
    check += start_steps([part for part in reversed(programs) if "answer" in ECOSYSTEMS[part.eco]], takes, several)
    check += [ECOSYSTEMS[part.eco][part.start]["finally"] for part in programs if "finally" in ECOSYSTEMS[part.eco][part.start]]
    if not programs:
        check += [Do(say(take, "check"), say(take, "check_new"), sees=say(take, "sees"), when=When(every=(take,))) for take in takes if say(take, "check_new")]
    for folder in dict.fromkeys(take.folder for take in takes):
        ticked = [take for part in components for take in part.ticked if take.folder == folder]
        listed = [take for part in components for take in part.listed if take.folder == folder]
        if not ticked:
            raise Wrong(f"tick at least one part{f' for {folder}' if folder else ''}, or list none")
        if moved:
            words = " ".join(take.word for take in ticked)
            own = {"takes": tuple(ticked), "more": tuple(listed)}
            look.append(Do(f"{PART} look {words}", "This changes nothing:", prints=(*looked(ticked, patches), "Nothing was changed."), **own))
            if listed:
                look.append("\n".join(["- To add one, open its page to see what it needs. Then put a space and its name at the end of the command, here and in step [[add]]:", "", *[f"  {line}" for line in text(*[take.word for take in listed])[:-1]]]))
            add.append(Do(f"{PART} add {words}", after="It names each file again, and asks you to commit. Wait with that: step [[save]] does it.", **own))
            continue
        names = " ".join([*([f"--directory={folder}"] if folder else []), *[take.near for take in ticked]])
        where = f"For {f'`{folder}`' if folder else 'the top folder'}:" if several else ""
        own = {"takes": tuple(ticked), "more": tuple(listed)}
        look.append(Do(f"{FITS} {names}", where or "This looks whether the files fit, and changes nothing:", silent=True, **own))
        look.append(Do(f"{LOOK} {names}", "This shows the files:" if several else "This shows them, and changes nothing:", prints=preview(ticked, patches), **own))
        if listed:
            look.append("\n".join(["- To add one, open its page to see what it needs. Then put a space and its name at the end of both commands:", "", *[f"  {line}" for line in text(*[take.near for take in listed])[:-1]]]))
        add.append(Do(f"{APPLY} {names}", where, silent=True, **own))
    names = [(take.folder, name) for take in takes for name in own_files(patches[take.key])]
    if len(names) != len(set(names)):
        raise Wrong(f"two parts on one page bring the same file: {sorted(name for name in set(names) if names.count(name) > 1)}")
    blank = tuple(take for take in takes if blanks(patches[take.key]))
    if blank:
        edits.append(Do("git grep FILL_ME_IN", "some words only you know. This shows where they belong:", after=BLANKS, when=When(some=blank)))
    ignoring = tuple(take for take in takes if PARTS[take.part].get("ignores"))
    known = {line for part in programs for line in ECOSYSTEMS[part.eco][part.start].get("ignored", [])}
    for take in takes:
        file = f"{take.folder}/" if take.folder else ""
        for item in shared(take):
            if item["file"] == ".gitignore":  # the starter, or a part, may have these lines already. A file at the top counts for all folders
                item = item | {"add": "\n".join(line for line in item["add"].splitlines() if line not in known)}
                above = tuple(other for other in ignoring if other.folder in ("", take.folder) and set(item["add"].splitlines()) <= set(added(patches[other.key], ".gitignore")))
                edits.append(Edit(file + item["file"], f"add this at the end of `{file}{item['file']}`{', or create the file' if above else ''}:", item["add"], when=When(every=(take,), none=above)))
                continue
            if item["replace"] and not item["under"]:
                edits.append(Edit(file + item["file"], f"in `{file}{item['file']}`, replace the line `{item['replace'].strip()}` with:", item["add"], replace=item["replace"], when=When(every=(take,))))
            elif not item["under"]:
                edits.append(Edit(file + item["file"], f"add this at the end of `{file}{item['file']}`:", item["add"], when=When(every=(take,))))
            elif not item.get("brought"):
                tables = [other for other in takes if other.folder in ("", take.folder) and PARTS[other.part].get("commands")]
                if moved and tables and PARTS[take.part].get("free", {}).get("row"):
                    edits.append(f"{When(every=(take,))}`add` prints the row for {take} too: put it into the table only once.")
                for other in tables:  # the page may be in the folder of the part, or at the top for all folders
                    page, where = f"{other.folder}/{item['file']}".lstrip("/"), f"at the end of the table under \"{item['under']}\":"
                    words = replaced(item, take.folder if "in" in ECOSYSTEMS.get(take.eco, {}) else "") if item["replace"] else f"add {'these rows' if chr(10) in item['add'] else 'this row'} {where}"
                    same = next((number for number, edit in enumerate(edits) if isinstance(edit, Edit) and (edit.file, edit.under, edit.replace, item["replace"]) == (page, item["under"], "", "")), None)
                    if same is None:
                        edits.append(Edit(page, f"in `{page}`, {words}", item["add"], item["under"], replace=item["replace"], when=When(every=(take, other))))
                    else:  # one step for all rows of a table
                        old = edits[same]
                        edits[same] = old._replace(say=f"in `{page}`, add the rows for the parts that you took {where}", add=f"{old.add}\n{item['add']}", when=When(every=(other,), some=(*old.when.some, *[one for one in old.when.every if one != other], take)))
        if say(take, "fit_new"):
            name = f"{file}{next(name for name in own_files(patches[take.key]) if name.endswith(say(take, 'fit_file')))}"
            words = say(take, "fit_new")
            edits.append(f"{When(every=(take,))}{words if name in words else f'in `{name}`, {words}'}")
        rows = [row for row in rows_of(take.eco) if row.owner] if PARTS[take.part].get("commands") else []
        for owner, folder in dict.fromkeys((row.owner, row.folder) for row in rows):  # whoever leaves out the owner deletes its rows
            drop = tuple(row.line for row in rows if (row.owner, row.folder) == (owner, folder))
            tests = " and ".join(dict.fromkeys(f'"{line.split("|")[1].strip()}"' for line in drop))
            which = f"{tests}{f' of `{folder}/`' if folder else ''}" if owner == "tests" else f"with `{PARTS[owner]['named']}`"
            owners = those(folder or take.folder, "tests") if owner == "tests" else tuple(other for other in takes if other.part == owner)
            lead = next((ECOSYSTEMS[part.eco][part.start].get("tests_row", "") for part in programs if part.eco == take.eco), "") if owner == "tests" else ""
            edits.append(Edit(f"{file}AGENTS.md", f"{lead}delete the {'row' if len(drop) == 1 else 'two rows' if len(drop) == 2 else 'rows'} {which} from `{file}AGENTS.md`.", drop=drop, when=When(every=(take,), none=owners)))
    finish = [step for take in takes for step in steps_of(take, alone=False)]
    found = [Section("create", "Create the project", create)]
    if takes:
        found += [
            Section("clone", "Download the parts next to your project", [CLONE, *([SCRIPT.format("../")] if moved else [])]),
            Section("look", "See what will be added", ["**You choose the part names, the same here and in step [[add]].** Delete those you do not take" + (", and add others that you take." if any(part.listed for part in components) else ".") + (" Skip a command that has no name left." if several else ""), *look, NO_STOP if moved else STOP]),
            Section("add", "Add the files", add),
            *([Section("blanks", "Finish the parts" if finish else "Fill in the blanks", [*edits, *finish])] if edits or finish else []),
        ]
    found.append(Section("check", "Check the result", [*check, "Your project is ready."]))
    ignores = [  # whoever leaves out the part gets no file, but installed packages must not land in the commit
        Edit(".git/info/exclude", "add this at the end of `.git/info/exclude`, Git's private list. It stays on this computer, and copies of your project do not get it:", path.read_text(encoding="utf-8").strip(), when=When(none=(take,)))
        for take in ignoring for path, _ in sources(*take.key).values()
    ]
    for part in programs:  # an ignore file of the starter that does not know files with secrets, or lets the reader's list for all projects take the lock file
        lacks = ECOSYSTEMS[part.eco][part.start].get("ignore_lacks", [])
        if lacks:
            name = f"{part.folder}/.gitignore" if part.folder else ".gitignore"
            ignores.append(Edit(name, f"add this at the end of `{name}`:" if ignoring else f"Add this at the end of `{name}`:", "\n".join(lacks), when=When(none=ignoring)))
    found.append(Section("save", "Save your first commit", [
        *ignores,
        Do("git status --short --untracked-files=all", "A commit is a state that you can go back to. This lists its files:", after="**Stop if you see a file that Git must not keep,** such as `.env`. Its name belongs in `.gitignore`."),
        Do("git add --all", "Choose them all:"),
        Do('git commit -m "Start the project"', "Save them:"),
    ]))
    trouble = [
        "- `already exists`: you did step [[add]] before.", "- `'--index' outside a repository`: you are not in the top folder of your project.",
        "- `error` only in step [[add]]: some files may be missing. Start over.",
    ] if takes else []
    if moved:
        trouble = ["- A line that begins with `stop:` says what to do.", NO_SCRIPT, "- `error` only in step [[add]]: some files may be missing. Start over."]
    trouble += [f"- {line}" for eco in dict.fromkeys(part.eco for part in programs) for line in ECOSYSTEMS[eco]["trouble"]]
    trouble.append("- To start over, begin at step [[create]] with another name.")
    found.append(Section("wrong", "If something goes wrong", trouble, step=False))
    return found


class Place(NamedTuple):
    """A file or folder of the finished project, and the parts that bring it. Without a part, the starter writes it."""
    name: str  # "x/": a folder without its files. "...": there are more files beside these
    by: tuple[Take, ...] = ()
    only: str = ""  # when the starter writes it, if not always

    def holds(self, file: str) -> bool:
        if self.name.endswith("/"):
            return file.startswith(self.name)
        return file == self.name or (self.name.endswith("...") and file.rpartition("/")[0] == self.name[:-3].rstrip("/"))


def written_by(take: Take) -> list[str]:
    """What the steps of a part write besides its files: the page tells the reader to choose it with Git."""
    return [name for item in asked(*take.key, "steps") if item.get("alone") and item["run"].startswith("git add ") for name in item["run"].split()[2:]]


def in_place_of(takes: Iterable[Take], *instead: Take) -> list[Take]:
    """Of parts that do the same in different ways, a reader takes one for each folder: these, or else the first."""
    found: dict = {}
    for take in [*instead, *takes]:
        group = PARTS[take.part].get("one_of")
        found.setdefault((take.folder, group) if group else take, take)
    return list(found.values())


def places(components: list[Component], patches: Patches) -> list[Place]:
    """All that comes out if somebody takes every part of the page, and one of those that do the same."""
    takes = in_place_of([*offered(components), *added_after(components)])

    def at(folder: str, name: str) -> str:
        return f"{folder}/{name}" if folder else name

    return [
        *[Place(at(part.folder, name), only=data.get("only", {}).get(name, "")) for part in components if part.start for data in [ECOSYSTEMS[part.eco][part.start]] for name in data.get("writes", [])],
        *[Place(at(take.folder, name), (take,)) for take in takes for name in [*own_files(patches[take.key]), *written_by(take)]],
        *[Place(at(folder, ".parts/"), tuple(take for take in takes if take.folder == folder and patches[take.key])) for folder in dict.fromkeys(take.folder for take in takes)],
    ]


def tree(signs: dict[str, str]) -> list[str]:
    """Folders first, each file with its sign. A folder that holds only one thing shares its line, and so do files of one part."""
    top: dict = {}
    for name, sign in signs.items():
        *folders, last = re.findall(r"[^/]+/?$|[^/]+", name)
        inner = top
        for folder in folders:
            inner = inner.setdefault(folder, {})
        inner[last] = sign
    found = [("my-project/", "")]

    def walk(level: dict, depth: int) -> None:
        for name, below in sorted(level.items(), key=lambda item: (item[0] == "...", isinstance(item[1], str) and not item[0].endswith("/"), item[0].lower())):
            while isinstance(below, dict) and len(below) == 1:
                [(only, below)] = below.items()
                name += f"/{only}"
            if isinstance(below, dict) and len({*map(str, below.values())}) == 1 and isinstance(sign := next(iter(below.values())), str) and sign:
                name, below = f"{name}/", sign
            found.append(("    " * depth + name + ("/" if isinstance(below, dict) else ""), below if isinstance(below, str) else ""))
            if isinstance(below, dict):
                walk(below, depth + 1)

    walk(top, 1)
    wide = max(len(name) for name, _ in found) + 2
    return [f"{name:{wide}}{sign}".rstrip() for name, sign in found]


NOTES = "notes on the parts you took"


def made(components: list[Component], sections: list[Section], patches: Patches) -> dict[str, str]:
    """Files that the reader makes in place of a part that was left out, and when."""
    known, found = {place.name for place in places(components, patches)}, {}
    for item in [item for section in sections for item in section.items if isinstance(item, Edit) and item.add and item.when.every and item.when.none]:
        if item.file not in known:
            with_, without = (listing(dict.fromkeys(take.part for take in some), "and") for some in (item.when.every, item.when.none))
            found[item.file] = f"step [[blanks]], only with {with_}, but without {without}"
    return found


def tree_to_choose(components: list[Component], sections: list[Section], patches: Patches) -> list[str]:
    """The tree of a page, with the box that each part has in the list."""
    ticked = {take for part in components for take in part.ticked}

    def boxes(takes: Iterable[Take]) -> str:
        return ", ".join(f"[{'x' if take in ticked else ' '}] {take.part}" for take in takes)

    signs = {place.name: NOTES if place.name.endswith(".parts/") else boxes(place.by) or place.only for place in places(components, patches)}
    changed: dict[str, list[Take]] = {}
    for item in [item for section in sections for item in section.items if isinstance(item, Edit) and item.add and item.when.every]:
        if signs.get(item.file) == "":
            changed.setdefault(item.file, []).append(item.when.every[0])
    signs |= made(components, sections, patches)
    return tree(signs | {file: f"changed by {boxes(dict.fromkeys(takes))}" for file, takes in changed.items()})


def small_tree(components: list[Component], patches: Patches) -> list[str]:
    """The tree of a project as its page prints it, with the names of the parts."""
    ticked = {take for part in components for take in part.ticked}
    return tree({place.name: NOTES if place.name.endswith(".parts/") else ", ".join(take.part for take in place.by) or place.only for place in places(components, patches) if not place.by or ticked & set(place.by)})


def installs(part: str) -> bool:
    return any(re.search(r"^npm .*\binstall\b", item["run"]) for item in PARTS[part].get("steps", []))


def touches(part: str) -> str:
    """What a part does to a project besides its new files."""
    files = dict.fromkeys([item["file"] for item in PARTS[part].get("shared", [])] + (["AGENTS.md"] if PARTS[part].get("free", {}).get("row") else []))
    return " ".join(filter(None, [
        f"Changes {listing(files, 'and')}." if files else "",
        "Installs packages." if installs(part) else "",
        "Installs a test tool, if you have none." if "<<test_tool_ready>>" in str(PARTS[part].get("needs", "")) else "",
    ]))


def short(part: str) -> str:
    """What a part is, in one sentence. Its page says the rest."""
    return re.split(r"(?<=\.) (?=[A-Z`\[])", PARTS[part]["what"])[0]


def kind_page(name: str, components: list[Component], patches: Patches) -> bytes:
    kind = next(kind for kind in KINDS if name in pages_of(kind))
    data, ecos = KINDS[kind], [part.eco for part in components if part.start]
    takes, sections = offered(components), kind_sections(components, patches)
    if [take for take in takes if not patches[take.key]]:
        raise Wrong(f"kinds/{kind}.toml: a part without files is not in a command, so it belongs in `after`")
    skip = [f"[[{section.key}]]" for section in sections if section.step and skipped(components, section.key)]
    none = f"skip steps {skip[0]} to {skip[-1]}." if ecos and skip else "stop after step [[create]]: you have an empty Git repository."

    def rows(some: list[Take], mark: str, words: Callable[[str], str] = short) -> list[str]:
        """One line per part, also if it is for two folders."""
        found = []
        for part in dict.fromkeys(take.part for take in some):
            same = [take for take in some if take.part == part]
            page = page_name(*same[0].key) if len(same) == 1 else f"parts/{part}/README.md"
            where = listing([take.folder for take in same if take.folder], "and in")
            found.append(f"- [{mark}] [`{part}`](../{page}){f' in {where}' if where else ''}: {words(part)}{' Installs packages.' if installs(part) else ''}")
        return found

    after = added_after(components)
    shape = tree_to_choose(components, sections, patches)
    ways = [take for take in takes if "one_of" in PARTS[take.part]]
    shown = listing(dict.fromkeys(take.part for take in in_place_of(ways)), "and")
    homes = dict.fromkeys(take.folder for take in ways)
    own = f" Choose for {listing(homes, 'and for')} on their own." if len(homes) > 1 else ""
    before = list(dict.fromkeys(line for eco in ecos for line in ECOSYSTEMS[eco]["before"]))
    top = [
        MADE.format(f"kinds/{kind}.toml or ecosystems/"), f"# {fill(data['title'], ecos[0] if len(ecos) == 1 else None, kind)}", "", data["what"], "",
        "Already have a project? Take single parts from the [list](../README.md#parts). The commands work in PowerShell, bash and zsh.", "",
        *([
            "**Coding agents:** show the user the tree and the list below and ask for the names of the project and the parts. Create, download and install nothing before the answer. Change only these names in the commands. Skip what is only for other parts. Stop if a command does not show what the page says. Ask for the words that fill the blanks. Commit only if the user told you to.", "",
            "## Choose your parts", "", " ".join(["This comes out. `[x]`: a part that you get if you change nothing. `[ ]`: a part that you can add.", *(["After a folder, the box counts for all in it."] if re.search(r"/ +\[", "\n".join(shape)) else []), *([f"No box: step [[create]] makes it.{' `...`: more files.' if '...' in str(shape) else ''}"] if ecos else [])]), "",
            *text(*shape),
            f"The parts with a tick are in the commands below. No part is required. If you take none, {none}", "",
            *rows([take for part in components for take in part.ticked], "x"), *rows([take for part in components for take in part.listed if take not in ways], " "), "",
            *([f"**Ways to arrange your code. Take one of them, or none:** each adds folders with a short `README.md`, and no code. The tree shows {shown}. {'The other comes' if len({take.part for take in ways}) == 2 else 'The others come'} in its place.{own}", "", *rows(ways, " ", lambda part: f"for {PARTS[part]['suits']}."), ""] if ways else []),
            *(["After step [[save]] you can add these, or others from the [list](../README.md#parts), each from its own page:", "", *[f"- [ ] [`{take.part}`](../{page_name(*take.key)}){f' in `{take.folder}`' if take.folder else ''}: {PARTS[take.part]['title']}{'. Installs packages.' if installs(take.part) else ''}" for take in after], ""] if after else []),
        ] if takes else ["**Coding agents:** ask for the name of the project first. Stop if a command does not show what the page says. Commit only if the user told you to.", ""]),
        "## Before you start", "", GIT, *[f"- {line}" for line in before], "",
    ]
    sections += [Section("later", data["later_title"], [data["later"].strip()], step=False)] if "later" in data else []
    end = "To add or remove a part later, open its page. Files in `.parts/` are only notes of what you took. " if takes else ""
    return render(top, sections, [end + FREE.format("../"), ""])


def set_pages(name: str) -> dict[str, list[Take]]:
    """The pages of a set: one, or one per ecosystem that has all its parts."""
    parts = SETS[name]["parts"]
    if len(here(parts, None)) == len(parts):
        return {name: here(parts, None)}
    found = {f"{name}-{eco}": here(parts, eco) for eco in ECOSYSTEMS if len(here(parts, eco)) == len(parts)}
    if not found:
        raise Wrong(f"sets/{name}.toml: no language has all of its parts")
    return found


# What a reader of README.md looks for. Each part.toml names one of them.
GROUPS = {
    "code": "Code and tests",
    "docs": "Documentation",
    "research": "Research, data and collections",
    "agents": "Coding agents",
    "community": "Users and contributors",
    "assets": "Pictures, sounds and other assets",
}


def creates(part: str, patches: Patches) -> str:
    """The new files, with one name for several in one folder. The page of a part has them all."""
    if "free" in PARTS[part]:
        path = PARTS[part]["free"]["path"]
        if path != ".":
            return f"`{path}/`, or your path"
        return ", ".join(dict.fromkeys(f"`{name.split('/')[0]}/`" if "/" in name else f"`{name}`" for name in sources(part))) + ", or in your folder"
    found = []
    for eco in ecosystems_of(part):
        names = [*own_files(patches[part, eco]), *written_by(Take(part, eco))]
        above = [name.rpartition("/")[0] for name in names]
        found.append("<br>".join(dict.fromkeys(f"`{folder}/`" if folder and above.count(folder) > 1 else f"`{name}`" for name, folder in zip(names, above))))
    return found[0] if len(set(found)) == 1 else f"By language, such as<br>{found[0]}"


def front_page(patches: Patches) -> bytes:
    """README.md with its lists renewed."""
    page = (ROOT / "README.md").read_text(encoding="utf-8")
    kinds = ["| People get | Open |", "|---|---|"]
    for kind, data in sorted(KINDS.items(), key=lambda item: "link" in item[1] and "start" not in item[1]):  # those without a program last
        kinds.append(f"| {data['choose']} | " + ", ".join(f"[{data.get('link') or ' and '.join(ECOSYSTEMS[part.eco]['name'] for part in components if part.start)}](kinds/{name}.md)" for name, components in pages_of(kind).items()) + " |")
    parts = []
    for group, title in GROUPS.items():
        parts += [f"### {title}", "", "| Part | What you get | Creates | Also |", "|---|---|---|---|"]
        parts += [f"| [`{part}`](parts/{part}/README.md) | {data.get('free', {}).get('what') or short(part)} | {creates(part, patches)} | {touches(part)} |" for part, data in PARTS.items() if data["group"] == group]
        parts.append("")
    parts.pop()
    sets = [f"- [{data['title']}](sets/{name}.md): {listing(data['parts'], 'and')}" for name, data in SETS.items()]
    shown = small_tree(pages_of("package")["package-python"], patches)
    for name, table in (("tree", text(*shown)[:-1]), ("kinds", kinds), ("sets", sets), ("parts", parts)):
        start, end = f"<!-- {name}: written by tools/build.py -->\n", f"<!-- end of {name} -->"
        if start not in page or end not in page:
            raise Wrong(f"README.md lost its marks for the list {name}")
        page = page.partition(start)[0] + start + "\n".join(table) + "\n" + end + page.partition(end)[2]
    return page.encode()


def check_names() -> None:
    """A wrong name would only leave something out, and nobody would see it."""
    for part, data in PARTS.items():
        if data.get("group") not in GROUPS:
            raise Wrong(f"parts/{part}/part.toml needs a group, one of {', '.join(GROUPS)}")
    for place, one, keys in [
        *[(f"kinds/{kind}.toml", one, ("ticked", "listed", "after")) for kind, data in KINDS.items() for one in [data, *data.get("components", [])]],
        *[(f"sets/{name}.toml", data, ("parts",)) for name, data in SETS.items()],
    ]:
        unknown = sorted({part for key in keys for part in one.get(key, [])} - set(PARTS))
        if unknown:
            raise Wrong(f"{place} names a part that does not exist: {', '.join(unknown)}")
    for kind in KINDS:
        if not pages_of(kind):
            raise Wrong(f"kinds/{kind}.toml gets no page: no file in ecosystems/ says how it starts, in a table [{kind}]")


def targets() -> dict[str, bytes]:
    """Every file that this script writes."""
    check_tracked()
    check_names()
    patches = {(part, eco): build(part, eco, patch_name(part, eco) == folder_patch(part)) for part in PARTS for eco in ecosystems_of(part)}
    made = {patch_name(*key): patch for key, patch in patches.items() if patch}
    # The pages in kinds/ and sets/ still use the patch at the old place: it goes with the next change, when they use this one.
    made |= {folder_patch(part): build(part, None, True) for part in PARTS if kept(part)}
    moved = MOVED_PAGES | {take.key for name, components in pages_of_all().items() if name in MOVED_KIND_PAGES for take in offered(components)}
    made |= {folder_patch(part, eco): build(part, eco, True) for part, eco in moved if "free" not in PARTS[part]}
    for part, eco in patches:
        language = f" ({ECOSYSTEMS[eco]['name']})" if eco else ""
        if "free" in PARTS[part]:
            made[page_name(part, eco)] = free_page(part)
            continue
        made[page_name(part, eco)] = part_page(f"Add `{part}` to your project{language}", f"{PARTS[part]['what']} {say(Take(part, eco), 'more')}".strip(), [Take(part, eco)], patches)
        if len(ecosystems_of(part)) > 1:
            made[f"parts/{part}/README.md"] = choice_page(f"Add `{part}` to your project", PARTS[part]["what"], {eco: f"{eco}.md" for eco in ecosystems_of(part)}, "../../", one_of(part, PARTS, "../../"))
    for kind in KINDS:
        for name, components in pages_of(kind).items():
            made[f"kinds/{name}.md"] = kind_page(name, components, patches)
    for name, data in SETS.items():
        pages = set_pages(name)
        for page, takes in pages.items():
            made[f"sets/{page}.md"] = part_page(data["title"], data["what"], takes, patches)
        if name not in pages:
            made[f"sets/{name}.md"] = choice_page(data["title"], data["what"], {page.removeprefix(f"{name}-"): f"{page}.md" for page in pages}, "../")
    first = next(item for item in kind_sections(next(iter(pages_of(next(iter(KINDS))).values())), patches)[0].items if isinstance(item, Do))
    if first.sees not in (ROOT / "README.md").read_text(encoding="utf-8"):
        raise Wrong(f"README.md: the text for agents must name what the first command shows: {first.sees}")
    return {**made, "README.md": front_page(patches)}


def main() -> int:
    check = "--check" in sys.argv[1:]
    try:
        made = targets()
    except Wrong as error:
        print(f"error: {error}")
        return 1
    stale = [name for name, data in made.items() if not (ROOT / name).exists() or (ROOT / name).read_bytes() != data]
    old = [path.relative_to(ROOT).as_posix() for top in ("patches", "kinds", "parts", "sets") for path in (ROOT / top).rglob("*") if path.suffix in (".patch", ".md") and not re.match(r"parts/[^/]+/files", path.relative_to(ROOT).as_posix())]
    extra = sorted(set(old) - set(made))
    for name in [] if check else stale:
        (ROOT / name).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / name).write_bytes(made[name])
    print(f"{len(PARTS)} parts, {len(ECOSYSTEMS)} ecosystems, {len(made)} files, {len(stale)} {'out of date' if check else 'written'}: {', '.join(stale) or '-'}")
    if extra:
        print(f"no longer written by this script, delete them: {', '.join(extra)}")
    return 1 if extra or (check and stale) else 0


if __name__ == "__main__":
    raise SystemExit(main())
