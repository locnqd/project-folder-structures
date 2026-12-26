"""Write patches/<part>.patch and parts/<part>/README.md. With --check, fail if one is out of date."""

import os
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://github.com/nguyenquocduyloc/template-draft"


def git(*args: str, cwd: Path, env: dict[str, str]) -> bytes:
    return subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True).stdout


def build(part: str) -> bytes:
    """Place the files and a receipt in an empty repository and return the difference."""
    files = ROOT / "parts" / part / "files"
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        config = work.parent / f"{work.name}.config"
        config.write_text("[core]\n\tautocrlf = false\n\tsafecrlf = false\n", encoding="utf-8")
        env = {**os.environ, "GIT_CONFIG_GLOBAL": str(config), "GIT_CONFIG_NOSYSTEM": "1"}
        try:
            git("init", "-q", cwd=work, env=env)
            listed = git("ls-files", "-s", "-z", "--", f"parts/{part}/files", cwd=ROOT, env=os.environ.copy())
            modes = {}
            for line in listed.decode().split("\0"):
                if line:
                    meta, path = line.split("\t", 1)
                    modes[path.removeprefix(f"parts/{part}/files/")] = meta.split()[0]
            for name, mode in modes.items():
                blob = git("hash-object", "-w", "--no-filters", str(files / name), cwd=work, env=env).decode().strip()
                git("update-index", "--add", "--cacheinfo", f"{mode},{blob},{name}", cwd=work, env=env)
            tree = git("write-tree", cwd=work, env=env).decode().strip()
            receipt = work / "receipt"
            lines = [f'part = "{part}"', f'source = "{SOURCE}"', f'version = "{tree}"', "files = ["]
            lines += [f'    "{name}",' for name in sorted(modes)] + ["]", ""]
            receipt.write_bytes("\n".join(lines).encode())
            blob = git("hash-object", "-w", "--no-filters", str(receipt), cwd=work, env=env).decode().strip()
            git("update-index", "--add", "--cacheinfo", f"100644,{blob},.parts/{part}.toml", cwd=work, env=env)
            return git("diff", "--cached", "--binary", "--no-ext-diff", "--no-color", "--default-prefix", cwd=work, env=env)
        finally:
            config.unlink()


