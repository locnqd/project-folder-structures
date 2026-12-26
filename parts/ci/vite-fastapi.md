<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `ci` to your project (Vite and FastAPI)

GitHub tests every pull request, a change that somebody proposes, and every push to your main branch. This is called CI.

It adds `.github/workflows/check.yml`. [Read the files first](../../patches/vite-fastapi/ci.patch): each line that starts with `+` lands in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands are the same in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. Stop if one does not show what the page says. Ask the user before you change a file that exists. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `git status` shows no changes that are not committed (saved in Git).
- Your project is on GitHub, and Git holds `web/package-lock.json` and `api/uv.lock`. If Vitest is missing, go into `web`, run `npm install --save-dev vitest`, then `git status --short`, and `git add` with each file name as shown there, but no folder. If pytest is missing, go into `api`, run `uv add --dev pytest`, then `git status --short`, and `git add` with each file name as shown there, but no folder. Without tests, the check still passes.

## 1. Go to the top folder of your project

Open a terminal, the window where you type commands. Go to your project and run:

```shell
git rev-parse --show-prefix
```

You see an empty line. If you see the name of a folder, go up until the line is empty.

## 2. Download the parts next to your project

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

If it says `already exists`, write another name, such as `../template-draft-2`, here and in all later commands.

## 3. See what will be added

This changes nothing:

```shell
git --git-dir=.git apply --index --check --summary ../template-draft/patches/vite-fastapi/ci.patch
```

You see:

```text
 create mode 100644 .github/workflows/check.yml
 create mode 100644 .parts/ci.toml
```

**Stop if you see `error`, or no lines at all.** See [If something goes wrong](#if-something-goes-wrong). If a folder in your project is a link to another place, the files land there.

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/vite-fastapi/ci.patch
```

This prints nothing.

## 5. Make it fit your project

In `.github/workflows/check.yml`, delete the `run:` lines that do not fit your project. If your main branch is not called `main` or `master`, write its name there.

Then choose your changes for the next commit:

```shell
git add .github/workflows/check.yml
```

## 6. Check the result

```shell
git status --short
```

You see a single `A`, for added, before each file from step 3.

Next: commit these files, the way you always do.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: you have a file with that name. Your file stays as it is. Your project already has a check. If it runs your tests, you do not need this part. If not, copy the `run:` lines that it lacks into your own file.
- `'--index' outside a repository`: you are not in the top folder of your project, or it is not a Git repository yet. Nothing was added.
- `error` in step 4, although step 3 was fine: some files may be there already. `git status --short` shows them. Remove the cause, move those files out of your project and repeat step 4.

## Remove it again

Go to the top folder of your project. You need the folder from step 2 as it was then.

```shell
git --git-dir=.git apply --index --reverse ../template-draft/patches/vite-fastapi/ci.patch
```

This prints nothing.

```shell
git status --short
```

You see `D`, for deleted, before each file. Then commit.

**If you see `error`, nothing was removed:** a file has changed since. Keep it, and take out by hand what you no longer want.

Several projects in one repository? Add this part once, at the top. `.parts/ci.toml` is a note of what you took. You can delete it. The files are yours, no credit needed ([MIT-0](../../LICENSE)). We run the commands every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
