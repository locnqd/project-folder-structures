<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `env-example` to your project

`.env.example` lists the settings of your project without their secret values, and Git ignores your own `.env`.

It adds `.env.example`. [Read the files first](../../patches/env-example.patch): each line that starts with `+` lands in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands are the same in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. Stop if one does not show what the page says. Ask the user before you change a file that exists. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `git ls-files .env`, in the folder that gets the files, prints nothing. If not, replace those secrets where they were issued: Git history keeps the old ones. Add `.env` to `.gitignore` (skip that step), run `git rm --cached .env`, look as in step 7 and commit both. A line such as `.env*` in `.gitignore` needs `!.env.example` below it, committed.
- Several projects in one repository? Read [how the commands change](#several-projects-in-one-repository) first.

## 1. Go to the top folder of your project

Open a terminal, the window where you type commands. Go to your project and run:

```shell
git rev-parse --show-prefix
```

You see an empty line. If you see a folder name, go up until the line is empty.

```shell
git status --short -- .gitignore
```

This prints nothing. If not, look as in step 7 and commit that file first.

## 2. Download the parts next to your project

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

If it says `already exists`, write another name, such as `../template-draft-2`, here and in later commands.

## 3. See what will be added

This changes nothing:

```shell
git --git-dir=.git apply --index --check --summary ../template-draft/patches/env-example.patch
```

You see:

```text
 create mode 100644 .env.example
 create mode 100644 .parts/env-example.toml
```

**Stop if you see `error`, or no lines at all.** See [If something goes wrong](#if-something-goes-wrong). If a folder in your project is a link to another place, the files land there.

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/env-example.patch
```

This prints nothing.

## 5. Add a line to `.gitignore`

Add this at the end of `.gitignore`, or create the file:

```text
.env
```

Then run:

```shell
git add .gitignore
```

## 6. Fill in the blanks

Some words only you know. This shows where they belong:

```shell
git grep FILL_ME_IN -- .env.example
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Run the command again, until it prints nothing.

Then choose your changes for the next commit:

```shell
git add .env.example
```

## 7. Check the result

This is what your next commit will save:

```shell
git --no-pager diff --cached --stat --patch
```

Only the files from step 3 and `.gitignore` may be there, and no earlier change of yours. `git reset -- FILE` takes a file out without changing it.

Then run:

```shell
git check-ignore .env
```

You see `.env`.

Next: commit this.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. Compare it with [the new one](../../patches/env-example.patch) and copy what you miss.
- `'--index' outside a repository`: you are not in the top folder of your project, or it is not a Git repository yet. Nothing was added.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and repeat step 4.

## Remove it again

Go to the top folder of your project. You need the folder from step 2 as it was then.

```shell
git --git-dir=.git apply --index --reverse ../template-draft/patches/env-example.patch
```

This prints nothing.

```shell
git --no-pager diff --cached --stat --patch
```

As in step 7: only the files of this part. Then commit.

**If you see `error`, nothing was removed:** a file has changed since. Take out by hand what you no longer want.

## Several projects in one repository

Is your project in a folder such as `packages/ui`?

- **Commands that begin with `git`:** run them in the top folder. Write `--directory=packages/ui` after `--index`, and `packages/ui/` before each file of your project, but not before the `.patch` file. The last command then prints `packages/ui/.env`.

For example:

```shell
git --git-dir=.git apply --index --directory=packages/ui ../template-draft/patches/env-example.patch
```

`.parts/env-example.toml` is a note of what you took. You can delete it. The files are yours, no credit needed ([MIT-0](../../LICENSE)). We run the commands every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
