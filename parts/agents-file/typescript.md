<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `agents-file` to your project (TypeScript)

One page that tells coding agents and new people your commands and where new things go.

It adds `AGENTS.md`. [Read the files first](../../patches/typescript/agents-file.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave out only this part. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, but never `.env`.
- Several projects in one repository? See [how the commands change](#several-projects-in-one-repository).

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

## Only this part?

Then download this one file instead of the folder. In Windows PowerShell, write `curl.exe` instead of `curl`. If you have `../template-draft-typescript-agents-file.patch` already, write another name, because this command replaces it:

```shell
curl -fsSL -o ../template-draft-typescript-agents-file.patch https://raw.githubusercontent.com/nguyenquocduyloc/template-draft/main/patches/typescript/agents-file.patch
```

This prints nothing. If you see an error, repeat the command before you go on. In all later commands, write `../template-draft-typescript-agents-file.patch` instead of `../template-draft/patches/typescript/agents-file.patch`. Keep the file: you need it to remove this part.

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

**Stop if you see `error`, or no lines.** See [If something goes wrong](#if-something-goes-wrong). If a folder of yours is a link, the files land where it leads.

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/typescript/agents-file.patch
```

This prints nothing.

## 5. Fill in the blanks

In `AGENTS.md`, change or delete each row that does not fit your project, such as `npx vitest run` without tests.

This shows where your own words belong:

```shell
git grep FILL_ME_IN -- AGENTS.md
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Then choose your changes for the next commit:

```shell
git add AGENTS.md
```

## 6. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file from step 3.

Commit only these files.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. Keep your own `AGENTS.md`. Copy only the table rows that it does not have yet.
- `'--index' outside a repository`: this is not the top folder of a Git repository.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and repeat.

## Remove it again

In the top folder of your project, [check for saved work](#before-you-start). You need the unchanged folder from step 2.

```shell
git --git-dir=.git apply --index --reverse --exclude=AGENTS.md ../template-draft/patches/typescript/agents-file.patch
```

This prints nothing.

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each other file. `AGENTS.md` may hold your own words, so it stays. To take it out too, run `git rm AGENTS.md`. Then commit.

**If you see `error`, nothing was removed:** a file has changed. Remove the files by hand.

## Several projects in one repository

Is your project in a folder such as `packages/ui`?

- **Commands that begin with `git`:** run them in the top folder. Write `--directory=packages/ui` after `--index`, and `packages/ui/` before each file of your project, but not before the `.patch` file.

For example:

```shell
git --git-dir=.git apply --index --directory=packages/ui ../template-draft/patches/typescript/agents-file.patch
```

`.parts/agents-file.toml` is a note of what you took. No credit needed ([MIT-0](../../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
