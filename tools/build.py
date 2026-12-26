"""Write the patches and all pages. With --check, fail if one is out of date.

Written by hand: parts/<part>/part.toml and its files, ecosystems/<name>.toml, kinds/<kind>.toml, sets/<set>.toml.
A part has `files/` for everybody and `files-<ecosystem>/` for code. A part that has code folders, or a
<<marker>> in a file, gets one patch per ecosystem. Every other part gets a single patch.
"""

import os
import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://github.com/nguyenquocduyloc/template-draft"
NEAR = "../template-draft"  # where a reader has the collection, seen from the project
APPLY = "git --git-dir=.git apply --index"  # both options together make Git stop outside the top folder
RUNS = f"{SOURCE}/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess"
MADE = "<!-- Written by tools/build.py. Change {}, not this page. -->"
MARKER = re.compile(r"<<(\w+)>>")


class Wrong(Exception):
    """Something in the sources that a person has to repair."""


def load(path: Path) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8"))


ECOSYSTEMS = {path.stem: load(path) for path in sorted((ROOT / "ecosystems").glob("*.toml"))}
SETS = {path.stem: load(path) for path in sorted((ROOT / "sets").glob("*.toml"))}
KINDS = {path.stem: load(path) for path in sorted((ROOT / "kinds").glob("*.toml"))}
PARTS = {path.parent.name: load(path) for path in sorted((ROOT / "parts").glob("*/part.toml"))}


def values(eco: str) -> dict[str, str]:
    """What the markers stand for in one ecosystem."""
    data = ECOSYSTEMS[eco]
    names = {"install": "Install", "run": "Run a file", "test": "Test", "check": "Check", "build": "Build"}
    tool = data["test_tool"]
    places = {"code": "Code", "tests": "Test", "examples": "Runnable example"}
    return {
        **data["commands"], **data["places"], "name": data["name"], "lock": data["lock"],
        "test_tool_ready": f"{tool['name']} is installed. If it is missing, run `{tool['add']}`." if "add" in tool else "",
        "command_rows": "\n".join(f"| {names[key]} | `{line}` |" for key, line in data["commands"].items()),
        "place_rows": "\n".join(f"| {places[key]} | {place} |" for key, place in data["places"].items()),
        "ci_setup": "\n".join(data["ci"]["setup"]),
        "ci_run": "\n".join(f"- run: {line}" for line in data["ci"]["run"]),
    }


def fill(text: str, eco: str | None, where: str) -> str:
    """Replace the markers. A value of several lines keeps the indentation of its marker."""
    def one(match: re.Match) -> str:
        known = values(eco) if eco else {}
        if match[1] not in known:
            raise Wrong(f"{where}: unknown marker {match[0]}")
        before = text[: match.start()].rpartition("\n")[2]
        return known[match[1]].replace("\n", "\n" + (before if before.isspace() else ""))
    return MARKER.sub(one, text)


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
    return list(ECOSYSTEMS) if marked and not own else own or [None]


def patch_name(part: str, eco: str | None) -> str:
    return f"patches/{eco}/{part}.patch" if eco else f"patches/{part}.patch"


def check_tracked() -> None:
    """A file that Git does not know would be left out of the patch without a word."""
    listed = subprocess.run(["git", "ls-files", "--others", "-z", "--", "parts"], cwd=ROOT, check=True, capture_output=True).stdout.decode()
    new = [name for name in listed.split("\0") if re.match(r"parts/[^/]+/files", name) and "__pycache__" not in name and not name.endswith(".DS_Store")]
    if new:
        raise Wrong("Git does not track these files yet, so they would be missing from the patch:\n  " + "\n  ".join(new) + "\nRun `git add --force` with their names, then build again.")
    for part in PARTS:
        for eco in ecosystems_of(part):
            if not sources(part, eco):
                raise Wrong(f"parts/{part} holds no files. Put them in parts/{part}/files/ and run `git add` with their names.")
            strange = [name for name in sources(part, eco) if not re.fullmatch(r"[\w./-]+", name, re.ASCII)]
            if strange:
                raise Wrong(f"parts/{part}: use only letters, digits and . _ - in file names: {strange}")


def git(*args: str, cwd: Path, env: dict[str, str], data: bytes | None = None) -> bytes:
    return subprocess.run(["git", *args], cwd=cwd, env=env, input=data, check=True, capture_output=True).stdout


