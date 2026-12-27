<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `docs-user` to your project

Pages for people who use your project: a list, a first page that leads to a first result, and a table that says where a new page goes.

It adds `docs/user/README.md` and `docs/user/getting-started.md`. [Read the files first](../../patches/docs-user.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave out only this part. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, and `AGENTS.md` if it has `??`, but never `.env`.

## 1. Go to the top folder of your project

Open a terminal, the window where you type commands. Go to your project and run:

```shell
git rev-parse --show-prefix
```

You see an empty line. If not, go to the folder above and repeat.

## 2. Download the parts next to your project

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

If it says `already exists`, write any name that is not taken yet, such as `../template-draft-2`, here and in all later commands.

## 3. See what will be added

This changes nothing:

```shell
git --git-dir=.git apply --index --check --summary ../template-draft/patches/docs-user.patch
```

You see:

```text
 create mode 100644 .parts/docs-user.toml
 create mode 100644 docs/user/README.md
 create mode 100644 docs/user/getting-started.md
```

**Stop if you see `error`, or no lines.** See [If something goes wrong](#if-something-goes-wrong). If a folder of yours is a link, the files land where it leads.

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/docs-user.patch
```

This prints nothing.

## 5. Add to `AGENTS.md`

In `AGENTS.md`, add this row at the end of the table under "Where new things go":

```text
| A page for people who use the project | `docs/user/`, see its README |
```

No such table? Say the same in your own words. No `AGENTS.md`? Skip this step.

Then run:

```shell
git add AGENTS.md
```

## 6. Fill in the blanks

This shows where your own words belong:

```shell
git grep FILL_ME_IN -- docs/user/README.md docs/user/getting-started.md
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Then choose your changes, without a file that you left out:

```shell
git add docs/user/README.md docs/user/getting-started.md
```

## 7. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file from step 3, and `A` or `M` before `AGENTS.md` if you changed it.

Commit only these files.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. Keep your own page. Copy only what it lacks.

  To take the other files of this part, leave out that file and the note in `.parts/`, for example:

  ```shell
  git --git-dir=.git apply --index --exclude=docs/user/README.md --exclude=.parts/docs-user.toml ../template-draft/patches/docs-user.patch
  ```
- `'--index' outside a repository`: this is not the top folder of a Git repository.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and repeat.

## Remove it again

In the top folder of your project, [check for saved work](#before-you-start). You need the unchanged folder from step 2.

```shell
git --git-dir=.git apply --index --reverse --exclude=docs/user/README.md --exclude=docs/user/getting-started.md ../template-draft/patches/docs-user.patch
```

This prints nothing. If you left out a file, write the same `--exclude` words after `--index`.

Take the row with `docs/user/` out of `AGENTS.md`. If you changed it, run `git add AGENTS.md`.

Then:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each other file, and `M` before those that you changed. `docs/user/README.md` and `docs/user/getting-started.md` may hold your own words, so they stay. To take them out too, run `git rm docs/user/README.md docs/user/getting-started.md`. Then commit.

**If you see `error`, nothing was removed:** a file has changed. Remove the files by hand.

Several projects in one repository? Add this part once, at the top. `.parts/docs-user.toml` is a note of what you took. No credit needed ([MIT-0](../../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
