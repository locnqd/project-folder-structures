<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `ci` to your project (TypeScript)

GitHub tests every pull request, a change that somebody proposes, and every push to your main branch. This is called CI.

It adds `.github/workflows/check.yml`. [Read the files first](../../patches/typescript/ci.patch): each line that starts with `+` lands in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands are the same in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. Stop if one does not show what the page says. Ask the user before you change a file that exists. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- Your project is on GitHub, and `package-lock.json` is committed. If Vitest is missing, run `npm install --save-dev vitest`, then `git status --short`, and `git add` each file it made or changed, but no folder. Without tests, the check still passes.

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
git --git-dir=.git apply --index --check --summary ../template-draft/patches/typescript/ci.patch
```

You see:

```text
 create mode 100644 .github/workflows/check.yml
 create mode 100644 .parts/ci.toml
```

**Stop if you see `error`, or no lines at all.** See [If something goes wrong](#if-something-goes-wrong). If a folder in your project is a link to another place, the files land there.

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/typescript/ci.patch
```

This prints nothing.

## 5. Make it fit your project

In `.github/workflows/check.yml`, delete the `run:` lines that do not fit your project. If your main branch is not called `main` or `master`, write its name there.

Then choose your changes for the next commit:

```shell
git add .github/workflows/check.yml
```

## 6. Check the result

This is what your next commit will save:

```shell
git --no-pager diff --cached --stat --patch
```

Only the files from step 3 and what the test tool changed may be there, and no earlier change of yours. `git reset -- FILE` takes a file out without changing it.

Next: commit this.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. Your project already has a check. If it runs your tests, you do not need this part. If not, copy the `run:` lines that it lacks into your own file.
- `'--index' outside a repository`: you are not in the top folder of your project, or it is not a Git repository yet. Nothing was added.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and repeat step 4.

## Remove it again

Go to the top folder of your project. You need the folder from step 2 as it was then.

```shell
git --git-dir=.git apply --index --reverse ../template-draft/patches/typescript/ci.patch
```

This prints nothing.

```shell
git --no-pager diff --cached --stat --patch
```

As in step 6: only the files of this part. Then commit.

**If you see `error`, nothing was removed:** a file has changed since. Take out by hand what you no longer want.

Several projects in one repository? Add this part once, at the top. `.parts/ci.toml` is a note of what you took. You can delete it. The files are yours, no credit needed ([MIT-0](../../LICENSE)). We run the commands every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