def build(part: str, eco: str | None) -> bytes:
    """Place the files and a receipt in an empty repository and return the difference."""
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

        found = sources(part, eco)
        for name, (path, mode) in found.items():
            data = path.read_bytes()
            place(name, mode, fill(data.decode(), eco, f"parts/{part}: {name}").encode() if eco and is_marked(data) else data)
        tree = git("write-tree", cwd=work, env=env).decode().strip()
        lines = [f'part = "{part}"', *([f'ecosystem = "{eco}"'] if eco else []), f'source = "{SOURCE}"', f'version = "{tree}"', "files = ["]
        place(f".parts/{part}.toml", "100644", "\n".join([*lines, *[f'    "{name}",' for name in sorted(found)], "]", ""]).encode())
        return git("diff", "--cached", "--binary", "--no-ext-diff", "--no-color", "--default-prefix", cwd=work, env=env)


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


Key = tuple[str, str | None]  # a part and its ecosystem, or None for a part that is the same for all
FREE = f"The files are yours, no credit needed ([MIT-0]({{}}LICENSE)). We run the commands every Monday on Windows, macOS and Linux: [last pass]({RUNS})."
CLONED = f"- `destination path '{NEAR}' already exists`: you downloaded the parts before. Get the newest ones with `git -C {NEAR} pull`, then go on with the next step."
OUTSIDE = "- `'--index' outside a repository`: you are not in the top folder of your project, or it is not a Git repository yet. Nothing was added."
GIT = "- `git --version` shows a version number. Git keeps the history of your files."
FILL = ["Some words only you know. This shows where they belong:", "", *shell("git grep --untracked FILL_ME_IN"), "Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Run the command again, until it prints nothing.", ""]


def either(parts: list[str], last: str = "or") -> str:
    names = [f"`{part}`" for part in parts]
    return f" {last} ".join(filter(None, [", ".join(names[:-1]), names[-1]]))


def page_name(part: str, eco: str | None) -> str:
    """One page per ecosystem. A part with a single page has it as its README.md."""
    return f"parts/{part}/{eco if len(ecosystems_of(part)) > 1 else 'README'}.md"


def own_files(patch: bytes) -> list[str]:
    return [name for name, _ in placed(patch) if not name.startswith(".parts/")]


def shared_step(item: dict) -> list[str]:
    if not item["under"]:
        return [f"Add this at the end of `{item['file']}`. Create the file if you do not have it:", "", *text(item["add"])]
    return [
        f"In `{item['file']}`, add this row to the table under \"{item['under']}\":", "", *text(item["add"]),
        f"No such table? Say the same there in your own words. No `{item['file']}`? Skip this step.", "",
    ]


