<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `example` to your project (Go)

A small example for the people who use your code. Your tests run it, so you see when it no longer works.

It adds `example_test.go`. [Read the files first](../../patches/go/example.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave out only this part. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, but never `.env`.
- Your Go files are in the top folder of your project, beside `go.mod`.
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

## 3. See what will be added

This changes nothing:

```shell
git --git-dir=.git apply --index --check --summary ../template-draft/patches/go/example.patch
```

You see:

```text
 create mode 100644 .parts/example.toml
 create mode 100644 example_test.go
```

**Stop if you see `error`, or no lines.** See [If something goes wrong](#if-something-goes-wrong). If a folder of yours is a link, the files land where it leads.

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/go/example.patch
```

This prints nothing.

## 5. Make it fit your project

In `example_test.go`, write the first line of your own Go files into the first line. A program has it already: `package main`.

Then choose your changes for the next commit:

```shell
git add example_test.go
```

## 6. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file from step 3.

Then run:

```shell
go test ./...
```

You see `ok`.

Commit only these files.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. Keep your own file. If this part has another one that you lack, take that.
- `'--index' outside a repository`: this is not the top folder of a Git repository.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and repeat.

## Remove it again

In the top folder of your project, [check for saved work](#before-you-start). You need the unchanged folder from step 2.

```shell
git --git-dir=.git apply --index --reverse --exclude=example_test.go ../template-draft/patches/go/example.patch
```

This prints nothing.

Was this the last test that `go test ./...` runs? Take its rows "Test" out of `AGENTS.md`. If you changed it, run `git add AGENTS.md`.

Then:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each other file, and `M` before those that you changed. `example_test.go` may hold your own words, so it stays. To take it out too, run `git rm example_test.go`. Then commit.

**If you see `error`, nothing was removed:** a file has changed. Remove the files by hand.

## Several projects in one repository

Is your project in a folder such as `packages/ui`?

- **Commands that begin with `git`:** run them in the top folder. Write `--directory=packages/ui` after `--index`, and `packages/ui/` before each file of your project, but not before the `.patch` file.
- **Other commands**, such as `go test ./...`: run them in `packages/ui`.

For example:

```shell
git --git-dir=.git apply --index --directory=packages/ui ../template-draft/patches/go/example.patch
```

`.parts/example.toml` is a note of what you took. No credit needed ([MIT-0](../../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
