<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `agents-file` to your project (TypeScript)

One page that tells coding agents and new people your commands and where new things go.

It adds `AGENTS.md`. [Read the files first](../../patches/typescript/agents-file.patch): each line that starts with `+` lands in your project.

Starting from nothing? Use a page from [Start a new project](../../README.md#start-a-new-project). The commands are the same in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. Ask the user before you change a file that exists. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. This means that Git is installed.
- `git status` shows no changes of yours that are not committed.
- The page names commands such as `npm install` and `npx vitest run`. If your project uses others, change them after step 4.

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
git --git-dir=.git apply --index --check --summary ../template-draft/patches/typescript/agents-file.patch
```

You see:

```text
 create mode 100644 .parts/agents-file.toml
 create mode 100644 AGENTS.md
```

**Stop if you see `error`, or no lines at all.**

## 4. Add the files

This prints nothing. That is normal.

```shell
git --git-dir=.git apply --index ../template-draft/patches/typescript/agents-file.patch
```

## 5. Fill in the blanks

Some words only you know. This shows where they belong:

```shell
git grep --untracked FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint after it with your own words. Run the command again, until it prints nothing.

## 6. Check the result

```shell
git status --short
```

You see the files from step 3, each with `A` in front. `A` means added: the file is part of your next commit.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: you have a file with that name. Your file stays as it is. Keep your own `AGENTS.md`. Copy only the table rows that it does not have yet.

- `'--index' outside a repository`: you are not in the top folder of your project, or it is not a Git repository yet. Nothing was added.
- `destination path '../template-draft' already exists`: you downloaded the parts before. Get the newest ones with `git -C ../template-draft pull`, then go on with the next step.

## Remove it again

```shell
git --git-dir=.git apply --index --reverse ../template-draft/patches/typescript/agents-file.patch
```

If you changed one of the files, this fails and removes nothing. Delete the files yourself. Their names are in `.parts/agents-file.toml`.

## Good to know

- In a repository with several projects, stay in the top folder and write `--directory=packages/ui` after `--index` in every command. Use the folder of your own project.
- `.parts/agents-file.toml` is a note of what you took and in which version. No tool needs it. You can delete it.
- The files are yours. You need not name or credit this collection ([MIT-0](../../LICENSE)). [See when the commands last passed](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess) on Windows, macOS and Linux; they run every Monday.