def part_page(title: str, what: str, parts: list[Key], patches: dict[Key, bytes]) -> bytes:
    """The page that says how to add one part, or a set of parts that are the same for all ecosystems."""
    one = parts[0][0] if len(parts) == 1 else ""
    eco = parts[0][1]
    near = " ".join(f"{NEAR}/{patch_name(*part)}" for part in parts)
    files = [entry for part in parts for entry in placed(patches[part])]
    own = [name for part in parts for name in own_files(patches[part])]
    up = "../../" if one else "../"

    def say(part: str, key: str) -> str:
        return " ".join(fill(PARTS[part].get(key, ""), eco, f"parts/{part}/part.toml").split())

    needs = [f"- {'' if one else f'For `{part}`: '}{say(part, 'needs')}" for part, _ in parts if say(part, "needs")]
    lines = [
        MADE.format("part.toml" if one else "the file with the same name that ends in .toml"), f"# {title}", "", what, "",
        *([f"It adds {', '.join(f'`{name}`' for name in own)}. [Read the files first]({up}{patch_name(*parts[0])}): each line that starts with `+` lands in your project."] if one else
          ["It adds these parts:", "", *[f"- [`{part}`]({up}{page_name(part, of)}): {', '.join(f'`{name}`' for name in own_files(patches[part, of]))}" for part, of in parts]]), "",
        f"No project yet? [Start a new one]({up}README.md#start-a-new-project). The commands are the same in PowerShell, bash and zsh.", "",
        "**Coding agents:** run these commands as they are. Ask the user before you change a file that exists. Commit only if the user told you to.", "",
        "## Before you start", "", GIT, "- `git status` shows no changes that are not committed, which means saved in Git.", *needs, "",
        "## 1. Go to the top folder of your project", "", "Open a terminal, the window where you type commands. Go to your project and run:", "",
        *shell("git rev-parse --show-prefix"), "You see an empty line. If you see the name of a folder, go up until the line is empty.", "",
        "## 2. Download the parts next to your project", "", "Skip this step if you did it before.", "", *shell(f"git clone {SOURCE} {NEAR}"),
        "## 3. See what will be added", "", "This changes nothing:", "", *shell(f"{APPLY} --check --summary {near}"),
        "You see:", "", *text(*[f" create mode {mode} {name}" for name, mode in files]), "**Stop if you see `error`, or no lines at all.** See [If something goes wrong](#if-something-goes-wrong).", "",
        "## 4. Add the files", "", "This prints nothing. That is normal.", "", *shell(f"{APPLY} {near}"),
    ]
    step = 5
    for item in [item for part, _ in parts for item in PARTS[part]["shared"]]:
        lines += [f"## {step}. Add a line to `{item['file']}`", "", *shared_step(item)]
        step += 1
    if any(b"FILL_ME_IN" in patches[part] for part in parts):
        lines += [f"## {step}. Fill in the blanks", "", *FILL]
        step += 1
    lines += [f"## {step}. Check the result", "", "This lists what is new:", "", *shell("git status --short"), "You see the files from step 3, each with `A` in front, for added.", ""]
    for check in [say(part, "check") for part, _ in parts if say(part, "check")]:
        lines += ["Then run:", "", *shell(check), "It ends without an error.", ""]
    lines += ["Next: commit the new files, the way you always do.", "", "## If something goes wrong", ""]
    taken = "- `already exists in working directory` or `already exists in index`: you have a file with that name. Your file stays as it is. "
    if one:
        lines += [taken + (say(one, "exists") or f"Compare it with [the new one]({up}{patch_name(*parts[0])}) and copy what you miss.")]
        if len(own) > 1:
            lines += ["  To take the other files of this part, leave out that file and the note in `.parts/`, for example:", "", *[f"  {line}" if line else "" for line in shell(f"{APPLY} --exclude={own[0]} --exclude=.parts/{one}.toml {near}")]]
    else:
        lines += [taken + "Leave out the part that brings it: delete its name in steps 3 and 4, and open its page from the list above."]
    lines += [OUTSIDE, CLONED, "", "## Remove it again", ""]
    if one:
        lines += [
            f"Go to the top folder of your project. The folder `{NEAR}` must still be there.", "", *shell(f"{APPLY} --reverse {near}"),
            "This prints nothing. Then commit the change. If you left out a file in step 4, write the same `--exclude` words after `--index`.", "",
            "**If you see `error`, nothing was removed:** a file has changed, for example because you filled in a blank. Then delete the files from step 3 yourself. Keep a file that was yours before.", "",
            "## Good to know", "",
            "- " + {
                "root": "Several projects in one repository? Add it once, at the top.",
                "package": "Several projects in one repository? Stay in the top folder and write `--directory=packages/ui`, with the folder of your project, after `--index` in every command.",
            }[PARTS[one]["place"]],
            f"- `.parts/{one}.toml` is a note of what you took. No tool needs it, so you can delete it.", f"- {FREE.format(up)}", "",
        ]
    else:
        lines += ["Remove one part at a time. The page of each part, in the list above, says how.", "", FREE.format(up), ""]
    return "\n".join(lines).encode()


def choice_page(part: str) -> bytes:
    """The way from the folder of a part to the page for one ecosystem."""
    lines = [MADE.format("part.toml"), f"# Add `{part}` to your project", "", PARTS[part]["what"], "", "Choose your language:", ""]
    return "\n".join([*lines, *[f"- [{ECOSYSTEMS[eco]['name']}]({eco}.md)" for eco in ecosystems_of(part) if eco], ""]).encode()


def here(names: list[str], eco: str | None) -> list[Key]:
    """Those of the named parts that exist for this ecosystem."""
    return [(part, eco if eco in ecosystems_of(part) else None) for part in names if part in PARTS and {eco, None} & set(ecosystems_of(part))]


