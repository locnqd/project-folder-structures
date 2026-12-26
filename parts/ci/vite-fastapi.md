<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `ci` to your project (Vite and FastAPI)

GitHub tests every pull request, a change that somebody proposes, and every push to your main branch. This is called CI.

It adds `.github/workflows/check.yml`. [Read the files first](../../patches/vite-fastapi/ci.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave this part out and go on with the others. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, and `web/package.json` and `api/pyproject.toml` if they have `??`, but never `.env`.
- Your project is on GitHub, and Git holds `web/package-lock.json` and `api/uv.lock`. If Vitest is missing, go into `web`, run `npm install --save-dev vitest`, then `git status --short`, and `git add` each file it made or changed, but no folder. If pytest is missing, go into `api`, run `uv add --dev pytest`, then `git status --short`, and `git add` each file it made or changed, but no folder. Without tests, the check still passes.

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
git --git-dir=.git apply --index --check --summary ../template-draft/patches/vite-fastapi/ci.patch
```

You see:

```text
 create mode 100644 .github/workflows/check.yml
 create mode 100644 .parts/ci.toml
```

**Stop if you see `error`, or no lines.** See [If something goes wrong](#if-something-goes-wrong). If a folder of yours is a link, the files land where it leads.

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
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file from step 3.

Next: commit only these files.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. Your project already has a check. If it runs your tests, you do not need this part. If not, copy the `run:` lines that it lacks into your own file.
- `'--index' outside a repository`: this is not the top folder of your project, or not a Git repository yet.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and repeat.

## Remove it again

Go to the top folder of your project and [check for saved work](#before-you-start). You need the unchanged folder from step 2.

```shell
git --git-dir=.git apply --index --reverse --exclude=.github/workflows/check.yml ../template-draft/patches/vite-fastapi/ci.patch
```

This prints nothing.

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each other file. `.github/workflows/check.yml` may hold your own words, so it stays. To take it out too, run `git rm .github/workflows/check.yml`. Then commit.

**If you see `error`, nothing was removed:** a file has changed. Remove by hand what you no longer want.

Several projects in one repository? Add this part once, at the top. `.parts/ci.toml` is a note of what you took. You can delete it. The files are yours, no credit needed ([MIT-0](../../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
