<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `gitignore` to your project (Go)

Keeps files such as build results and settings with passwords out of Git, also for everybody who gets a copy of your project.

It adds `.gitignore`. [Read the files first](../../patches/go/gitignore.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave out only this part. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- A later step may ask you to change a file by hand. Look first with `git ls-files -s NAME`, with the name of that file for `NAME`. It prints nothing for a file that is not saved in Git, and a line that begins with `120000` for a link to another place. Do not change such a file through this page.
- A later step adds files. Does `add` name one with `keep`? It is yours: leave it as it is, and take its name out of the `git` commands of the later steps, unless it is saved in Git, is no link, and you want in it what a step says. A command with no name left? Skip it.
- A line with `!` in this `.gitignore` can bring back a file that you ignore on purpose. To keep just that file ignored, write its path relative to this `.gitignore`, starting with `/`, after that line. Then run `git add .gitignore`.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, but never `.env`.
- Several projects in one repository? See [how the commands change](#several-projects-in-one-repository).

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

If it says `already exists`, write any name that is not taken yet, such as `../template-draft-2`, here and in all later commands.

The commands below run the script [`part.sh`](../../part.sh) from that folder. It uses Git and the tools that come with Git. You can read it first. On Windows, one of them can take half a minute.

## 3. See what will be added

This changes nothing:

```shell
git -c alias.part='!sh ../template-draft/part.sh' part look go/gitignore
```

You see:

```text
go/gitignore at the top folder
  add .gitignore
Nothing was changed.
```

- `keep`: you have a file of that name, and it stays as it is. Keep your own `.gitignore`. Add the lines that it does not have yet. A line with `!` can bring back a file that you ignore on purpose: to keep just that file ignored, write its path relative to this `.gitignore`, starting with `/`, after that line. Then run `git add .gitignore`.

**Does it end with `Nothing to add.`?** Then you have these files, or a line says why one is left out. No note is written: skip all other steps.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 4. Add the files

Do not commit yet: step 6 comes first.

```shell
git -c alias.part='!sh ../template-draft/part.sh' part add go/gitignore
```

You see:

```text
go/gitignore at the top folder
  add .gitignore
Added. The note is .parts/go.gitignore.top.toml.
Now run `git commit`.
```

## 5. Make it fit your project

In `.gitignore`, add the name of your program, if you have one, with `/` before it, as in `/PROGRAM_NAME` (on Windows `/PROGRAM_NAME.exe`): `go build` puts the program into the folder where you run it, here the folder of your project. Without `/`, Git would also leave out each folder and file with that name. Is your program in `cmd/PROGRAM_NAME/`? Then add no line: build it with `go build -o bin/ ./cmd/PROGRAM_NAME`, and this file leaves `bin/` out.

Then choose your changes for the next commit:

```shell
git add .gitignore
```

## 6. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file on a line that begins with `add` and before the note.

Save them in Git:

```shell
git commit -m "Add the files of gitignore"
```

## If something goes wrong

- A line that begins with `stop:` says what to do.
- An error that names `part.sh`, without `stop:`: the folder from step 2 is not at `../template-draft`. Write its real place in the command.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command.
- Did you or your computer stop `add` in the middle? Files may be there with no note. This shows them, with `A` or `??`:

  ```shell
  git status --short --untracked-files=all
  ```

  Choose them and take them out. Write only the names that `add` printed with `add` and that `git status` shows: `add` prints this list before it writes. Is the list gone from your screen, or are you not sure whether you wrote in a file? Then leave that file alone. Any other file is yours. If it shows the note, `.parts/go.gitignore.top.toml` (with another path, its name holds your path), add that name to both commands too. Then begin again at step 3.

  ```shell
  git add .gitignore
  ```

  ```shell
  git rm -f .gitignore
  ```

## Remove it again

[Check for saved work](#before-you-start). You need the folder from step 2. Has it gone? Do that step again. Is your note `.parts/gitignore.toml`, without a path, or is there no note at all? Then see [Added it without a path?](#added-it-without-a-path).

In the top folder of your project:

```shell
git -c alias.part='!sh ../template-draft/part.sh' part remove go/gitignore
```

You see:

```text
removed: .gitignore
```

Did you change `.gitignore`, as step 5 says? Then you see `kept, because you changed it or took it out of Git: .gitignore` in place of its `removed:` line.

A line with `kept` names a file that stays. It is yours. If you do not need it, delete it and run `git add` with its name. A line with `gone already` names a file that is not there any more.

Check the result:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file that was removed and before the note. Without a `.gitignore`, Git shows `.env` and build results as new files. Never commit them: name them in an ignore file of your own.

Then:

```shell
git commit -m "Remove the files of gitignore"
```

## Several projects in one repository

Is your project in a folder such as `packages/ui`? Write `=packages/ui` right behind `go/gitignore`, in `look`, `add` and `remove`:

```shell
git -c alias.part='!sh ../template-draft/part.sh' part look go/gitignore=packages/ui
```

- **Commands that begin with `git`:** run them in the top folder, and write `packages/ui/` before each file of your project, but not before a file in the top folder, such as the lock file of a workspace.
- **The note** is then `.parts/go.gitignore.packages.ui.toml`.

## Added it without a path?

Older pages of this collection added these files with `git apply`. Then your note is `.parts/gitignore.toml`, without a path, and `part remove` does not read it. Take the files out with Git, after you [check for saved work](#before-you-start). Are they inside a folder of your project, such as `packages/ui/`? Then write `packages/ui/` before each name in the commands below.

In the top folder of your project, first look whether anybody changed one of them. This only reads:

```shell
git --no-pager log --oneline --name-only -- .gitignore
```

A name that you see more than once was changed by somebody. A name that you do not see is not saved, or not there.

Take out of the next command each such name, and each file in which you or anybody else wrote: Git would delete that file. The note stays in the command.

**No `.parts/gitignore.toml`?** Older pages told some readers to leave it out. Then leave it out of the command, and also each file that you had before you took these: it is yours. No name left? Then skip the command.

```shell
git rm .gitignore .parts/gitignore.toml
```

Then:

```shell
git commit -m "Remove the files of gitignore"
```

`.parts/go.gitignore.top.toml` is a note of what you took. No credit needed ([MIT-0](../../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
