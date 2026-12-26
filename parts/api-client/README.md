<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `api-client` to your project (Vite and FastAPI)

`web/` gets a function and types for each path of the API, made from the API's own description. This is called a client. The part `ci` fails when the two no longer fit.

It adds `api/health.py` and `web/orval.config.ts`. [Read the files first](../../patches/vite-fastapi/api-client.patch): each line that starts with `+` lands in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands are the same in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. Stop if one does not show what the page says. Ask the user before you change a file that exists. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `git status` shows no changes that are not committed (saved in Git).
- Your repository has a Vite app in `web/`, installed with npm, and a FastAPI app in `api/`, installed with uv. The app is called `app`, in `api/main.py`, and Python can load that file without a password or a running database. With your own CI instead of the part `ci`, add `npx orval --outdated` there, run in `web`.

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
git --git-dir=.git apply --index --check --summary ../template-draft/patches/vite-fastapi/api-client.patch
```

You see:

```text
 create mode 100644 .parts/api-client.toml
 create mode 100644 api/health.py
 create mode 100644 web/orval.config.ts
```

**Stop if you see `error`, or no lines at all.** See [If something goes wrong](#if-something-goes-wrong). If a folder in your project is a link to another place, the files land there.

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/vite-fastapi/api-client.patch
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

Then choose the file for your next commit:

```shell
git add api/main.py
```

## 6. Change a line in `web/vite.config.ts`

In `web/vite.config.ts`, look for the line `plugins: [react()],`. Put this in its place:

```text
  plugins: [react()],
  server: { proxy: { '/api/': { target: 'http://127.0.0.1:8000', rewrite: (path) => path.replace('/api', '') } } },
```

Does your line hold more? Keep that, and add only what is new here.

Then choose the file for your next commit:

```shell
git add web/vite.config.ts
```

## 7. Add a line to `AGENTS.md`

In `AGENTS.md`, add this row to the table under "Commands":

```text
| Make the API client again, after a change in `api/` | `web/` | `npx orval` |
```

No such table? Say the same there in your own words. No `AGENTS.md`? Skip this step.

Then choose the file for your next commit:

```shell
git add AGENTS.md
```

## 8. Install what it needs

Go into `web`:

```shell
cd web
```

This prints nothing.

Install [Orval](https://orval.dev), the tool that writes the client:

```shell
npm install --save-dev orval
```

You see `added`.

Write the client:

```shell
npx orval
```

You have a new file `src/api.ts`. Run this again after each change in `api/`. It knows the fields of an answer only if the path in the API says what it returns, as `api/health.py` does. Use Orval only for your own API: a description from a stranger can put a stranger's code into yours.

Let Git show what changed:

```shell
git status --short
```

Run `git add` with each file name that these steps changed or made, as shown there, but no folder.

Go back to the top folder:

```shell
cd ..
```

This prints nothing.

## 9. Check the result

```shell
git status --short
```

You see a single `A`, for added, before each file from step 3, and `A` or `M` before `api/main.py` and `web/vite.config.ts`, and `A` or `M` before `AGENTS.md` if you changed it. The files from step 8 are in the list too.

Next: commit these files, the way you always do.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: you have a file with that name. Your file stays as it is. Compare the files, and keep yours if it does the same.

  To take the other files of this part, leave out that file and the note in `.parts/`, for example:

  ```shell
  git --git-dir=.git apply --index --exclude=api/health.py --exclude=.parts/api-client.toml ../template-draft/patches/vite-fastapi/api-client.patch
  ```
- `'--index' outside a repository`: you are not in the top folder of your project, or it is not a Git repository yet. Nothing was added.
- `error` in step 4, although step 3 was fine: some files may be there already. `git status --short` shows them. Remove the cause, move those files out of your project and repeat step 4.

## Remove it again

Go to the top folder of your project. You need the folder from step 2 as it was then.

```shell
git --git-dir=.git apply --index --reverse ../template-draft/patches/vite-fastapi/api-client.patch
```

This prints nothing. If you left out a file, write the same `--exclude` words after `--index`.

```shell
git status --short
```

You see `D`, for deleted, before each file. If you added a row to `AGENTS.md`, take it out and run `git add AGENTS.md`. Then take out by hand what the steps above changed: the lines in `api/main.py` and `web/vite.config.ts`, and the file `web/src/api.ts`. In `web`, run `npm uninstall orval`. Then commit.

**If you see `error`, nothing was removed:** a file has changed since. Keep it, and take out by hand what you no longer want.

Several projects in one repository? Add this part once, at the top. `.parts/api-client.toml` is a note of what you took. You can delete it. The files are yours, no credit needed ([MIT-0](../../LICENSE)). We run the commands every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
