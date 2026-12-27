<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `ci` to your project (Vite and FastAPI)

GitHub tests every pull request, a change that somebody proposes, and every push to your main branch. This is called CI.

It adds `.github/workflows/check.yml`. [Read the files first](../../patches/vite-fastapi/ci.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave out only this part. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- Are your programs not in `web/` and `api/`? Use your own folders instead, in all that follows.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, and `web/package.json`, `web/package-lock.json`, `api/pyproject.toml` and `api/uv.lock` if they have `??`, but never `.env`.
- Your project is on GitHub, and Git holds `web/package-lock.json` and `api/uv.lock`. If Vitest is missing, go into `web`, run `npm install --save-dev vitest`, then `git status --short`, and `git add` each file it made or changed, but no folder. If pytest is missing, go into `api`, run `uv add --dev pytest`, then `git status --short`, and `git add` each file it made or changed, but no folder. Without tests, the check still passes.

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
mkdir ../template-draft-vite-fastapi-ci
```

**Stop if you see an error:** the name is taken. Write another one, here and in all later commands.

Download one file into it. On Windows, write `curl.exe` instead of `curl`:

```shell
curl -fsSL -o ../template-draft-vite-fastapi-ci/ci.patch https://raw.githubusercontent.com/nguyenquocduyloc/template-draft/main/patches/vite-fastapi/ci.patch
```

This prints nothing. **Stop if you see an error:** the file may be cut off. Delete that new folder and begin this section again.

In all later commands, write `../template-draft-vite-fastapi-ci/ci.patch` instead of `../template-draft/patches/vite-fastapi/ci.patch`. Keep the file: you need it to remove this part.

## 3. See what will be added

This looks whether the files fit, and changes nothing:

```shell
git --git-dir=.git apply --index --check ../template-draft/patches/vite-fastapi/ci.patch
```

This prints nothing.

This shows them, and changes nothing:

```shell
git --git-dir=.git apply --check --summary ../template-draft/patches/vite-fastapi/ci.patch
```

You see:

```text
 create mode 100644 .github/workflows/check.yml
 create mode 100644 .parts/ci.toml
```

**Stop if you see `error`, or no list.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/vite-fastapi/ci.patch
```

This prints nothing.

## 5. Make it fit your project

In `.github/workflows/check.yml`, delete whole steps that do not fit your project, each from its `- ` to the next one. If your main branch is not called `main` or `master`, write its name there. With other folders than these, write yours in each `working-directory` and each `hashFiles`.

Then choose your changes for the next commit:

```shell
git add .github/workflows/check.yml
```

## 6. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file from step 3.

Commit only these files.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. Your project already has a check. If it runs your tests, you do not need this part. If not, copy whole steps that it lacks.
- `No valid patches in input`: the downloaded file is not a part. Delete its new folder and [download it again](#only-this-part).
- `is beyond a symbolic link`: a folder of yours is a link to another place, and Git could overwrite files there. Do not go on. This needs a real folder with that name.
- `'--index' outside a repository`: this is not the top folder of a Git repository.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and begin again at step 3.

## Remove it again

In the top folder of your project, [check for saved work](#before-you-start). You need the unchanged folder from step 2, or the `.patch` file that you kept.

```shell
git --git-dir=.git apply --index --reverse --exclude=.github/workflows/check.yml ../template-draft/patches/vite-fastapi/ci.patch
```

This prints nothing.

**If you see `error`, nothing was removed.** Each line such as `error: FILE_NAME: patch does not apply` names a file that you changed, renamed or deleted. Begin this section again, and write `--exclude=FILE_NAME` after `--index` for each of them, with the name as the error shows it. That file stays yours. If you do not want it, delete it and run `git add` with its name.

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file that you removed. `.github/workflows/check.yml` may hold your own words, so it stays. If you do not need it, delete it and run `git add .github/workflows/check.yml`. Then commit.

Several projects in one repository? Add this part once, at the top. `.parts/ci.toml` is a note of what you took. No credit needed ([MIT-0](../../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
