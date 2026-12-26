<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `api-types` to your project (Vite and FastAPI)

`web/` gets its types from `api/`, and the part `ci` fails when they differ.

It adds `api/health.py`, `web/api-types/package.json` and `web/api-types/types.js`. [Read the files first](../../patches/vite-fastapi/api-types.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave this part out and go on with the others. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, and `api/main.py`, `web/vite.config.ts` and `AGENTS.md` if they have `??`, but never `.env`.
- Your repository has a Vite app in `web/`, installed with npm, and a FastAPI app in `api/`, installed with uv. The app is called `app`, in `api/main.py`, and Python can load that file without a password or a running database. With your own CI instead of the part `ci`, add `npm --prefix web/api-types ci` and `npm --prefix web/api-types run check` there.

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
git --git-dir=.git apply --index --check --summary ../template-draft/patches/vite-fastapi/api-types.patch
```

You see:

```text
 create mode 100644 .parts/api-types.toml
 create mode 100644 api/health.py
 create mode 100644 web/api-types/package.json
 create mode 100644 web/api-types/types.js
```

**Stop if you see `error`, or no lines.** See [If something goes wrong](#if-something-goes-wrong). If a folder of yours is a link, the files land where it leads.

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/vite-fastapi/api-types.patch
```

This prints nothing.

## 5. Change a line in `api/main.py`

In `api/main.py`, look for the line `app = FastAPI()`. Put this in its place:

```text
from health import router

app = FastAPI()
app.include_router(router)
```

Does your line hold more? Keep that, and add only what is new here.

Then run:

```shell
git add api/main.py
```

## 6. Change a line in `web/vite.config.ts`

In `web/vite.config.ts`, look for the line `plugins: [react()],`. Put this in its place:

```text
  plugins: [react()],
  server: { proxy: { '/api/': { target: 'http://127.0.0.1:8000', rewrite: (path) => path.replace('/api', '') } } }, // online, your host has to do the same
```

Does your line hold more? Keep that, and add only what is new here.

Then run:

```shell
git add web/vite.config.ts
```

## 7. Add a line to `AGENTS.md`

In `AGENTS.md`, add this row to the table under "Commands":

```text
| Write the types again, after a change in `api/` | `web/api-types/` | `npm run write` |
```

No such table? Say the same in your own words. No `AGENTS.md`? Skip this step.

Then run:

```shell
git add AGENTS.md
```

## 8. Install what it needs

Install the tool that writes the types:

```shell
npm --prefix web/api-types install
```

You see `added`. The tool is [openapi-typescript](https://github.com/openapi-ts/openapi-typescript). It works, but its makers no longer update it. To use another one later, you change only `web/api-types/`.

Write the types:

```shell
npm --prefix web/api-types run write
```

You see `Wrote web/src/api.d.ts`. Run this again after each change in `api/`. `web/api-types/types.js` shows how to use the types.

Let Git show what changed:

```shell
git status --short
```

Run `git add` with each file that these steps made or changed, but no folder.

## 9. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file from step 3, and `A` or `M` before `api/main.py`, `web/vite.config.ts` and `AGENTS.md` if you changed it. The files from step 8 are in the list too.

Next: commit only these files.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. Compare the files, and keep yours if it does the same.

  To take the other files of this part, leave out that file and the note in `.parts/`, for example:

  ```shell
  git --git-dir=.git apply --index --exclude=api/health.py --exclude=.parts/api-types.toml ../template-draft/patches/vite-fastapi/api-types.patch
  ```
- `'--index' outside a repository`: this is not the top folder of your project, or not a Git repository yet.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and repeat.

## Remove it again

Go to the top folder of your project and [check for saved work](#before-you-start). You need the unchanged folder from step 2.

```shell
git --git-dir=.git apply --index --reverse ../template-draft/patches/vite-fastapi/api-types.patch
```

This prints nothing. If you left out a file, write the same `--exclude` words after `--index`.

In `api/main.py` and `web/vite.config.ts`, change back what you did in steps 5 and 6. Then run:

```shell
git add api/main.py web/vite.config.ts
```

Take out what the steps above wrote:

```shell
git rm web/api-types/package-lock.json web/src/api.d.ts
```

You see `rm 'web/src/api.d.ts'`. Delete what is left in `web/api-types/`. If your own code or your own CI uses the types, change that too, and `git add` it.

Check the result:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file, and `M`, for modified, before `api/main.py` and `web/vite.config.ts`. If `AGENTS.md` has a row about this part, take it out and run `git add AGENTS.md`. Then commit.

**If you see `error`, nothing was removed:** a file has changed. Remove by hand what you no longer want.

Several projects in one repository? Add this part once, at the top. `.parts/api-types.toml` is a note of what you took. You can delete it. The files are yours, no credit needed ([MIT-0](../../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
