<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `handlers-folder` to your project (Python, a program with `main.py`)

For a service in Python: a folder `handlers/` for what your program does when a message or an event comes in, with a short `README.md`. It holds no code.

It adds `handlers/README.md`. [Read the files first](../../patches/python-app/handlers-folder.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave out only this part. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- A later step may ask you to change a file by hand. Look first with `git ls-files -s NAME`, with the name of that file for `NAME`. It prints nothing for a file that is not saved in Git, and a line that begins with `120000` for a link to another place. Do not change such a file through this page.
- A later step adds files. Does `add` name one with `keep`? It is yours: leave it as it is, and take its name out of the `git` commands of the later steps, unless it is saved in Git, is no link, and you want in it what a step says. A command with no name left? Skip it.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, and `AGENTS.md` if it has `??`, but never `.env`.
- You have no file `handlers.py`: Python would load that file, and not the folder.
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
git -c alias.part='!sh ../project-folder-structures/part.sh' part look python-app/handlers-folder
```

You see:

```text
python-app/handlers-folder at the top folder
  add handlers/README.md
Nothing was changed.
```

- `keep`: you have a file of that name, and it stays as it is.

**Does it end with `Nothing to add.`?** Then you have these files, or a line says why one is left out. No note is written: skip all other steps.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 4. Add the files

Do not commit yet: step 6 comes first.

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add python-app/handlers-folder
```

You see:

```text
python-app/handlers-folder at the top folder
  add handlers/README.md
Added. The note is .parts/python-app.handlers-folder.top.toml.
Now run `git commit`.
```

## 5. Add to `AGENTS.md`

In `AGENTS.md`, add this row at the end of the table under "Where new things go":

```text
| What happens when a message or an event comes in | `handlers/TOPIC.py` |
```

No such table? Say the same in your own words. No `AGENTS.md`? Skip this step.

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
git commit -m "Add the files of handlers-folder"
```

## If something goes wrong

- A line that begins with `stop:` says what to do.
- An error that names `part.sh`, without `stop:`: the folder from step 2 is not at `../project-folder-structures`. Write its real place in the command.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command.
- Did you or your computer stop `add` in the middle? Files may be there with no note. This shows them, with `A` or `??`:

  ```shell
  git status --short --untracked-files=all
  ```

  Choose them and take them out. Write only the names that `add` printed with `add` and that `git status` shows: `add` prints this list before it writes. Is the list gone from your screen, or are you not sure whether you wrote in a file? Then leave that file alone. Any other file is yours. If it shows the note, `.parts/python-app.handlers-folder.top.toml` (with another path, its name holds your path), add that name to both commands too. Then begin again at step 3.

  ```shell
  git add handlers/README.md
  ```

  ```shell
  git rm -f handlers/README.md
  ```

## Remove it again

[Check for saved work](#before-you-start). You need the folder from step 2. Has it gone? Do that step again.

In the top folder of your project:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part remove python-app/handlers-folder
```

You see:

```text
removed: handlers/README.md
```

A line with `kept` names a file that stays. It is yours. If you do not need it, delete it and run `git add` with its name. A line with `gone already` names a file that is not there any more.

Take the row "What happens when a message or an event comes in" with `handlers/` out of `AGENTS.md`. If you changed it, run `git add AGENTS.md`.

Check the result:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file that was removed and before the note, and `M` before those that you changed. Your own files in this folder stay.

Then:

```shell
git commit -m "Remove the files of handlers-folder"
```

## Several projects in one repository

Is your project in a folder such as `packages/ui`? Write `=packages/ui` right behind `python-app/handlers-folder`, in `look`, `add` and `remove`:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look python-app/handlers-folder=packages/ui
```

- **Commands that begin with `git`:** run them in the top folder, and write `packages/ui/` before each file of your project, but not before a file in the top folder, such as the lock file of a workspace.
- **The note** is then `.parts/python-app.handlers-folder.packages.ui.toml`.

`.parts/python-app.handlers-folder.top.toml` is a note of what you took. No credit needed ([MIT-0](../../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
