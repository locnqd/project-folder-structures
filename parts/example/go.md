<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `example` to your project (Go)

A small example for the people who use your code. Your tests run it, so you see when it no longer works.

It adds `example_test.go`. [Read the files first](../../patches/go/example.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave out only this part. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- A later step may ask you to change a file by hand. Look first with `git ls-files -s NAME`, with the name of that file for `NAME`. It prints nothing for a file that is not saved in Git, and a line that begins with `120000` for a link to another place. Do not change such a file through this page.
- A later step adds files. Does `add` name one with `keep`? It is yours: leave it as it is, and take its name out of the `git` commands of the later steps, unless it is saved in Git, is no link, and you want in it what a step says. A command with no name left? Skip it.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, but never `.env`.
- Your Go files are in the top folder of your project, beside `go.mod`.
- Several projects in one repository? See [how the commands change](#several-projects-in-one-repository).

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
git -c alias.part='!sh ../project-folder-structures/part.sh' part look go/example
```

You see:

```text
go/example at the top folder
  add example_test.go
Nothing was changed.
```

- `keep`: you have a file of that name, and it stays as it is. Keep your own file. Copy the function `Example_itWorks` if you want it, under a name that is not used yet. It needs `fmt` among the imports of your file.

**Does it end with `Nothing to add.`?** Then you have these files, or a line says why one is left out. No note is written: skip all other steps.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 4. Add the files

Do not commit yet: step 6 comes first.

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add go/example
```

You see:

```text
go/example at the top folder
  add example_test.go
Added. The note is .parts/go.example.top.toml.
Now run `git commit`.
```

## 5. Make it fit your project

In `example_test.go`, replace `package main` with the `package` line of your Go files. A program has it already.

Then choose your changes for the next commit:

```shell
git add example_test.go
```

## 6. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file on a line that begins with `add` and before the note.

Then run:

```shell
go test ./...
```

You see `ok` without `FAIL`.

Save them in Git:

```shell
git commit -m "Add the files of example"
```

## If something goes wrong

- A line that begins with `stop:` says what to do.
- An error that names `part.sh`, without `stop:`: the folder from step 2 is not at `../project-folder-structures`. Write its real place in the command.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command.
- Did you or your computer stop `add` in the middle? Files may be there with no note. This shows them, with `A` or `??`:

  ```shell
  git status --short --untracked-files=all
  ```

  Choose them and take them out. Write only the names that `add` printed with `add` and that `git status` shows: `add` prints this list before it writes. Is the list gone from your screen, or are you not sure whether you wrote in a file? Then leave that file alone. Any other file is yours. If it shows the note, `.parts/go.example.top.toml` (with another path, its name holds your path), add that name to both commands too. Then begin again at step 3.

  ```shell
  git add example_test.go
  ```

  ```shell
  git rm -f example_test.go
  ```

## Remove it again

[Check for saved work](#before-you-start). You need the folder from step 2. Has it gone? Do that step again. Is your note `.parts/example.toml`, without a path, or is there no note at all? Then see [Added it without a path?](#added-it-without-a-path).

In the top folder of your project:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part remove go/example
```

You see:

```text
removed: example_test.go
```

Did you change `example_test.go`, as step 5 says? Then you see `kept, because you changed it or took it out of Git: example_test.go` in place of its `removed:` line.

A line with `kept` names a file that stays. It is yours. If you do not need it, delete it and run `git add` with its name. A line with `gone already` names a file that is not there any more.

Was this the last test that `go test ./...` runs? Take its row "Test" out of `AGENTS.md`, from the table "Commands". A row that you worded yourself stays as you wrote it. If you changed it, run `git add AGENTS.md`.

Check the result:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file that was removed and before the note, and `M` before those that you changed.

Then:

```shell
git commit -m "Remove the files of example"
```

## Several projects in one repository

Is your project in a folder such as `packages/ui`? Write `=packages/ui` right behind `go/example`, in `look`, `add` and `remove`:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look go/example=packages/ui
```

- **Commands that begin with `git`:** run them in the top folder, and write `packages/ui/` before each file of your project, but not before a file in the top folder, such as the lock file of a workspace.
- **The note** is then `.parts/go.example.packages.ui.toml`.
- **Other commands**, such as `go test ./...`: run them in `packages/ui`.
- **An `AGENTS.md` in the top folder:** if its row "Test" is for all projects, take it and "Test one member" out only with the last test of all, not of `packages/ui`. Run `git add` for each `AGENTS.md` that you changed.

## Added it without a path?

Older pages of this collection added these files with `git apply`. Then your note is `.parts/example.toml`, without a path, and `part remove` does not read it. Take the files out with Git, after you [check for saved work](#before-you-start). Are they inside a folder of your project, such as `packages/ui/`? Then write `packages/ui/` before each name in the commands below.

In the top folder of your project, first look whether anybody changed one of them. This only reads:

```shell
git --no-pager log --oneline --name-only -- example_test.go
```

A name that you see more than once was changed by somebody. A name that you do not see is not saved, or not there.

Take out of the next command each such name, and each file in which you or anybody else wrote: Git would delete that file. The note stays in the command.

**No `.parts/example.toml`?** Older pages told some readers to leave it out. Then leave it out of the command, and also each file that you had before you took these: it is yours. No name left? Then skip the command.

```shell
git rm example_test.go .parts/example.toml
```

Was this the last test that `go test ./...` runs? Take its row "Test" out of `AGENTS.md`, from the table "Commands". A row that you worded yourself stays as you wrote it. If you changed it, run `git add AGENTS.md`.

Then:

```shell
git commit -m "Remove the files of example"
```

`.parts/go.example.top.toml` is a note of what you took. No credit needed ([MIT-0](../../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
