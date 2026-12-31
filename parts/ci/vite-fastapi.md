<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `ci` to your project (Vite and FastAPI)

GitHub tests every pull request, a change that somebody proposes, and every push to your main branch. This is called CI.

It adds `.github/workflows/check.yml`. [Read the files first](../../patches/vite-fastapi/ci.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave out only this part. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- A later step may ask you to change a file by hand. Look first with `git ls-files -s NAME`, with the name of that file for `NAME`. It prints nothing for a file that is not saved in Git, and a line that begins with `120000` for a link to another place. Do not change such a file through this page.
- A later step adds files. Does `add` name one with `keep`? It is yours: leave it as it is, and take its name out of the `git` commands of the later steps, unless it is saved in Git, is no link, and you want in it what a step says. A command with no name left? Skip it.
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

```shell
git clone https://github.com/locnqd/project-folder-structures ../project-folder-structures
```

If it says `already exists`, write any name that is not taken yet, such as `../project-folder-structures-2`, here and in all later commands.

The commands below run the script [`part.sh`](../../part.sh) from that folder. It uses Git and the tools that come with Git. You can read it first. On Windows, one of them can take half a minute.

## 3. See what will be added

This changes nothing:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look vite-fastapi/ci
```

You see:

```text
vite-fastapi/ci at the top folder
  add .github/workflows/check.yml
Nothing was changed.
```

- `keep`: you have a file of that name, and it stays as it is. Your project already has a check. If it runs your tests, you do not need this part. If not, copy whole steps that it lacks.

**Does it end with `Nothing to add.`?** Then you have these files, or a line says why one is left out. No note is written: skip all other steps.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 4. Add the files

Do not commit yet: step 6 comes first.

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add vite-fastapi/ci
```

You see:

```text
vite-fastapi/ci at the top folder
  add .github/workflows/check.yml
Added. The note is .parts/vite-fastapi.ci.top.toml.
Now run `git commit`.
```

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

You see a single `A`, for added, before each file on a line that begins with `add` and before the note.

Save them in Git:

```shell
git commit -m "Add the files of ci"
```

## If something goes wrong

- A line that begins with `stop:` says what to do.
- An error that names `part.sh`, without `stop:`: the folder from step 2 is not at `../project-folder-structures`. Write its real place in the command.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command.
- Did you or your computer stop `add` in the middle? Files may be there with no note. This shows them, with `A` or `??`:

  ```shell
  git status --short --untracked-files=all
  ```

  Choose them and take them out. Write only the names that `add` printed with `add` and that `git status` shows: `add` prints this list before it writes. Is the list gone from your screen, or are you not sure whether you wrote in a file? Then leave that file alone. Any other file is yours. If it shows the note, `.parts/vite-fastapi.ci.top.toml` (with another path, its name holds your path), add that name to both commands too. Then begin again at step 3.

  ```shell
  git add .github/workflows/check.yml
  ```

  ```shell
  git rm -f .github/workflows/check.yml
  ```

## Remove it again

[Check for saved work](#before-you-start). You need the folder from step 2. Has it gone? Do that step again. Is your note `.parts/ci.toml`, without a path, or is there no note at all? Then see [Added it without a path?](#added-it-without-a-path).

In the top folder of your project:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part remove vite-fastapi/ci
```

You see:

```text
removed: .github/workflows/check.yml
```

Did you change `.github/workflows/check.yml`, as step 5 says? Then you see `kept, because you changed it or took it out of Git: .github/workflows/check.yml` in place of its `removed:` line.

A line with `kept` names a file that stays. It is yours. If you do not need it, delete it and run `git add` with its name. A line with `gone already` names a file that is not there any more.

Check the result:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file that was removed and before the note.

Then:

```shell
git commit -m "Remove the files of ci"
```

## Added it without a path?

Older pages of this collection added these files with `git apply`. Then your note is `.parts/ci.toml`, without a path, and `part remove` does not read it. Take the files out with Git, after you [check for saved work](#before-you-start).

In the top folder of your project, first look whether anybody changed one of them. This only reads:

```shell
git --no-pager log --oneline --name-only -- .github/workflows/check.yml
```

A name that you see more than once was changed by somebody. A name that you do not see is not saved, or not there.

Take out of the next command each such name, and each file in which you or anybody else wrote: Git would delete that file. The note stays in the command.

**No `.parts/ci.toml`?** Older pages told some readers to leave it out. Then leave it out of the command, and also each file that you had before you took these: it is yours. No name left? Then skip the command.

```shell
git rm .github/workflows/check.yml .parts/ci.toml
```

Then:

```shell
git commit -m "Remove the files of ci"
```

Several projects in one repository? Add this part once, at the top. `.parts/vite-fastapi.ci.top.toml` is a note of what you took. No credit needed ([MIT-0](../../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
