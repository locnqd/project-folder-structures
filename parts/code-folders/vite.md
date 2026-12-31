<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `code-folders` to your project (Vite with React)

Folders for your code, each with a short `README.md` that says what belongs there. They hold no code.

**These are different ways to arrange the same code. Take one of them, or none:**

- [`code-by-feature`](../../parts/code-by-feature/README.md) is for an app where most changes stay inside one feature, such as billing or login.
- `code-folders` is for a small app, or one that follows the examples of its framework.

It adds `src/components/README.md`, `src/lib/README.md` and `src/pages/README.md`. [Read the files first](../../patches/vite/code-folders.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave out only this part. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- A later step may ask you to change a file by hand. Look first with `git ls-files -s NAME`, with the name of that file for `NAME`. It prints nothing for a file that is not saved in Git, and a line that begins with `120000` for a link to another place. Do not change such a file through this page.
- A later step adds files. Does `add` name one with `keep`? It is yours: leave it as it is, and take its name out of the `git` commands of the later steps, unless it is saved in Git, is no link, and you want in it what a step says. A command with no name left? Skip it.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, and `AGENTS.md` if it has `??`, but never `.env`.
- Your code is in `src/`, where the official starter put it. If you moved it, this part does not fit. A line `lib/` in your `.gitignore` would hide your own files in `src/lib/`: take it out first.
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
git -c alias.part='!sh ../project-folder-structures/part.sh' part look vite/code-folders
```

You see:

```text
vite/code-folders at the top folder
  add src/components/README.md
  add src/lib/README.md
  add src/pages/README.md
Nothing was changed.
```

- `keep`: you have a file of that name, and it stays as it is.

**Does it end with `Nothing to add.`?** Then you have these files, or a line says why one is left out. No note is written: skip all other steps.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 4. Add the files

Do not commit yet: step 6 comes first.

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add vite/code-folders
```

You see:

```text
vite/code-folders at the top folder
  add src/components/README.md
  add src/lib/README.md
  add src/pages/README.md
Added. The note is .parts/vite.code-folders.top.toml.
Now run `git commit`.
```

## 5. Change a line in `AGENTS.md`

In `AGENTS.md`, put these rows in the place of the row "Code" in the table under "Where new things go":

```text
| Page | `src/pages/PAGE_NAME.tsx` |
| Component, a piece of a page | `src/components/COMPONENT_NAME.tsx` |
| Other code of the web page | `src/lib/` |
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
git commit -m "Add the files of code-folders"
```

## If something goes wrong

- A line that begins with `stop:` says what to do.
- An error that names `part.sh`, without `stop:`: the folder from step 2 is not at `../project-folder-structures`. Write its real place in the command.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command.
- Did you or your computer stop `add` in the middle? Files may be there with no note. This shows them, with `A` or `??`:

  ```shell
  git status --short --untracked-files=all
  ```

  Choose them and take them out. Write only the names that `add` printed with `add` and that `git status` shows: `add` prints this list before it writes. Is the list gone from your screen, or are you not sure whether you wrote in a file? Then leave that file alone. Any other file is yours. If it shows the note, `.parts/vite.code-folders.top.toml` (with another path, its name holds your path), add that name to both commands too. Then begin again at step 3.

  ```shell
  git add src/components/README.md src/lib/README.md src/pages/README.md
  ```

  ```shell
  git rm -f src/components/README.md src/lib/README.md src/pages/README.md
  ```

## Remove it again

[Check for saved work](#before-you-start). You need the folder from step 2. Has it gone? Do that step again. Is your note `.parts/code-folders.toml`, without a path, or is there no note at all? Then see [Added it without a path?](#added-it-without-a-path).

In the top folder of your project:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part remove vite/code-folders
```

You see:

```text
removed: src/components/README.md
removed: src/lib/README.md
removed: src/pages/README.md
```

A line with `kept` names a file that stays. It is yours. If you do not need it, delete it and run `git add` with its name. A line with `gone already` names a file that is not there any more.

In `AGENTS.md`, put this row in the place of the rows from step 5. A row that you worded yourself stays as you wrote it: then only take out the rows from that step. If you changed it, run `git add AGENTS.md`.

```text
| Code | `src/` |
```

Check the result:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file that was removed and before the note, and `M` before those that you changed. Your own files in these folders stay.

Then:

```shell
git commit -m "Remove the files of code-folders"
```

## Several projects in one repository

Is your project in a folder such as `web`? Write `=web` right behind `vite/code-folders`, in `look`, `add` and `remove`:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look vite/code-folders=web
```

- **Commands that begin with `git`:** run them in the top folder, and write `web/` before each file of your project but `AGENTS.md`.
- **The note** is then `.parts/vite.code-folders.web.toml`.
- **Rows for `AGENTS.md`:** write `web/` before each file or folder in them.

## Added it without a path?

Older pages of this collection added these files with `git apply`. Then your note is `.parts/code-folders.toml`, without a path, and `part remove` does not read it. Take the files out with Git, after you [check for saved work](#before-you-start). Are they inside a folder of your project, such as `web/`? Then write `web/` before each name in the commands below.

In the top folder of your project, first look whether anybody changed one of them. This only reads:

```shell
git --no-pager log --oneline --name-only -- src/components/README.md src/lib/README.md src/pages/README.md
```

A name that you see more than once was changed by somebody. A name that you do not see is not saved, or not there.

Take out of the next command each such name, and each file in which you or anybody else wrote: Git would delete that file. The note stays in the command.

**No `.parts/code-folders.toml`?** Older pages told some readers to leave it out. Then leave it out of the command, and also each file that you had before you took these: it is yours. No name left? Then skip the command.

```shell
git rm src/components/README.md src/lib/README.md src/pages/README.md .parts/code-folders.toml
```

In `AGENTS.md`, put this row in the place of the rows from step 5. A row that you worded yourself stays as you wrote it: then only take out the rows from that step. If you changed it, run `git add AGENTS.md`.

```text
| Code | `src/` |
```

Then:

```shell
git commit -m "Remove the files of code-folders"
```

`.parts/vite.code-folders.top.toml` is a note of what you took. No credit needed ([MIT-0](../../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
