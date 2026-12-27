<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `first-test` to your project (Rust)

A small test that passes at once. It checks that your package builds.

It adds `tests/first.rs`. [Read the files first](../../patches/rust/first-test.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave out only this part. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, but never `.env`.
- Your project has a `Cargo.toml` with a line `[package]` and without a line `autotests = false`, and your code is in `src/`. Does that file also have a line `[workspace]`? Then write `--package NAME` after `cargo test` on this page, with the name from below `[package]`. Without it, Cargo may choose another package.
- Several projects in one repository? See [how the commands change](#several-projects-in-one-repository).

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
mkdir ../template-draft-rust-first-test
```

**Stop if you see an error:** the name is taken. Write another one, here and in all later commands.

Download one file into it. On Windows, write `curl.exe` instead of `curl`:

```shell
curl -fsSL -o ../template-draft-rust-first-test/first-test.patch https://raw.githubusercontent.com/nguyenquocduyloc/template-draft/main/patches/rust/first-test.patch
```

This prints nothing. **Stop if you see an error:** the file may be cut off. Delete that new folder and begin this section again.

In all later commands, write `../template-draft-rust-first-test/first-test.patch` instead of `../template-draft/patches/rust/first-test.patch`. Keep the file: you need it to remove this part.

## 3. See what will be added

This looks whether the files fit, and changes nothing:

```shell
git --git-dir=.git apply --index --check ../template-draft/patches/rust/first-test.patch
```

This prints nothing.

This shows them, and changes nothing:

```shell
git --git-dir=.git apply --check --summary ../template-draft/patches/rust/first-test.patch
```

You see:

```text
 create mode 100644 .parts/first-test.toml
 create mode 100644 tests/first.rs
```

**Stop if you see `error`, or no list.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/rust/first-test.patch
```

This prints nothing.

## 5. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file from step 3.

Then run:

```shell
cargo test
```

You see `test result: ok` in the last line.

Commit only these files.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. You do not need this part.
- `No valid patches in input`: the downloaded file is not a part. Delete its new folder and [download it again](#only-this-part).
- `is beyond a symbolic link`: a folder of yours is a link to another place, and Git could overwrite files there. Do not go on. This needs a real folder with that name.
- `'--index' outside a repository`: this is not the top folder of a Git repository.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and begin again at step 3.

## Remove it again

In the top folder of your project, [check for saved work](#before-you-start). You need the unchanged folder from step 2, or the `.patch` file that you kept.

```shell
git --git-dir=.git apply --index --reverse ../template-draft/patches/rust/first-test.patch
```

This prints nothing.

**If you see `error`, nothing was removed.** Each line such as `error: FILE_NAME: patch does not apply` names a file that you changed, renamed or deleted. Begin this section again, and write `--exclude=FILE_NAME` after `--index` for each of them, with the name as the error shows it. That file stays yours. If you do not want it, delete it and run `git add` with its name.

Was this the last test that `cargo test` runs? Take its row "Test" out of `AGENTS.md`, from the table "Commands". A row that you worded yourself stays as you wrote it. If you changed it, run `git add AGENTS.md`.

Then:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file that you removed, and `M` before those that you changed. Then commit.

## Several projects in one repository

Is your project in a folder such as `packages/ui`?

- **Commands that begin with `git`:** run them in the top folder, and `mkdir` and `curl` too. Write `--directory=packages/ui` after `apply`, and `packages/ui/` before each file of your project, but not before the `.patch` file, nor before a file in the top folder, such as the lock file of a workspace.
- **Other commands**, such as `cargo test`: run them in `packages/ui`.
- **An `AGENTS.md` in the top folder:** if its row "Test" is for all projects, take it and "Test one member" out only with the last test of all, not of `packages/ui`. Run `git add` for each `AGENTS.md` that you changed.

For example:

```shell
git --git-dir=.git apply --directory=packages/ui --index ../template-draft/patches/rust/first-test.patch
```

`.parts/first-test.toml` is a note of what you took. No credit needed ([MIT-0](../../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
