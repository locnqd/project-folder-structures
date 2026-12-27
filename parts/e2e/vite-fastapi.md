<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `e2e` to your project (Vite and FastAPI)

A test that starts the whole app, opens it in a real browser and looks for errors. This is called an end-to-end test, or e2e.

It adds `web/e2e/start.e2e.ts` and `web/playwright.config.ts`. [Read the files first](../../patches/vite-fastapi/e2e.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave out only this part. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, and `AGENTS.md`, `web/package.json` and `web/package-lock.json` if they have `??`, but never `.env`.
- Your programs are in `web/` and `api/`. If you have a file `playwright.config` or the package `@playwright/test` already, you do not need this part. With npm workspaces (`workspaces` in a `package.json`), it does not fit your project. The browser, Chromium, is a download of a few hundred megabytes. The part `ci` runs this test too.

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
mkdir ../template-draft-vite-fastapi-e2e
```

**Stop if you see an error:** the name is taken. Write another one, here and in all later commands.

Download one file into it. On Windows, write `curl.exe` instead of `curl`:

```shell
curl -fsSL -o ../template-draft-vite-fastapi-e2e/e2e.patch https://raw.githubusercontent.com/nguyenquocduyloc/template-draft/main/patches/vite-fastapi/e2e.patch
```

This prints nothing. **Stop if you see an error:** the file may be cut off. Delete that new folder and begin this section again.

In all later commands, write `../template-draft-vite-fastapi-e2e/e2e.patch` instead of `../template-draft/patches/vite-fastapi/e2e.patch`. Keep the file: you need it to remove this part.

## 3. See what will be added

This looks whether the files fit, and changes nothing:

```shell
git --git-dir=.git apply --index --check ../template-draft/patches/vite-fastapi/e2e.patch
```

This prints nothing.

This shows them, and changes nothing:

```shell
git --git-dir=.git apply --check --summary ../template-draft/patches/vite-fastapi/e2e.patch
```

You see:

```text
 create mode 100644 .parts/e2e.toml
 create mode 100644 web/e2e/start.e2e.ts
 create mode 100644 web/playwright.config.ts
```

**Stop if you see `error`, or no list.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/vite-fastapi/e2e.patch
```

This prints nothing.

## 5. Add to `AGENTS.md`

In `AGENTS.md`, add these rows at the end of the table under "Commands":

```text
| Install the browser for the test | `web/` | `npx playwright install chromium` |
| Test in a browser | `web/` | `npx playwright test` |
```

No such table? Say the same in your own words. No `AGENTS.md`? Skip this step.

Then run:

```shell
git add AGENTS.md
```

## 6. Make it fit your project

In `web/playwright.config.ts`, check that the command that starts the app and its address are yours.

Then choose your changes for the next commit:

```shell
git add web/playwright.config.ts
```

## 7. Install what it needs

Go into `web`:

```shell
cd web
```

Install [Playwright](https://playwright.dev), the tool that runs a browser:

```shell
npm install --save-dev @playwright/test
```

It ends without an error.

Download the browser:

```shell
npx playwright install chromium
```

It ends without an error. If the browser is there already, this prints nothing.

Run the test. It starts the app and stops it again:

```shell
npx playwright test
```

You see `passed` at the end, without `failed` or `error`.

Choose the two files that the installation changed:

```shell
git add package.json package-lock.json
```

Go back to the top folder:

```shell
cd ..
```

## 8. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file from step 3, and `A` or `M` before `AGENTS.md` if you changed it. The files from step 7 are in the list too.

Commit only these files.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. You already have such a test, so you do not need this part.
- `No valid patches in input`: the downloaded file is not a part. Delete its new folder and [download it again](#only-this-part).
- `is beyond a symbolic link`: a folder of yours is a link to another place, and Git could overwrite files there. Do not go on. This needs a real folder with that name.
- `'--index' outside a repository`: this is not the top folder of a Git repository.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and begin again at step 3.

## Remove it again

**Do you keep `web/e2e/start.e2e.ts`, changed or not?** Then do not remove this part: the test needs its tool and settings. **Do you keep only tests of your own?** They need the tool and its settings, and the rows in `AGENTS.md`, if you have them, stay too: go on with `git status` right after the next command.

In the top folder of your project, [check for saved work](#before-you-start). You need the unchanged folder from step 2, or the `.patch` file that you kept.

```shell
git --git-dir=.git apply --index --reverse --exclude=web/playwright.config.ts ../template-draft/patches/vite-fastapi/e2e.patch
```

This prints nothing.

**If you see `error`, nothing was removed.** Each line such as `error: FILE_NAME: patch does not apply` names a file that you changed, renamed or deleted. Begin this section again, and write `--exclude=FILE_NAME` after `--index` for each of them, with the name as the error shows it. That file stays yours. If you do not want it, delete it and run `git add` with its name.

Take out its settings too:

```shell
git rm web/playwright.config.ts
```

You see `rm 'web/playwright.config.ts'`.

Uninstall the tool:

```shell
npm --prefix web uninstall @playwright/test
```

It ends without an error.

Choose what that changed:

```shell
git add web/package.json web/package-lock.json
```

Take the rows "Install the browser for the test" and "Test in a browser" with `playwright` out of `AGENTS.md`. If you changed it, run `git add AGENTS.md`.

Check the result:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file that you removed, and `M` before those that you changed. Then commit.

Several projects in one repository? Add this part once, at the top. `.parts/e2e.toml` is a note of what you took. No credit needed ([MIT-0](../../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
