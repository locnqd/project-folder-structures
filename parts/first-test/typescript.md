<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `first-test` to your project (TypeScript)

A small test that passes at once. It checks that your package can be imported.

It adds `tests/package.test.ts`. [Read the files first](../../patches/typescript/first-test.patch): each line that starts with `+` lands in your project.

Starting from nothing? Use a page from [Start a new project](../../README.md#start-a-new-project). The commands are the same in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. Ask the user before you change a file that exists. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. This means that Git is installed.
- `git status` shows no changes of yours that are not committed.
- Your project has its code in `src/`, and `src/index.ts` for what users import, and Vitest is installed. If Vitest is missing, run `npm install --save-dev vitest`.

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
git --git-dir=.git apply --index --check --summary ../template-draft/patches/typescript/first-test.patch
```

You see:

```text
 create mode 100644 .parts/first-test.toml
 create mode 100644 tests/package.test.ts
```

**Stop if you see `error`, or no lines at all.**

## 4. Add the files

This prints nothing. That is normal.

```shell
git --git-dir=.git apply --index ../template-draft/patches/typescript/first-test.patch
```

## 5. Check the result

```shell
git status --short
```

You see the files from step 3, each with `A` in front. `A` means added: the file is part of your next commit.

Then run:

```shell
npx vitest run
```

It ends without an error.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: you have a file with that name. Your file stays as it is. You already have a test with that name, so you do not need this part.

- `'--index' outside a repository`: you are not in the top folder of your project, or it is not a Git repository yet. Nothing was added.
- `destination path '../template-draft' already exists`: you downloaded the parts before. Get the newest ones with `git -C ../template-draft pull`, then go on with the next step.

## Remove it again

```shell
git --git-dir=.git apply --index --reverse ../template-draft/patches/typescript/first-test.patch
```

If you changed one of the files, this fails and removes nothing. Delete the files yourself. Their names are in `.parts/first-test.toml`.

## Good to know

- In a repository with several projects, stay in the top folder and write `--directory=packages/ui` after `--index` in every command. Use the folder of your own project.
- `.parts/first-test.toml` is a note of what you took and in which version. No tool needs it. You can delete it.
- The files are yours. You need not name or credit this collection ([MIT-0](../../LICENSE)). [See when the commands last passed](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess) on Windows, macOS and Linux; they run every Monday.
