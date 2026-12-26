<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `ci` to your project (TypeScript)

GitHub runs your tests for every pull request and every push to the main branch. This is called CI.

It adds `.github/workflows/check.yml`. [Read the files first](../../patches/typescript/ci.patch): each line that starts with `+` lands in your project.

Starting from nothing? Use a page from [Start a new project](../../README.md#start-a-new-project). The commands are the same in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. Ask the user before you change a file that exists. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. This means that Git is installed.
- `git status` shows no changes of yours that are not committed.
- Vitest is installed in your project. If it is missing, run `npm install --save-dev vitest`. If you have no test yet, the check still passes. Delete the `run:` lines that do not fit your project.

## 1. Go to the top folder of your project

Open a terminal, the window where you type commands. Go to your project and run:

```shell
git rev-parse --show-prefix
```

You see an empty line. If you see the name of a folder, go up until the line is empty.

## 2. Download the parts next to your project

Skip this step if you did it before.

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

## 3. See what will be added

This changes nothing:

```shell
git --git-dir=.git apply --index --check --summary ../template-draft/patches/typescript/ci.patch
```

You see:

```text
 create mode 100644 .github/workflows/check.yml
 create mode 100644 .parts/ci.toml
```

**Stop if you see `error`, or no lines at all.**

## 4. Add the files

This prints nothing. That is normal.

```shell
git --git-dir=.git apply --index ../template-draft/patches/typescript/ci.patch
```

## 5. Check the result

```shell
git status --short
```

You see the files from step 3, each with `A` in front. `A` means added: the file is part of your next commit.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: you have a file with that name. Your file stays as it is. Your project already has a check. If it runs your tests, you do not need this part. If not, copy the `run:` lines that it lacks into your own file.

- `'--index' outside a repository`: you are not in the top folder of your project, or it is not a Git repository yet. Nothing was added.
- `destination path '../template-draft' already exists`: you downloaded the parts before. Get the newest ones with `git -C ../template-draft pull`, then go on with the next step.

## Remove it again

```shell
git --git-dir=.git apply --index --reverse ../template-draft/patches/typescript/ci.patch
```

If you changed one of the files, this fails and removes nothing. Delete the files yourself. Their names are in `.parts/ci.toml`.

## Good to know

- In a repository with several projects, add it once, at the top.
- `.parts/ci.toml` is a note of what you took and in which version. No tool needs it. You can delete it.
- The files are yours. You need not name or credit this collection ([MIT-0](../../LICENSE)). [See when the commands last passed](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess) on Windows, macOS and Linux; they run every Monday.
