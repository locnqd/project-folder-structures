<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `example` to your project (TypeScript)

A small example program, and a test that runs every program directly in `examples/`, but none in folders below it.

It adds `examples/quickstart.ts` and `tests/examples.test.ts`. [Read the files first](../../patches/typescript/example.patch): each line that starts with `+` lands in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands are the same in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. Stop if one does not show what the page says. Ask the user before you change a file that exists. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- Your project has its code in `src/`, and `src/index.ts` for what users import. If Vitest is missing, run `npm install --save-dev vitest`, then `git status --short`, and `git add` each file it made or changed, but no folder. The test runs the examples that you already have too: make sure that none of them sends or deletes something.
- Several projects in one repository? Read [how the commands change](#several-projects-in-one-repository) first.

## 1. Go to the top folder of your project

Open a terminal, the window where you type commands. Go to your project and run:

```shell
git rev-parse --show-prefix
```

You see an empty line. If you see a folder name, go up until the line is empty.

## 2. Download the parts next to your project

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

If it says `already exists`, write another name, such as `../template-draft-2`, here and in later commands.

## 3. See what will be added

This changes nothing:

```shell
git --git-dir=.git apply --index --check --summary ../template-draft/patches/typescript/example.patch
```

You see:

```text
 create mode 100644 .parts/example.toml
 create mode 100644 examples/quickstart.ts
 create mode 100644 tests/examples.test.ts
```

**Stop if you see `error`, or no lines at all.** See [If something goes wrong](#if-something-goes-wrong). If a folder in your project is a link to another place, the files land there.

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/typescript/example.patch
```

This prints nothing.

## 5. Check the result

This is what your next commit will save:

```shell
git --no-pager diff --cached --stat --patch
```

Only the files from step 3 and what the test tool changed may be there, and no earlier change of yours. `git reset -- FILE` takes a file out without changing it.

Then run:

```shell
npx vitest run
```

You see `passed`.

Next: commit this.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. Keep your own file. Take the other one, so that your examples are tested too.

  To take the others, leave out that file and the note in `.parts/`, for example:

  ```shell
  git --git-dir=.git apply --index --exclude=examples/quickstart.ts --exclude=.parts/example.toml ../template-draft/patches/typescript/example.patch
  ```
- `'--index' outside a repository`: you are not in the top folder of your project, or it is not a Git repository yet. Nothing was added.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and repeat step 4.

## Remove it again

Go to the top folder of your project. You need the folder from step 2 as it was then.

```shell
git --git-dir=.git apply --index --reverse ../template-draft/patches/typescript/example.patch
```

This prints nothing. If you left out a file, write the same `--exclude` words after `--index`.

```shell
git --no-pager diff --cached --stat --patch
```

As in step 5: only the files of this part. Then commit.

**If you see `error`, nothing was removed:** a file has changed since. Take out by hand what you no longer want.

## Several projects in one repository

Is your project in a folder such as `packages/ui`?

- **Commands that begin with `git`:** run them in the top folder. Write `--directory=packages/ui` after `--index`, and `packages/ui/` before each file of your project, but not before the `.patch` file.
- **Other commands**, such as `npx vitest run`: run them in `packages/ui`.

For example, to leave out a file:

```shell
git --git-dir=.git apply --index --directory=packages/ui --exclude=packages/ui/examples/quickstart.ts --exclude=packages/ui/.parts/example.toml ../template-draft/patches/typescript/example.patch
```

`.parts/example.toml` is a note of what you took. You can delete it. The files are yours, no credit needed ([MIT-0](../../LICENSE)). We run the commands every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
