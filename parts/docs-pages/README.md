<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `docs-pages` to your project

A list of all pages, and one page that takes a new reader from the start to a first result.

It adds `docs/getting-started.md` and `docs/index.md`. [Read the files first](../../patches/docs-pages.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave this part out and go on with the others. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, but never `.env`.
- Several projects in one repository? Read [how the commands change](#several-projects-in-one-repository) first.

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

If it says `already exists`, write another name, such as `../template-draft-2`, here and later.

## 3. See what will be added

This changes nothing:

```shell
git --git-dir=.git apply --index --check --summary ../template-draft/patches/docs-pages.patch
```

You see:

```text
 create mode 100644 .parts/docs-pages.toml
 create mode 100644 docs/getting-started.md
 create mode 100644 docs/index.md
```

**Stop if you see `error`, or no lines.** See [If something goes wrong](#if-something-goes-wrong). If a folder of yours is a link, the files land where it leads.

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/docs-pages.patch
```

This prints nothing.

## 5. Fill in the blanks

This shows where your own words belong:

```shell
git grep FILL_ME_IN -- docs/getting-started.md docs/index.md
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Then choose your changes, without a file that you left out:

```shell
git add docs/getting-started.md docs/index.md
```

## 6. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file from step 3.

Next: commit only these files.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. Keep your own pages. Copy only what they lack.

  To take the other files of this part, leave out that file and the note in `.parts/`, for example:

  ```shell
  git --git-dir=.git apply --index --exclude=docs/getting-started.md --exclude=.parts/docs-pages.toml ../template-draft/patches/docs-pages.patch
  ```
- `'--index' outside a repository`: this is not the top folder of your project, or not a Git repository yet.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and repeat.

## Remove it again

Go to the top folder of your project and [check for saved work](#before-you-start). You need the unchanged folder from step 2.

```shell
git --git-dir=.git apply --index --reverse --exclude=docs/getting-started.md --exclude=docs/index.md ../template-draft/patches/docs-pages.patch
```

This prints nothing. If you left out a file, write the same `--exclude` words after `--index`.

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each other file. `docs/getting-started.md` and `docs/index.md` may hold your own words, so they stay. To take them out too, run `git rm docs/getting-started.md docs/index.md`. Then commit.

**If you see `error`, nothing was removed:** a file has changed. Remove by hand what you no longer want.

## Several projects in one repository

Is your project in a folder such as `packages/ui`?

- **Commands that begin with `git`:** run them in the top folder. Write `--directory=packages/ui` after `--index`, and `packages/ui/` before each file of your project, but not before the `.patch` file.

For example, to leave out a file:

```shell
git --git-dir=.git apply --index --directory=packages/ui --exclude=packages/ui/docs/getting-started.md --exclude=packages/ui/.parts/docs-pages.toml ../template-draft/patches/docs-pages.patch
```

`.parts/docs-pages.toml` is a note of what you took. You can delete it. The files are yours, no credit needed ([MIT-0](../../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
