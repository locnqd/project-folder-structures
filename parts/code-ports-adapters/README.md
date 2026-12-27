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

Do you want only this part? Skip this step, and [download one file](#only-this-part).

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

If it says `already exists`, write any name that is not taken yet, such as `../template-draft-2`, here and in all later commands.

## Only this part?

Skip step 2. Make a new folder:

```shell
mkdir ../template-draft-fastapi-code-ports-adapters
```

**Stop if you see an error:** the name is taken. Write another one, here and in all later commands.

Download one file into it. On Windows, write `curl.exe` instead of `curl`:

```shell
curl -fsSL -o ../template-draft-fastapi-code-ports-adapters/code-ports-adapters.patch https://raw.githubusercontent.com/nguyenquocduyloc/template-draft/main/patches/fastapi/code-ports-adapters.patch
```

This prints nothing. **Stop if you see an error:** the file may be cut off. Delete that new folder and begin this section again.

In all later commands, write `../template-draft-fastapi-code-ports-adapters/code-ports-adapters.patch` instead of `../template-draft/patches/fastapi/code-ports-adapters.patch`. Keep the file: you need it to remove this part.

## 3. See what will be added

This looks whether the files fit, and changes nothing:

```shell
git --git-dir=.git apply --index --check ../template-draft/patches/fastapi/code-ports-adapters.patch
```

This prints nothing.

This shows them, and changes nothing:

```shell
git --git-dir=.git apply --check --summary ../template-draft/patches/fastapi/code-ports-adapters.patch
```

You see:

```text
 create mode 100644 .parts/code-ports-adapters.toml
 create mode 100644 adapters/README.md
 create mode 100644 adapters/__init__.py
 create mode 100644 core/README.md
 create mode 100644 core/__init__.py
 create mode 100644 ports/README.md
 create mode 100644 ports/__init__.py
```

**Stop if you see `error`, or no list.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/fastapi/code-ports-adapters.patch
```

This prints nothing.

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

You see a single `A`, for added, before each file from step 3, and `A` or `M` before `AGENTS.md` if you changed it.

Commit only these files.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. Compare it with [the new one](../../patches/fastapi/code-ports-adapters.patch) and copy what you miss.

  To take the other files of this part, leave out that file and the note in `.parts/`. First look again, for example:

  ```shell
  git --git-dir=.git apply --index --check --exclude=adapters/README.md --exclude=.parts/code-ports-adapters.toml ../template-draft/patches/fastapi/code-ports-adapters.patch
  ```

  This prints nothing. Then:

  ```shell
  git --git-dir=.git apply --check --summary --exclude=adapters/README.md --exclude=.parts/code-ports-adapters.toml ../template-draft/patches/fastapi/code-ports-adapters.patch
  ```

  You see only the other files. Stop if you see `error`. Then add them:

  ```shell
  git --git-dir=.git apply --index --exclude=adapters/README.md --exclude=.parts/code-ports-adapters.toml ../template-draft/patches/fastapi/code-ports-adapters.patch
  ```
- `No valid patches in input`: the downloaded file is not a part. Delete its new folder and [download it again](#only-this-part).
- `is beyond a symbolic link`: a folder of yours is a link to another place, and Git could overwrite files there. Do not go on. This needs a real folder with that name.
- `'--index' outside a repository`: this is not the top folder of a Git repository.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and begin again at step 3.

## Remove it again

In the top folder of your project, [check for saved work](#before-you-start). You need the unchanged folder from step 2, or the `.patch` file that you kept.

```shell
git --git-dir=.git apply --index --reverse --exclude=adapters/__init__.py --exclude=core/__init__.py --exclude=ports/__init__.py ../template-draft/patches/fastapi/code-ports-adapters.patch
```

This prints nothing. If you left out a file, write the same `--exclude` words after `--index`.

**If you see `error`, nothing was removed.** Each line such as `error: FILE_NAME: patch does not apply` names a file that you changed, renamed or deleted. Begin this section again, and write `--exclude=FILE_NAME` after `--index` for each of them, with the name as the error shows it. That file stays yours. If you do not want it, delete it and run `git add` with its name.

In `AGENTS.md`, put this row in the place of the rows from step 5. A row that you worded yourself stays as you wrote it: then only take out the rows from that step. If you changed it, run `git add AGENTS.md`.

```text
| Code | `main.py` |
```

Then:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file that you removed, and `M` before those that you changed. `adapters/__init__.py`, `core/__init__.py` and `ports/__init__.py` stay. An empty one does no harm. Your own files in these folders stay. Then commit.

## Several projects in one repository

Is your project in a folder such as `api`?

- **Commands that begin with `git`:** run them in the top folder, and `mkdir` and `curl` too. Write `--directory=api` after `apply`, and `api/` before each file of your project, but not before the `.patch` file or `AGENTS.md`.
- **Rows for `AGENTS.md`:** write `api/` before each file or folder in them.

For example, the first command of step 3 when you leave out a file:

```shell
git --git-dir=.git apply --directory=api --index --check --exclude=api/adapters/README.md --exclude=api/.parts/code-ports-adapters.toml ../template-draft/patches/fastapi/code-ports-adapters.patch
```

`.parts/code-ports-adapters.toml` is a note of what you took. No credit needed ([MIT-0](../../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
