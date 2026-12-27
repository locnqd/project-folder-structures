<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `docs-user-diataxis` to your project

Four folders in `docs/user/` for people who use your project: lessons, steps, facts and explanations, instead of one pile of pages. The method is [Diátaxis](https://diataxis.fr/).

It adds `docs/user/explanation/README.md`, `docs/user/how-to/README.md`, `docs/user/reference/README.md` and `docs/user/tutorials/README.md`. [Read the files first](../../patches/docs-user-diataxis.patch): lines with `+` land in your project.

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

Do you want only this part? Skip this step, and [download one file](#only-this-part).

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

If it says `already exists`, write any name that is not taken yet, such as `../template-draft-2`, here and in all later commands.

## Only this part?

Skip step 2. Make a new folder:

```shell
mkdir ../template-draft-docs-user-diataxis
```

**Stop if you see an error:** the name is taken. Write another one, here and in all later commands.

Download one file into it. On Windows, write `curl.exe` instead of `curl`:

```shell
curl -fsSL -o ../template-draft-docs-user-diataxis/docs-user-diataxis.patch https://raw.githubusercontent.com/nguyenquocduyloc/template-draft/main/patches/docs-user-diataxis.patch
```

This prints nothing. **Stop if you see an error:** the file may be cut off. Delete that new folder and begin this section again.

In all later commands, write `../template-draft-docs-user-diataxis/docs-user-diataxis.patch` instead of `../template-draft/patches/docs-user-diataxis.patch`. Keep the file: you need it to remove this part.

## 3. See what will be added

This looks whether the files fit, and changes nothing:

```shell
git --git-dir=.git apply --index --check ../template-draft/patches/docs-user-diataxis.patch
```

This prints nothing.

This shows them, and changes nothing:

```shell
git --git-dir=.git apply --check --summary ../template-draft/patches/docs-user-diataxis.patch
```

You see:

```text
 create mode 100644 .parts/docs-user-diataxis.toml
 create mode 100644 docs/user/explanation/README.md
 create mode 100644 docs/user/how-to/README.md
 create mode 100644 docs/user/reference/README.md
 create mode 100644 docs/user/tutorials/README.md
```

**Stop if you see `error`, or no list.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/docs-user-diataxis.patch
```

This prints nothing.

## 5. Add to `AGENTS.md`

In `AGENTS.md`, add this row at the end of the table under "Where new things go":

```text
| For people who use the project: a lesson, the steps to a goal, facts to look up, or how something works | `tutorials/`, `how-to/`, `reference/` or `explanation/` in `docs/user` |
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

You see a single `A`, for added, before each file from step 3, and `A` or `M` before `AGENTS.md` if you changed it.

Commit only these files.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. Keep your own page.

  To take the other files of this part, leave out that file and the note in `.parts/`. First look again, for example:

  ```shell
  git --git-dir=.git apply --index --check --exclude=docs/user/explanation/README.md --exclude=.parts/docs-user-diataxis.toml ../template-draft/patches/docs-user-diataxis.patch
  ```

  This prints nothing. Then:

  ```shell
  git --git-dir=.git apply --check --summary --exclude=docs/user/explanation/README.md --exclude=.parts/docs-user-diataxis.toml ../template-draft/patches/docs-user-diataxis.patch
  ```

  You see only the other files. Stop if you see `error`. Then add them:

  ```shell
  git --git-dir=.git apply --index --exclude=docs/user/explanation/README.md --exclude=.parts/docs-user-diataxis.toml ../template-draft/patches/docs-user-diataxis.patch
  ```
- `No valid patches in input`: the downloaded file is not a part. Delete its new folder and [download it again](#only-this-part).
- `is beyond a symbolic link`: a folder of yours is a link to another place, and Git could overwrite files there. Do not go on. This needs a real folder with that name.
- `'--index' outside a repository`: this is not the top folder of a Git repository.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and begin again at step 3.

## Remove it again

In the top folder of your project, [check for saved work](#before-you-start). You need the unchanged folder from step 2, or the `.patch` file that you kept.

```shell
git --git-dir=.git apply --index --reverse ../template-draft/patches/docs-user-diataxis.patch
```

This prints nothing. If you left out a file, write the same `--exclude` words after `--index`.

Take the row "For people who use the project: a lesson, the steps to a goal, facts to look up, or how something works" with `For people who use the project:` out of `AGENTS.md`. If you changed it, run `git add AGENTS.md`.

Then:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file, and `M` before those that you changed. Then commit.

**If you see `error`, nothing was removed:** you have changed a file of this part. Keep each file that holds words of your own. Delete by hand the others that the next command names. Then run it, without a file that you left out, and go on after the first command:

```shell
git add docs/user/explanation/README.md docs/user/how-to/README.md docs/user/reference/README.md docs/user/tutorials/README.md .parts/docs-user-diataxis.toml
```

Several projects in one repository? Add this part once, at the top. `.parts/docs-user-diataxis.toml` is a note of what you took. No credit needed ([MIT-0](../../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
