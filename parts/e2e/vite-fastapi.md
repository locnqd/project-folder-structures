<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `e2e` to your project (Vite and FastAPI)

A test that starts the whole app, opens it in a real browser and looks for errors. This is called an end-to-end test, or e2e.

It adds `web/e2e/start.e2e.ts` and `web/playwright.config.ts`. [Read the files first](../../patches/vite-fastapi/e2e.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave this part out and go on with the others. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, and `AGENTS.md` and `web/package.json` if they have `??`, but never `.env`.
- The browser, Chromium, is a download of a few hundred megabytes. The part `ci` runs this test too.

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
git --git-dir=.git apply --index --check --summary ../template-draft/patches/vite-fastapi/e2e.patch
```

You see:

```text
 create mode 100644 .parts/e2e.toml
 create mode 100644 web/e2e/start.e2e.ts
 create mode 100644 web/playwright.config.ts
```

**Stop if you see `error`, or no lines.** See [If something goes wrong](#if-something-goes-wrong). If a folder of yours is a link, the files land where it leads.

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/vite-fastapi/e2e.patch
```

This prints nothing.

## 5. Add a line to `AGENTS.md`

In `AGENTS.md`, add this row to the table under "Commands":

```text
| Test in a browser | `web/` | `npx playwright test` |
```

No such table? Say the same in your own words. No `AGENTS.md`? Skip this step.

Then run:

```shell
git add AGENTS.md
```

## 6. Make it fit your project

In `web/playwright.config.ts`, check that the command that starts the app and its address are yours.

Then choose your changes, without a file that you left out:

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

You see `added`.

Download the browser:

```shell
npx playwright install chromium
```

It ends without an error. If the browser is there already, this prints nothing.

Run the test. It starts the app and stops it again:

```shell
npx playwright test
```

You see `passed`.

Let Git show what changed:

```shell
git status --short
```

Run `git add` with each file that these steps made or changed, but no folder.

Go back to the top folder:

```shell
cd ..
```

## 8. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file from step 3, and `A` or `M` before `AGENTS.md` if you changed it. The files from step 7 are in the list too.

Next: commit only these files.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. You already have such a test, so you do not need this part.

  To take the other files of this part, leave out that file and the note in `.parts/`, for example:

  ```shell
  git --git-dir=.git apply --index --exclude=web/e2e/start.e2e.ts --exclude=.parts/e2e.toml ../template-draft/patches/vite-fastapi/e2e.patch
  ```
- `'--index' outside a repository`: this is not the top folder of your project, or not a Git repository yet.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and repeat.

## Remove it again

Go to the top folder of your project and [check for saved work](#before-you-start). You need the unchanged folder from step 2.

```shell
git --git-dir=.git apply --index --reverse --exclude=web/playwright.config.ts ../template-draft/patches/vite-fastapi/e2e.patch
```

This prints nothing. If you left out a file, write the same `--exclude` words after `--index`.

Its settings need the tool. Take them out too, unless you had the file before:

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

Check the result:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file, and `M`, for modified, before `web/package.json` and `web/package-lock.json`. If `AGENTS.md` has a row about this part, take it out and run `git add AGENTS.md`. Then commit.

**If you see `error`, nothing was removed:** a file has changed. Remove by hand what you no longer want.

Several projects in one repository? Add this part once, at the top. `.parts/e2e.toml` is a note of what you took. You can delete it. The files are yours, no credit needed ([MIT-0](../../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
