<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `api-types` to your project (Vite and FastAPI)

`web/` gets its types from `api/`, and `ci` fails when they differ.

It adds `api/routers/health.py`, `web/api-types/.gitignore`, `web/api-types/package.json` and `web/api-types/types.js`. [Read the files first](../../patches/vite-fastapi/api-types.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave out only this part. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, and `api/main.py`, `web/vite.config.ts` and `AGENTS.md` if they have `??`, but never `.env`.
- `web/api-types/` must not exist. In the top folder of your project, `git ls-files --cached --others --directory -- ":(icase)web/api-types"` prints nothing. If it prints something, this part cannot be added now. Nor does it fit a project with npm workspaces (`workspaces` in a `package.json`). Your repository has a Vite app in `web/`, installed with npm, and a FastAPI app in `api/`, installed with uv. The app is called `app`, in `api/main.py`, and Python can load that file without a password or a running database. There is no file `api/routers.py`: Python would load it instead of our folder `api/routers/`. With your own CI instead of the part `ci`, add `npm --prefix web/api-types ci` and `npm --prefix web/api-types run check` there.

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
mkdir ../template-draft-vite-fastapi-api-types
```

**Stop if you see an error:** the name is taken. Write another one, here and in all later commands.

Download one file into it. On Windows, write `curl.exe` instead of `curl`:

```shell
curl -fsSL -o ../template-draft-vite-fastapi-api-types/api-types.patch https://raw.githubusercontent.com/nguyenquocduyloc/template-draft/main/patches/vite-fastapi/api-types.patch
```

This prints nothing. **Stop if you see an error:** the file may be cut off. Delete that new folder and begin this section again.

In all later commands, write `../template-draft-vite-fastapi-api-types/api-types.patch` instead of `../template-draft/patches/vite-fastapi/api-types.patch`. Keep the file: you need it to remove this part.

## 3. See what will be added

This looks whether the files fit, and changes nothing:

```shell
git --git-dir=.git apply --index --check ../template-draft/patches/vite-fastapi/api-types.patch
```

This prints nothing.

This shows them, and changes nothing:

```shell
git --git-dir=.git apply --check --summary ../template-draft/patches/vite-fastapi/api-types.patch
```

You see:

```text
 create mode 100644 .parts/api-types.toml
 create mode 100644 api/routers/health.py
 create mode 100644 web/api-types/.gitignore
 create mode 100644 web/api-types/package.json
 create mode 100644 web/api-types/types.js
```

**Stop if you see `error`, or no list.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/vite-fastapi/api-types.patch
```

This prints nothing.

## 5. Change a line in `api/main.py`

In `api/main.py`, look for the line `app = FastAPI()`. Put this in its place:

```text
from routers import health

app = FastAPI()
app.include_router(health.router)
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

## 7. Add to `AGENTS.md`

In `AGENTS.md`, add these rows at the end of the table under "Commands":

```text
| Install the tool that writes the types | `web/api-types/` | `npm ci` |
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

You see `Wrote web/api-types/api.d.ts`. Run this again after each change in `api/`. `web/api-types/types.js` shows how to use the types.

Choose the two files that this wrote:

```shell
git add web/api-types/package-lock.json web/api-types/api.d.ts
```

## 9. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file from step 3, and `A` or `M` before `api/main.py`, `web/vite.config.ts` and `AGENTS.md` if you changed it. The files from step 8 are in the list too.

Commit only these files.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. This part is not for your project.
- `No valid patches in input`: the downloaded file is not a part. Delete its new folder and [download it again](#only-this-part).
- `is beyond a symbolic link`: a folder of yours is a link to another place, and Git could overwrite files there. Do not go on. This needs a real folder with that name.
- `'--index' outside a repository`: this is not the top folder of a Git repository.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command. But Git has to hold `web/api-types/`: take that folder out of your `.gitignore`.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and begin again at step 3.

## Remove it again

**Do you want to keep a file of this part?** Then keep the whole part: its files need each other.

In the top folder of your project, [check for saved work](#before-you-start). You need the unchanged folder from step 2, or the `.patch` file that you kept.

```shell
git --git-dir=.git apply --index --reverse ../template-draft/patches/vite-fastapi/api-types.patch
```

This prints nothing.

**If you see `error`, nothing was removed.** Each line such as `error: FILE_NAME: patch does not apply` names a file that you changed, renamed or deleted. Begin this section again, and write `--exclude=FILE_NAME` after `--index` for each of them, with the name as the error shows it. That file stays yours. If you do not want it, delete it and run `git add` with its name.

In `api/main.py` and `web/vite.config.ts`, change back what you did in steps 5 and 6. Then run:

```shell
git add api/main.py web/vite.config.ts
```

Take out what the steps above wrote:

```shell
git rm web/api-types/package-lock.json web/api-types/api.d.ts
```

You see `rm 'web/api-types/api.d.ts'`. The installed packages stay in `web/api-types/node_modules/`. To add this part again, `web/api-types/` has to be gone first: delete `node_modules/` in it, move files of your own to another place, then delete the empty folder. Does your own code or CI use the types? Change that, and `git add` it.

Take the rows "Install the tool that writes the types" and "Write the types again, after a change in `api/`" with `web/api-types` out of `AGENTS.md`. If you changed it, run `git add AGENTS.md`.

Check the result:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file that you removed, and `M` before those that you changed. Then commit.

Several projects in one repository? Add this part once, at the top. `.parts/api-types.toml` is a note of what you took. No credit needed ([MIT-0](../../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
