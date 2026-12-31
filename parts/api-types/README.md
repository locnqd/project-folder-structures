<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `api-types` to your project (Vite and FastAPI)

`web/` gets its types from `api/`, and `ci` fails when they differ.

It adds `api/routers/health.py`, `web/api-types/.gitignore`, `web/api-types/package.json` and `web/api-types/types.js`. [Read the files first](../../patches/vite-fastapi/api-types.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave out only this part. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- A later step may ask you to change a file by hand. Look first with `git ls-files -s NAME`, with the name of that file for `NAME`. It prints nothing for a file that is not saved in Git, and a line that begins with `120000` for a link to another place. Do not change such a file through this page.
- A later step adds files. Does `add` name one with `keep`? It is yours: leave it as it is, and take its name out of the `git` commands of the later steps, unless it is saved in Git, is no link, and you want in it what a step says. A command with no name left? Skip it.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, and `api/main.py`, `web/vite.config.ts` and `AGENTS.md` if they have `??`, but never `.env`.
- `web/api-types/` must not exist. In the top folder of your project, `git ls-files --cached --others --directory -- ":(icase)web/api-types"` prints nothing. If it prints something, this part cannot be added now. Nor does it fit a project with npm workspaces (`workspaces` in a `package.json`). Your repository has a Vite app in `web/`, installed with npm, and a FastAPI app in `api/`, installed with uv. The app is called `app`, in `api/main.py`, and Python can load that file without a password or a running database. There is no file `api/routers.py`: Python would load it instead of our folder `api/routers/`. With your own CI instead of the part `ci`, add `npm --prefix web/api-types ci` and `npm --prefix web/api-types run check` there.

## 1. Go to the top folder of your project

Open a terminal, the window where you type commands. Go to your project and run:

```shell
git rev-parse --show-prefix
```

You see an empty line. If not, go to the folder above and repeat.

## 2. Download the parts next to your project

```shell
git clone https://github.com/locnqd/project-folder-structures ../project-folder-structures
```

If it says `already exists`, write any name that is not taken yet, such as `../project-folder-structures-2`, here and in all later commands.

The commands below run the script [`part.sh`](../../part.sh) from that folder. It uses Git and the tools that come with Git. You can read it first. On Windows, one of them can take half a minute.

## 3. See what will be added

This changes nothing:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look vite-fastapi/api-types
```

You see:

```text
vite-fastapi/api-types at the top folder
  add api/routers/health.py
  add web/api-types/.gitignore
  add web/api-types/package.json
  add web/api-types/types.js
Nothing was changed.
```

- `keep`: you have a file of that name, and it stays as it is. This part is not for your project.

**Does it end with `Nothing to add.`?** Then you have these files, or a line says why one is left out. No note is written: skip all other steps.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 4. Add the files

Do not commit yet: step 9 comes first.

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add vite-fastapi/api-types
```

You see:

```text
vite-fastapi/api-types at the top folder
  add api/routers/health.py
  add web/api-types/.gitignore
  add web/api-types/package.json
  add web/api-types/types.js
Added. The note is .parts/vite-fastapi.api-types.top.toml.
Now run `git commit`.
```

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

You see a single `A`, for added, before each file on a line that begins with `add` and before the note, and `A` or `M` before `api/main.py`, `web/vite.config.ts` and `AGENTS.md` if you changed it. The files from step 8 are in the list too.

Save them in Git:

```shell
git commit -m "Add the files of api-types"
```

## If something goes wrong

- A line that begins with `stop:` says what to do.
- An error that names `part.sh`, without `stop:`: the folder from step 2 is not at `../project-folder-structures`. Write its real place in the command.
- A line that says your `.gitignore` ignores a file of this part: the file is added all the same. But Git has to hold `web/api-types/`: take that folder out of your `.gitignore`.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command.
- Did you or your computer stop `add` in the middle? Files may be there with no note. This shows them, with `A` or `??`:

  ```shell
  git status --short --untracked-files=all
  ```

  Choose them and take them out. Write only the names that `add` printed with `add` and that `git status` shows: `add` prints this list before it writes. Is the list gone from your screen, or are you not sure whether you wrote in a file? Then leave that file alone. Any other file is yours. If it shows the note, `.parts/vite-fastapi.api-types.top.toml` (with another path, its name holds your path), add that name to both commands too. Then begin again at step 3.

  ```shell
  git add api/routers/health.py web/api-types/.gitignore web/api-types/package.json web/api-types/types.js
  ```

  ```shell
  git rm -f api/routers/health.py web/api-types/.gitignore web/api-types/package.json web/api-types/types.js
  ```

## Remove it again

**Do you want to keep a file of this part?** Then keep the whole part: its files need each other.

[Check for saved work](#before-you-start). You need the folder from step 2. Has it gone? Do that step again. Is your note `.parts/api-types.toml`, without a path, or is there no note at all? Then see [Added it without a path?](#added-it-without-a-path).

In the top folder of your project:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part remove vite-fastapi/api-types
```

You see:

```text
removed: api/routers/health.py
removed: web/api-types/.gitignore
removed: web/api-types/package.json
removed: web/api-types/types.js
```

A line with `kept` names a file that stays. It is yours. If you do not need it, delete it and run `git add` with its name. A line with `gone already` names a file that is not there any more.

In `api/main.py` and `web/vite.config.ts`, change back what you did in steps 5 and 6. Then run:

```shell
git add api/main.py web/vite.config.ts
```

Did `add` name a file of `web/api-types/` with `keep`? It is yours: take its name out of this command. Then take out what the steps above wrote:

```shell
git rm web/api-types/package-lock.json web/api-types/api.d.ts
```

You see `rm 'web/api-types/api.d.ts'`. The installed packages stay in `web/api-types/node_modules/`. To add this part again, `web/api-types/` has to be gone first: delete `node_modules/` in it, move files of your own to another place, then delete the empty folder. Does your own code or CI use the types? Change that, and `git add` it.

Take the rows "Install the tool that writes the types" and "Write the types again, after a change in `api/`" with `web/api-types` out of `AGENTS.md`. If you changed it, run `git add AGENTS.md`.

Check the result:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file that was removed and before the note, and `M` before those that you changed.

Then:

```shell
git commit -m "Remove the files of api-types"
```

## Added it without a path?

Older pages of this collection added these files with `git apply`. Then your note is `.parts/api-types.toml`, without a path, and `part remove` does not read it. Take the files out with Git, after you [check for saved work](#before-you-start).

In the top folder of your project, first look whether anybody changed one of them. This only reads:

```shell
git --no-pager log --oneline --name-only -- api/routers/health.py web/api-types/.gitignore web/api-types/package.json web/api-types/types.js
```

A name that you see more than once was changed by somebody. A name that you do not see is not saved, or not there.

Take out of the next command each such name, and each file in which you or anybody else wrote: Git would delete that file. The note stays in the command.

**No `.parts/api-types.toml`?** Older pages told some readers to leave it out. Then leave it out of the command, and also each file that you had before you took these: it is yours. No name left? Then skip the command.

```shell
git rm api/routers/health.py web/api-types/.gitignore web/api-types/package.json web/api-types/types.js .parts/api-types.toml
```

In `api/main.py` and `web/vite.config.ts`, change back what you did in steps 5 and 6. Then run:

```shell
git add api/main.py web/vite.config.ts
```

Did `add` name a file of `web/api-types/` with `keep`? It is yours: take its name out of this command. Then take out what the steps above wrote:

```shell
git rm web/api-types/package-lock.json web/api-types/api.d.ts
```

You see `rm 'web/api-types/api.d.ts'`. The installed packages stay in `web/api-types/node_modules/`. To add this part again, `web/api-types/` has to be gone first: delete `node_modules/` in it, move files of your own to another place, then delete the empty folder. Does your own code or CI use the types? Change that, and `git add` it.

Take the rows "Install the tool that writes the types" and "Write the types again, after a change in `api/`" with `web/api-types` out of `AGENTS.md`. If you changed it, run `git add AGENTS.md`.

Then:

```shell
git commit -m "Remove the files of api-types"
```

Several projects in one repository? Add this part once, at the top. `.parts/vite-fastapi.api-types.top.toml` is a note of what you took. No credit needed ([MIT-0](../../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