def kind_page(kind: str, eco: str, patches: dict[Key, bytes]) -> bytes:
    data, ecosystem = KINDS[kind], ECOSYSTEMS[eco]
    ticked, listed = here(data["ticked"], eco), here(data["listed"], eco)
    offered = [*ticked, *listed]

    def near(part: Key) -> str:
        return f"{NEAR}/{patch_name(*part)}"

    def those(*keys: str) -> list[str]:
        return [part for part, _ in offered if any(PARTS[part].get(key) for key in keys)]

    def row(part: Key, mark: str) -> str:
        return f"- [{mark}] [`{part[0]}`](../{page_name(*part)}): {fill(PARTS[part[0]]['what'], eco, part[0])} Files: {', '.join(f'`{name}`' for name in own_files(patches[part]))}."

    lines = [
        MADE.format(f"kinds/{kind}.toml or ecosystems/{eco}.toml"), f"# {fill(data['title'], eco, kind)}", "", data["what"], "",
        "Already have a project? Take single parts from the [list](../README.md#parts). The commands on this page are the same in PowerShell, bash and zsh.", "",
        "**Coding agents:** show the user the list below and ask for the name of the project and the parts. Create, download and install nothing before the answer. Run the commands as they are, and skip those that begin with \"Only if you take\" other parts. Ask for the words in step 6, do not make them up. Commit only if the user told you to.", "",
        "## Choose your parts", "", "No part is required. The ones with a tick are in the commands below. You can leave out each of them, and add or remove one later.", "",
        *[row(part, "x") for part in ticked], *[row(part, " ") for part in listed], "",
        "## Before you start", "", GIT, *[f"- {line}" for line in ecosystem["before"]], "",
        "## 1. Choose the folder", "", "Open a terminal, the window where you type commands. Go to the folder where you keep your projects. It must not be inside a Git repository, a project whose history Git keeps:", "",
        *shell("git rev-parse --show-toplevel"), "You see `fatal: not a git repository`. Here, that is good. **Stop if you see the name of a folder,** and go to another folder.", "",
        "## 2. Create the project", "", "Write the name of your own project instead of `my-project`.", "",
    ]
    tools, no_tools = either(those("tests", "test_tool")), either(those("tests", "test_tool"), "and")
    for item in ecosystem[kind]["start"]:
        when = {"tests": f"Only if you take {tools}: ", "no tests": f"Only if you take none of {no_tools}: ", "": ""}[item.get("when", "")]
        lines += [when + item["say"], "", *shell(item["run"]), *([item["see"], ""] if "see" in item else [])]
    lines += [*[f"- {note}" for note in ecosystem[kind]["notes"]], ""]
    lines += [
        "## 3. Download the parts next to your project", "", "This makes the folder `template-draft` beside your own:", "", *shell(f"git clone {SOURCE} {NEAR}"),
        "## 4. See what will be added", "", "This changes nothing. The command holds the parts with a tick:", "", *shell(f"{APPLY} --check --summary {' '.join(map(near, ticked))}"),
        "- To leave a part out, delete its name, here and in step 5.",
    ]
    if listed:
        lines += ["- To take one more, open its page to see what it needs. Then put a space and its name at the end, here and in step 5:", "", *[f"  {line}" for line in text(*map(near, listed))[:-1]]]
    lines += [
        "", "With the parts as they are, you see:", "", *text(*[f" create mode {mode} {name}" for part in ticked for name, mode in placed(patches[part])]),
        "Files in `.parts/` are notes of what you took. No tool needs them.", "",
        "**Stop if you see `error`, or no lines at all.** See [If something goes wrong](#if-something-goes-wrong).", "",
        "## 5. Add the files", "", "This prints nothing. That is normal.", "", *shell(f"{APPLY} {' '.join(map(near, ticked))}"),
        "## 6. Fill in the blanks", "",
    ]
    blank = [part for part, of in offered if b"FILL_ME_IN" in patches[part, of]]
    lines += [f"Only if you take {either(blank)}: some words only you know. This shows where they belong:", *FILL[1:]]
    for part, _ in offered:
        for item in PARTS[part]["shared"]:
            owner = [other for other, of in offered if item["file"] in own_files(patches[other, of])]
            lines += [f"Only if you take {either([part, *owner], 'and')}: in `{item['file']}`, add this row to the table under \"{item['under']}\":" if item["under"] else f"Only if you take `{part}`: add this at the end of `{item['file']}`:", "", *text(item["add"])]
    if "add" in ecosystem["test_tool"] and "agents-file" in dict(offered):
        lines += [f"Only if you take `agents-file`, but none of {no_tools}: delete the two rows \"Test\" from `AGENTS.md`, until you have tests.", ""]
    tests = either(those("tests"))
    lines += [
        "## 7. Check the result", "", f"Only if you take {tests}: run the tests:", "", *shell(ecosystem["commands"]["test"]), f"You see `{ecosystem['test_tool']['passed']}`.", "",
        f"Only if you take none of {either(those('tests'), 'and')}: build the package:", "", *shell(ecosystem["commands"]["build"]), "It ends without an error.", "",
        "Your project is ready.", "",
        "## If something goes wrong", "",
        "- `already exists in working directory` or `already exists in index`: you have a file with that name, and it stays as it is. Leave that part out, or open its page from the list above.",
        OUTSIDE, CLONED, *[f"- {line}" for line in ecosystem["trouble"]], "",
        "## Next", "", "Optional: save everything as your first commit, a state that you can go back to. This chooses all files:", "", *shell("git add --all"),
        "This saves them:", "", *shell('git commit -m "Start the project"'),
        "To remove a part, open its page from the list above. To start over, delete the folder of your project, as long as it holds no work of yours. You need the folder `template-draft` again only to add or remove a part.", "",
        FREE.format("../"), "",
    ]
    return "\n".join(lines).encode()