def page(part: str) -> bytes:
    """The page that says how to add one part. Everything in it comes from part.toml and the files."""
    data = tomllib.loads((ROOT / "parts" / part / "part.toml").read_text(encoding="utf-8"))
    folder = ROOT / "parts" / part / "files"
    files = sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file() and "__pycache__" not in path.parts)
    patch = f"../template-draft/patches/{part}.patch"
    where = {
        "root": "In a repository with several projects, add it once, at the top.",
        "package": "In a repository with several projects, add `--directory=packages/ui` after `git apply` in steps 3, 4 and in \"Remove it again\". Use the folder of your own project.",
    }[data["place"]]
    lines = [
        "<!-- Written by tools/build.py. Change part.toml, not this page. -->",
        f"# Add `{part}` to your project", "", data["what"], "",
        "Starting from nothing? Use [Start a new package](../../kinds/package.md). The commands are the same in PowerShell, bash and zsh.", "",
        "## Before you start", "",
        "- `git --version` shows a version number. This means that Git is installed.",
        "- `git status` shows no changes of yours that are not committed.",
    ]
    lines += [f"- {data['needs']}"] if data["needs"] else []
    lines += [
        "", "## 1. Go to the top folder of your project", "", "Open a terminal, go to your project and run:", "",
        "```shell", "git rev-parse --show-prefix", "```", "",
        "You see an empty line. If you see the name of a folder, go up until the line is empty.", "",
        "## 2. Download the parts next to your project", "", "Skip this step if you did it before.", "",
        "```shell", f"git clone {SOURCE} ../template-draft", "```", "",
        "## 3. See what will be added", "", "This changes nothing:", "",
        "```shell", f"git apply --check --summary {patch}", "```", "", "You see:", "", "```text",
        *[f" create mode {mode} {name}" for name, mode in listed(part)],
        "```", "", "**Stop if you see `error`, or no lines at all.**", "",
        "## 4. Add the files", "", "This prints nothing. That is normal.", "",
        "```shell", f"git apply {patch}", "```", "",
    ]
    step = 5
    for item in data["shared"]:
        lines += [f"## {step}. Add one line to `{item['file']}`", ""]
        if item["under"]:
            lines += [
                f"Your project has its own `{item['file']}`, so you add this line yourself. If the file has a table under \"{item['under']}\", add this row to it:", "",
                "```text", item["add"], "```", "",
                "If there is no such table, or no such file, add this at the end of the file. Create the file if you need to:", "",
                "```text", f"## {item['under']}", "", *item["head"], item["add"], "```", "",
            ]
        else:
            lines += [f"Your project has its own `{item['file']}`, so you add this line yourself, at the end. Create the file if you do not have it:", "", "```text", item["add"], "```", ""]
        step += 1
    if any("FILL_ME_IN" in path.read_text(encoding="utf-8") for path in folder.rglob("*.md")):
        lines += [f"## {step}. Fill in the blanks", "", "This shows every blank. Replace each `FILL_ME_IN` with your own words, until the command prints nothing:", "", "```shell", "git grep --untracked FILL_ME_IN", "```", ""]
        step += 1
    lines += [f"## {step}. Check the result", "", "```shell", "git status --short -uall", "```", "", "You see the files from step 3, each with `??` in front. `??` means new and not committed yet.", ""]
    if data["check"]:
        lines += ["Then run:", "", "```shell", data["check"], "```", "", "It ends without an error.", ""]
    lines += [
        "## If something goes wrong", "",
        "- `already exists in working directory`: you have a file with that name. Nothing was added. Your file stays as it is. To take the other files of this part, leave that file out, for example:", "",
        "  ```shell", f"  git apply --exclude={files[0]} {patch}", "  ```", "",
        f"  Then compare your file with the one in [`parts/{part}/files`](files) and take over by hand what you need.",
        "- `destination path '../template-draft' already exists`: you downloaded the parts before. Go on with step 3.", "",
        "## Remove it again", "", "```shell", f"git apply --reverse {patch}", "```", "",
        "If you changed one of the files, this fails and removes nothing. Delete the files yourself. Their names are in " + f"`.parts/{part}.toml`.", "",
        "## Good to know", "", f"- {where}", f"- `.parts/{part}.toml` says what you took and in which version. Commit it with the other files.", "",
    ]
    return "\n".join(lines).encode()


def listed(part: str) -> list[tuple[str, str]]:
    """Name and mode of every new file, in the order in which Git prints them."""
    names, name = [], ""
    for line in (ROOT / "patches" / f"{part}.patch").read_text(encoding="utf-8").splitlines():
        if line.startswith("diff --git a/"):
            name = line.rsplit(" b/", 1)[1]
        elif line.startswith("new file mode "):
            names.append((name, line.removeprefix("new file mode ")))
    return names


def main() -> int:
    check = "--check" in sys.argv[1:]
    stale = []
    parts = sorted(path.parent.name for path in (ROOT / "parts").glob("*/part.toml"))
    for part in parts:
        for target, make in ((ROOT / "patches" / f"{part}.patch", build), (ROOT / "parts" / part / "README.md", page)):
            text = make(part)
            if target.exists() and target.read_bytes() == text:
                continue
            stale.append(target.relative_to(ROOT).as_posix())
            if not check:
                target.write_bytes(text)
    known = {f"{part}.patch" for part in parts}
    extra = sorted(path.name for path in (ROOT / "patches").glob("*.patch") if path.name not in known)
    print(f"{len(parts)} parts, {len(stale)} {'out of date' if check else 'written'}: {', '.join(stale) or '-'}")
    if extra:
        print(f"patches without a part: {', '.join(extra)}")
    return 1 if extra or (check and stale) else 0


if __name__ == "__main__":
    raise SystemExit(main())
