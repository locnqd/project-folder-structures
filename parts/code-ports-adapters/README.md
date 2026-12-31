<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `code-ports-adapters` to your project (FastAPI)

For FastAPI: the rules of your app stay apart from its database and other outside services, so you can exchange one, or test the rules without it. The folders have a short `README.md` each and hold no code.

**These are different ways to arrange the same code. Take one of them, or none:**

- [`code-by-feature`](../../parts/code-by-feature/README.md) is for an app where most changes stay inside one feature, such as billing or login.
- [`code-folders`](../../parts/code-folders/README.md) is for a small app, or one that follows the examples of its framework.
- `code-ports-adapters` is for a FastAPI app whose database or outside services may be exchanged.

It adds `adapters/README.md`, `adapters/__init__.py`, `core/README.md`, `core/__init__.py`, `ports/README.md` and `ports/__init__.py`. [Read the files first](../../patches/fastapi/code-ports-adapters.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave out only this part. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- A later step may ask you to change a file by hand. Look first with `git ls-files -s NAME`, with the name of that file for `NAME`. It prints nothing for a file that is not saved in Git, and a line that begins with `120000` for a link to another place. Do not change such a file through this page.
- A later step adds files. Does `add` name one with `keep`? It is yours: leave it as it is, and take its name out of the `git` commands of the later steps, unless it is saved in Git, is no link, and you want in it what a step says. A command with no name left? Skip it.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, and `AGENTS.md` if it has `??`, but never `.env`.
- Your code is in `main.py`, where the official starter put it, and you have no file `core.py`, `ports.py` or `adapters.py`: Python would load our folder instead.
- Several projects in one repository? See [how the commands change](#several-projects-in-one-repository).

## 1. Go to the top folder of your project

Open a terminal, the window where you type commands. Go to your project and run:

```shell
git rev-parse --show-prefix
```

You see an empty line. If not, go to the folder above and repeat.

## 2. Download the parts next to your project

```shell
git clone https://github.com/locnqd/project-folder-structures ../project-folder-structures
```

If it says `already exists`, write any name that is not taken yet, such as `../project-folder-structures-2`, here and in all later commands.

The commands below run the script [`part.sh`](../../part.sh) from that folder. It uses Git and the tools that come with Git. You can read it first. On Windows, one of them can take half a minute.

## 3. See what will be added

This changes nothing:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look fastapi/code-ports-adapters
```

You see:

```text
fastapi/code-ports-adapters at the top folder
  add adapters/README.md
  add adapters/__init__.py
  add core/README.md
  add core/__init__.py
  add ports/README.md
  add ports/__init__.py
Nothing was changed.
```

- `keep`: you have a file of that name, and it stays as it is.

**Does it end with `Nothing to add.`?** Then you have these files, or a line says why one is left out. No note is written: skip all other steps.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 4. Add the files

Do not commit yet: step 6 comes first.

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add fastapi/code-ports-adapters
```

You see:

```text
fastapi/code-ports-adapters at the top folder
  add adapters/README.md
  add adapters/__init__.py
  add core/README.md
  add core/__init__.py
  add ports/README.md
  add ports/__init__.py
Added. The note is .parts/fastapi.code-ports-adapters.top.toml.
Now run `git commit`.
```

## 5. Change a line in `AGENTS.md`

In `AGENTS.md`, put these rows in the place of the row "Code" in the table under "Where new things go":

```text
| Rule of the app | `core/`, which never imports from `adapters/` |
| What the rules need from outside | `ports/`, without the code that does it |
| API route, or code for one database or service | `adapters/`, and `main.py` connects it |
```

A row that you worded yourself stays as you wrote it: add these below it. No such row? Say the same in your own words. No `AGENTS.md`? Skip this step.

Then run:

```shell
git add AGENTS.md
```

## 6. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file on a line that begins with `add` and before the note, and `A` or `M` before `AGENTS.md` if you changed it.

Save them in Git:

```shell
git commit -m "Add the files of code-ports-adapters"
```

## If something goes wrong

- A line that begins with `stop:` says what to do.
- An error that names `part.sh`, without `stop:`: the folder from step 2 is not at `../project-folder-structures`. Write its real place in the command.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command.
- Did you or your computer stop `add` in the middle? Files may be there with no note. This shows them, with `A` or `??`:

  ```shell
  git status --short --untracked-files=all
  ```

  Choose them and take them out. Write only the names that `add` printed with `add` and that `git status` shows: `add` prints this list before it writes. Is the list gone from your screen, or are you not sure whether you wrote in a file? Then leave that file alone. Any other file is yours. If it shows the note, `.parts/fastapi.code-ports-adapters.top.toml` (with another path, its name holds your path), add that name to both commands too. Then begin again at step 3.

  ```shell
  git add adapters/README.md adapters/__init__.py core/README.md core/__init__.py ports/README.md ports/__init__.py
  ```

  ```shell
  git rm -f adapters/README.md adapters/__init__.py core/README.md core/__init__.py ports/README.md ports/__init__.py
  ```

## Remove it again

[Check for saved work](#before-you-start). You need the folder from step 2. Has it gone? Do that step again. Is your note `.parts/code-ports-adapters.toml`, without a path, or is there no note at all? Then see [Added it without a path?](#added-it-without-a-path).

In the top folder of your project:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part remove fastapi/code-ports-adapters
```

You see:

```text
kept, because your own code may need it: adapters/__init__.py
kept, because your own code may need it: core/__init__.py
kept, because your own code may need it: ports/__init__.py
removed: adapters/README.md
removed: core/README.md
removed: ports/README.md
```

A line with `kept` names a file that stays. It is yours. If you do not need it, delete it and run `git add` with its name. A line with `gone already` names a file that is not there any more.

In `AGENTS.md`, put this row in the place of the rows from step 5. A row that you worded yourself stays as you wrote it: then only take out the rows from that step. If you changed it, run `git add AGENTS.md`.

```text
| Code | `main.py` |
```

Check the result:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file that was removed and before the note, and `M` before those that you changed. Your own files in these folders stay.

Then:

```shell
git commit -m "Remove the files of code-ports-adapters"
```

## Several projects in one repository

Is your project in a folder such as `api`? Write `=api` right behind `fastapi/code-ports-adapters`, in `look`, `add` and `remove`:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look fastapi/code-ports-adapters=api
```

- **Commands that begin with `git`:** run them in the top folder, and write `api/` before each file of your project but `AGENTS.md`.
- **The note** is then `.parts/fastapi.code-ports-adapters.api.toml`.
- **Rows for `AGENTS.md`:** write `api/` before each file or folder in them.

## Added it without a path?

Older pages of this collection added these files with `git apply`. Then your note is `.parts/code-ports-adapters.toml`, without a path, and `part remove` does not read it. Take the files out with Git, after you [check for saved work](#before-you-start). Are they inside a folder of your project, such as `api/`? Then write `api/` before each name in the commands below.

In the top folder of your project, first look whether anybody changed one of them. This only reads:

```shell
git --no-pager log --oneline --name-only -- adapters/README.md core/README.md ports/README.md
```

A name that you see more than once was changed by somebody. A name that you do not see is not saved, or not there.

Take out of the next command each such name, and each file in which you or anybody else wrote: Git would delete that file. The note stays in the command.

**No `.parts/code-ports-adapters.toml`?** Older pages told some readers to leave it out. Then leave it out of the command, and also each file that you had before you took these: it is yours. No name left? Then skip the command.

```shell
git rm adapters/README.md core/README.md ports/README.md .parts/code-ports-adapters.toml
```

`adapters/__init__.py`, `core/__init__.py` and `ports/__init__.py` are not in the command either: your own code may need them.

In `AGENTS.md`, put this row in the place of the rows from step 5. A row that you worded yourself stays as you wrote it: then only take out the rows from that step. If you changed it, run `git add AGENTS.md`.

```text
| Code | `main.py` |
```

Then:

```shell
git commit -m "Remove the files of code-ports-adapters"
```

`.parts/fastapi.code-ports-adapters.top.toml` is a note of what you took. No credit needed ([MIT-0](../../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