def front_page(patches: dict[Key, bytes]) -> bytes:
    """README.md with its lists renewed."""
    page = (ROOT / "README.md").read_text(encoding="utf-8")
    kinds = ["| You want to build | Open |", "|---|---|"]
    for kind, data in KINDS.items():
        kinds.append(f"| {data['choose']} | " + ", ".join(f"[{ECOSYSTEMS[eco]['name']}](kinds/{kind}-{eco}.md)" for eco in ECOSYSTEMS if kind in ECOSYSTEMS[eco]) + " |")
    parts = ["| Part | What you get | Files |", "|---|---|---|"]
    for part, data in PARTS.items():
        files = {name: None for eco in ecosystems_of(part) for name, _ in placed(patches[part, eco]) if not name.startswith(".parts/")}
        parts.append(f"| [`{part}`](parts/{part}/README.md) | {data['what']} | {'<br>'.join(f'`{name}`' for name in files)} |")
    sets = [f"- [{data['title']}](sets/{name}.md): {either(data['parts'], 'and')}" for name, data in SETS.items()]
    for name, table in (("kinds", kinds), ("sets", sets), ("parts", parts)):
        start, end = f"<!-- {name}: written by tools/build.py -->\n", f"<!-- end of {name} -->"
        if start not in page or end not in page:
            raise Wrong(f"README.md lost its marks for the list {name}")
        page = page.partition(start)[0] + start + "\n".join(table) + "\n" + end + page.partition(end)[2]
    return page.encode()


def targets() -> dict[str, bytes]:
    """Every file that this script writes."""
    check_tracked()
    patches = {(part, eco): build(part, eco) for part in PARTS for eco in ecosystems_of(part)}
    made = {patch_name(*key): patch for key, patch in patches.items()}
    for part, eco in patches:
        language = f" ({ECOSYSTEMS[eco]['name']})" if eco else ""
        made[page_name(part, eco)] = part_page(f"Add `{part}` to your project{language}", PARTS[part]["what"], [(part, eco)], patches)
        if len(ecosystems_of(part)) > 1:
            made[f"parts/{part}/README.md"] = choice_page(part)
    for kind in KINDS:
        for eco in ECOSYSTEMS:
            if kind in ECOSYSTEMS[eco]:
                made[f"kinds/{kind}-{eco}.md"] = kind_page(kind, eco, patches)
    for name, data in SETS.items():
        parts = here(data["parts"], None)
        if len(parts) != len(data["parts"]):
            raise Wrong(f"sets/{name}.toml names a part that is not here, or that is not the same for all languages")
        made[f"sets/{name}.md"] = part_page(data["title"], data["what"], parts, patches)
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
    missing = sorted({part for data in KINDS.values() for part in [*data["ticked"], *data["listed"]]} - set(PARTS))
    if missing:
        print(f"named in kinds/ but not here yet, so left out: {', '.join(missing)}")
    return 1 if extra or (check and stale) else 0


if __name__ == "__main__":
    raise SystemExit(main())
