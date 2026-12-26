"""Write the patches and all pages. With --check, fail if one is out of date.

Read by hand: parts/<part>/part.toml and its files, ecosystems/<name>.toml, kinds/<kind>.toml.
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
KINDS = {path.stem: load(path) for path in sorted((ROOT / "kinds").glob("*.toml"))}
PARTS = {path.parent.name: load(path) for path in sorted((ROOT / "parts").glob("*/part.toml"))}


def values(eco: str) -> dict[str, str]:
    """What the markers stand for in one ecosystem."""
    data = ECOSYSTEMS[eco]
    names = {"install": "Install", "run": "Run a file", "test": "Test", "check": "Check the types", "build": "Build"}
    places = {"code": "Code", "tests": "Test", "examples": "Runnable example"}
    return {
        **data["commands"], **data["places"], "name": data["name"],
        "test_tool": data["test_tool"]["name"], "test_tool_add": data["test_tool"]["add"],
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


def ecosystems_of(part: str) -> list[str | None]:
    """The ecosystems that have a patch of their own for this part, or [None] for one patch for all."""
    folder = ROOT / "parts" / part
    marked = any(b"<<" in path.read_bytes() and MARKER.search(path.read_text(encoding="utf-8")) for path, _ in sources(part).values())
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
            place(name, mode, fill(data.decode(), eco, f"parts/{part}: {name}").encode() if b"<<" in data and eco else data)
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


FREE = f"The files are yours. You need not name or credit this collection ([MIT-0]({{}}LICENSE)). [See when the commands last passed]({RUNS}) on Windows, macOS and Linux; they run every Monday."
CLONED = f"- `destination path '{NEAR}' already exists`: you downloaded the parts before. Get the newest ones with `git -C {NEAR} pull`, then go on with the next step."
OUTSIDE = "- `'--index' outside a repository`: you are not in the top folder of your project, or it is not a Git repository yet. Nothing was added."


def shared_steps(items: list[dict]) -> list[str]:
    lines = []
    for item in items:
        if item["under"]:
            lines += [
                f"In `{item['file']}`: if the file has a table under \"{item['under']}\", add this row to it:", "", *text(item["add"]),
                "If there is no such table, or no such file, add this at the end of the file. Create the file if you need to:", "",
                *text(f"## {item['under']}", "", *item["head"], item["add"]),
            ]
        else:
            lines += [f"In `{item['file']}`: add this at the end. Create the file if you do not have it:", "", *text(item["add"])]
    return lines


def blanks(patch: bytes) -> bool:
    return b"FILL_ME_IN" in patch


def part_page(part: str, eco: str | None, patch: bytes) -> bytes:
    """The page that says how to add one part. Everything in it comes from part.toml and the files."""
    data = PARTS[part]
    say = lambda key: fill(data.get(key, ""), eco, f"parts/{part}/part.toml")  # noqa: E731
    near, files = f"{NEAR}/{patch_name(part, eco)}", placed(patch)
    own = [name for name, _ in files if not name.startswith(".parts/")]
    language = f" ({ECOSYSTEMS[eco]['name']})" if eco else ""
    where = {
        "root": "In a repository with several projects, add it once, at the top.",
        "package": "In a repository with several projects, stay in the top folder and write `--directory=packages/ui` after `--index` in every command. Use the folder of your own project.",
    }[data["place"]]
    lines = [
        MADE.format("part.toml"), f"# Add `{part}` to your project{language}", "", say("what"), "",
        f"It adds {', '.join(f'`{name}`' for name in own)}. [Read the files first](../../{patch_name(part, eco)}): each line that starts with `+` lands in your project.", "",
        "Starting from nothing? Use a page from [Start a new project](../../README.md#start-a-new-project). The commands are the same in PowerShell, bash and zsh.", "",
        "**Coding agents:** run these commands as they are. Ask the user before you change a file that exists. Commit only if the user told you to.", "",
        "## Before you start", "", "- `git --version` shows a version number. This means that Git is installed.",
        "- `git status` shows no changes of yours that are not committed.", *([f"- {say('needs')}"] if data["needs"] else []), "",
        "## 1. Go to the top folder of your project", "", "Open a terminal, the window where you type commands. Go to your project and run:", "",
        *shell("git rev-parse --show-prefix"), "You see an empty line. If you see the name of a folder, go up until the line is empty.", "",
        "## 2. Download the parts next to your project", "", "Skip this step if you did it before.", "", *shell(f"git clone {SOURCE} {NEAR}"),
        "## 3. See what will be added", "", "This changes nothing:", "", *shell(f"{APPLY} --check --summary {near}"),
        "You see:", "", *text(*[f" create mode {mode} {name}" for name, mode in files]), "**Stop if you see `error`, or no lines at all.**", "",
        "## 4. Add the files", "", "This prints nothing. That is normal.", "", *shell(f"{APPLY} {near}"),
    ]
    step = 5
    if data["shared"]:
        lines += [f"## {step}. Add lines to files that you share", "", "Your project may have these files already, so you add the lines yourself.", "", *shared_steps(data["shared"])]
        step += 1
    if blanks(patch):
        lines += [f"## {step}. Fill in the blanks", "", "Some words only you know. This shows where they belong:", "", *shell("git grep --untracked FILL_ME_IN"), "Replace each `FILL_ME_IN` and the hint after it with your own words. Run the command again, until it prints nothing.", ""]
        step += 1
    lines += [f"## {step}. Check the result", "", *shell("git status --short"), "You see the files from step 3, each with `A` in front. `A` means added: the file is part of your next commit.", ""]
    if data["check"]:
        lines += ["Then run:", "", *shell(say("check")), "It ends without an error.", ""]
    lines += ["## If something goes wrong", "", f"- `already exists in working directory` or `already exists in index`: you have a file with that name. Your file stays as it is. {say('exists')}".rstrip(), ""]
    if len(own) > 1:
        lines += ["  To take the other files of this part, leave that file out, for example:", "", *[f"  {line}" if line else "" for line in shell(f"{APPLY} --exclude={own[0]} {near}")]]
    lines += [
        OUTSIDE, CLONED, "",
        "## Remove it again", "", *shell(f"{APPLY} --reverse {near}"),
        "If you changed one of the files, this fails and removes nothing. Delete the files yourself. Their names are in " + f"`.parts/{part}.toml`.", "",
        "## Good to know", "", f"- {where}", f"- `.parts/{part}.toml` is a note of what you took and in which version. No tool needs it. You can delete it.", f"- {FREE.format('../../')}", "",
    ]
    return "\n".join(lines).encode()


def choice_page(part: str) -> bytes:
    """The way from the folder of a part to the page for one ecosystem."""
    lines = [MADE.format("part.toml"), f"# Add `{part}` to your project", "", fill(PARTS[part]["what"], None, part), "", "Choose your language:", ""]
    return "\n".join([*lines, *[f"- [{ECOSYSTEMS[eco]['name']}]({eco}.md)" for eco in ecosystems_of(part) if eco], ""]).encode()


def kind_parts(kind: str, eco: str) -> tuple[list[tuple[str, str | None]], list[tuple[str, str | None]]]:
    """The parts of a kind that exist for this ecosystem: ticked beforehand, and only listed."""
    def here(names: list[str]) -> list[tuple[str, str | None]]:
        return [(part, eco if eco in ecosystems_of(part) else None) for part in names if part in PARTS and ({eco, None} & set(ecosystems_of(part)))]
    return here(KINDS[kind]["ticked"]), here(KINDS[kind]["listed"])


def kind_page(kind: str, eco: str, patches: dict[tuple[str, str | None], bytes]) -> bytes:
    data, ecosystem = KINDS[kind], ECOSYSTEMS[eco]
    ticked, listed = kind_parts(kind, eco)
    near = lambda part: f"{NEAR}/{patch_name(*part)}"  # noqa: E731
    summary = [f" create mode {mode} {name}" for part in ticked for name, mode in placed(patches[part])]
    row = lambda part, mark: f"- [{mark}] [`{part[0]}`](../parts/{part[0]}/{f'{eco}.md' if part[1] else 'README.md'}): " + fill(PARTS[part[0]]["what"], eco, part[0]) + " Files: " + ", ".join(f"`{name}`" for name, _ in placed(patches[part]) if not name.startswith(".parts/")) + "."  # noqa: E731
    lines = [
        MADE.format(f"kinds/{kind}.toml or ecosystems/{eco}.toml"), f"# {fill(data['title'], eco, kind)}", "", data["what"], "",
        "Already have a project? Take single parts from the [list](../README.md#parts). The commands on this page are the same in PowerShell, bash and zsh.", "",
        "**Coding agents:** show the user the list below and ask for the name of the project and the parts. Create, download and install nothing before the answer. Run the commands as they are. Ask for the words in step 5, do not make them up. Commit only if the user told you to.", "",
        "## Choose your parts", "", "No part is required. The ones with a tick are in the commands below. You can leave out each of them, and add or remove one later.", "",
        *[row(part, "x") for part in ticked], *[row(part, " ") for part in listed], "",
        "## Before you start", "", "- `git --version` shows a version number. This means that Git is installed.", *[f"- {line}" for line in ecosystem["before"]], "",
        "## 1. Create the project", "",
        "Open a terminal, the window where you type commands. Go to the folder where you keep your projects. Write the name of your own project instead of `my-project`.", "",
    ]
    for item in ecosystem[kind]["start"]:
        lines += [item["say"], "", *shell(item["run"])]
    lines += [*[f"- {note}" for note in ecosystem[kind]["notes"]], ""]
    lines += [
        "## 2. Download the parts next to your project", "", *shell(f"git clone {SOURCE} {NEAR}"),
        "## 3. See what will be added", "", "This changes nothing. The command holds the parts with a tick:", "", *shell(f"{APPLY} --check --summary {' '.join(map(near, ticked))}"),
        "- To leave a part out, delete its name, here and in step 4.",
    ]
    if listed:
        lines += ["- To take one more, put a space and its name at the end, here and in step 4:", "", *[f"  {line}" for line in text(*map(near, listed))[:-1]]]
    lines += [
        "", "With the parts as they are, you see:", "", *text(*summary), "Files in `.parts/` are notes of what you took. No tool needs them.", "",
        "**Stop if you see `error`, or no lines at all.** Look under [If something goes wrong](#if-something-goes-wrong).", "",
        "## 4. Add the files", "", "This prints nothing. That is normal.", "", *shell(f"{APPLY} {' '.join(map(near, ticked))}"),
    ]
    shared = [(part, item) for part in [*ticked, *listed] for item in PARTS[part[0]]["shared"]]
    lines += ["## 5. Fill in the blanks", "", "Some words only you know. This shows where they belong:", "", *shell("git grep --untracked FILL_ME_IN"), "Replace each `FILL_ME_IN` and the hint after it with your own words. Run the command again, until it prints nothing.", ""]
    for part, item in shared:
        lines += [f"Only if you took `{part[0]}`:", "", *shared_steps([item])]
    lines += [
        "## 6. Check the result", "", *shell(ecosystem["commands"]["test"]),
        f"You see `{ecosystem['test_tool']['passed']}`. Your project is ready. If you took no part with a test, you see that there are no tests. That is fine too.", "",
        "## If something goes wrong", "",
        "- `already exists in working directory`: you have a file with that name. Leave that part out, or open its page from the list above.",
        OUTSIDE + " Do step 1 in a folder that is not inside another Git repository.", CLONED, "",
        "## Next", "", "Optional: save everything as your first commit. A commit is a saved state that you can go back to.", "", *shell("git add --all"), *shell('git commit -m "Start the project"'),
        "Optional: delete the folder `template-draft` next to your project. You need it again only to add or remove a part.", "",
        "## Good to know", "", f"- {FREE.format('../')}", "",
    ]
    return "\n".join(lines).encode()


def front_page(patches: dict[tuple[str, str | None], bytes]) -> bytes:
    """README.md with its two tables renewed."""
    page = (ROOT / "README.md").read_text(encoding="utf-8")
    kinds = ["| You want to build | Open |", "|---|---|"]
    for kind, data in KINDS.items():
        kinds.append(f"| {data['choose']} | " + ", ".join(f"[{ECOSYSTEMS[eco]['name']}](kinds/{kind}-{eco}.md)" for eco in ECOSYSTEMS if kind in ECOSYSTEMS[eco]) + " |")
    parts = ["| Part | What you get | Files |", "|---|---|---|"]
    for part, data in PARTS.items():
        files = {name: None for eco in ecosystems_of(part) for name, _ in placed(patches[part, eco]) if not name.startswith(".parts/")}
        parts.append(f"| [`{part}`](parts/{part}/README.md) | {data['what']} | {'<br>'.join(f'`{name}`' for name in files)} |")
    for name, table in (("kinds", kinds), ("parts", parts)):
        start, end = f"<!-- {name}: written by tools/build.py -->\n", f"<!-- end of {name} -->"
        if start not in page or end not in page:
            raise Wrong(f"README.md lost its marks for the table {name}")
        page = page.partition(start)[0] + start + "\n".join(table) + "\n" + end + page.partition(end)[2]
    return page.encode()


def targets() -> dict[str, bytes]:
    """Every file that this script writes."""
    check_tracked()
    patches = {(part, eco): build(part, eco) for part in PARTS for eco in ecosystems_of(part)}
    made = {patch_name(*key): patch for key, patch in patches.items()}
    for part, eco in patches:
        made[f"parts/{part}/{eco or 'README'}.md"] = part_page(part, eco, patches[part, eco])
        if eco:
            made[f"parts/{part}/README.md"] = choice_page(part)
    for kind in KINDS:
        for eco in ECOSYSTEMS:
            if kind in ECOSYSTEMS[eco]:
                made[f"kinds/{kind}-{eco}.md"] = kind_page(kind, eco, patches)
    return {**made, "README.md": front_page(patches)}


def main() -> int:
    check = "--check" in sys.argv[1:]
    try:
        made = targets()
    except Wrong as error:
        print(f"error: {error}")
        return 1
    stale = [name for name, data in made.items() if not (ROOT / name).exists() or (ROOT / name).read_bytes() != data]
    old = [path.relative_to(ROOT).as_posix() for top in ("patches", "kinds", "parts") for path in (ROOT / top).rglob("*") if path.suffix in (".patch", ".md") and not re.match(r"parts/[^/]+/files", path.relative_to(ROOT).as_posix())]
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
