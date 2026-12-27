<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `text-check` to your project

Finds dead links between your own Markdown files, and skills that agents cannot load. It fits any project, also one with code. You can run it, and GitHub does so for each pull request and each push to your main branch.

It adds `.github/workflows/text.yml` and `tests/check-text.sh`. [Read the files first](../../patches/text-check.patch): lines with `+` land in your project.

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
mkdir ../template-draft-text-check
```

**Stop if you see an error:** the name is taken. Write another one, here and in all later commands.

Download one file into it. On Windows, write `curl.exe` instead of `curl`:

```shell
curl -fsSL -o ../template-draft-text-check/text-check.patch https://raw.githubusercontent.com/nguyenquocduyloc/template-draft/main/patches/text-check.patch
```

This prints nothing. **Stop if you see an error:** the file may be cut off. Delete that new folder and begin this section again.

In all later commands, write `../template-draft-text-check/text-check.patch` instead of `../template-draft/patches/text-check.patch`. Keep the file: you need it to remove this part.

## 3. See what will be added

This looks whether the files fit, and changes nothing:

```shell
git --git-dir=.git apply --index --check ../template-draft/patches/text-check.patch
```

This prints nothing.

This shows them, and changes nothing:

```shell
git --git-dir=.git apply --check --summary ../template-draft/patches/text-check.patch
```

You see:

```text
 create mode 100644 .github/workflows/text.yml
 create mode 100644 .parts/text-check.toml
 create mode 100644 tests/check-text.sh
```

**Stop if you see `error`, or no list.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/text-check.patch
```

This prints nothing.

## 5. Add to `AGENTS.md`

In `AGENTS.md`, add this row at the end of the table under "Commands":

```text
| Check the links, after `git add` with the names of new files | `git -c 'alias.check=!sh tests/check-text.sh' check` |
```

Does your table have a column "In"? Write `.` there. No such table? Say the same in your own words. No `AGENTS.md`? Skip this step.

Then run:

```shell
git add AGENTS.md
```

## 6. Make it fit your project

In `.github/workflows/text.yml`, write the name of your main branch if it is not called `main` or `master`.

Then choose your changes, without a file that you left out:

```shell
git add .github/workflows/text.yml
```

## 7. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file from step 3, and `A` or `M` before `AGENTS.md` if you changed it.

Then run:

```shell
git -c 'alias.check=!sh tests/check-text.sh' check
```

You see `Nothing is wrong`.

Commit only these files.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. Your project already has a check with that name. Keep it if it looks at your links.

  To take the other files of this part, leave out that file and the note in `.parts/`. First look again, for example:

  ```shell
  git --git-dir=.git apply --index --check --exclude=.github/workflows/text.yml --exclude=.parts/text-check.toml ../template-draft/patches/text-check.patch
  ```

  This prints nothing. Then:

  ```shell
  git --git-dir=.git apply --check --summary --exclude=.github/workflows/text.yml --exclude=.parts/text-check.toml ../template-draft/patches/text-check.patch
  ```

  You see only the other files. Stop if you see `error`. Then add them:

  ```shell
  git --git-dir=.git apply --index --exclude=.github/workflows/text.yml --exclude=.parts/text-check.toml ../template-draft/patches/text-check.patch
  ```
- `No valid patches in input`: the downloaded file is not a part. Delete its new folder and [download it again](#only-this-part).
- `is beyond a symbolic link`: a folder of yours is a link to another place, and Git could overwrite files there. Do not go on. This needs a real folder with that name.
- `'--index' outside a repository`: this is not the top folder of a Git repository.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and begin again at step 3.

## Remove it again

In the top folder of your project, [check for saved work](#before-you-start). You need the unchanged folder from step 2, or the `.patch` file that you kept.

```shell
git --git-dir=.git apply --index --reverse --exclude=.github/workflows/text.yml ../template-draft/patches/text-check.patch
```

This prints nothing. If you left out a file, write the same `--exclude` words after `--index`.

**If you see `error`, nothing was removed.** Each line such as `error: FILE_NAME: patch does not apply` names a file that you changed, renamed or deleted. Begin this section again, and write `--exclude=FILE_NAME` after `--index` for each of them, with the name as the error shows it. That file stays yours. If you do not want it, delete it and run `git add` with its name.

Take the row "Check the links, after `git add` with the names of new files" with `check-text` out of `AGENTS.md`. If you changed it, run `git add AGENTS.md`.

Then:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file that you removed, and `M` before those that you changed. `.github/workflows/text.yml` may hold your own words, so it stays. If you do not need it, delete it and run `git add .github/workflows/text.yml`. Then commit.

Several projects in one repository? Add this part once, at the top. `.parts/text-check.toml` is a note of what you took. No credit needed ([MIT-0](../../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
