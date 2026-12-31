<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `decisions` to your project

One short page per decision that somebody will question later.

At the usual path you get this. [Read the files first](../../patches/decisions.patch): lines with `+` land in your project.

```text
my-project/
    docs/decisions/README.md
```

You choose the path, and you add only what you do not have: a file of yours is never overwritten.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell and bash.

**Coding agents:** run these commands as they are, with the path that the user chose. Stop at a line that begins with `stop:` or `error`. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- A later step may ask you to change a file by hand. Look first with `git ls-files -s NAME`, with the name of that file for `NAME`. It prints nothing for a file that is not saved in Git, and a line that begins with `120000` for a link to another place. Do not change such a file through this page.
- A later step adds files. Does `add` name one with `keep`? It is yours: leave it as it is, and take its name out of the `git` commands of the later steps, unless it is saved in Git, is no link, and you want in it what a step says. A command with no name left? Skip it.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, and `AGENTS.md` if it has `??`, but never `.env`.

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

## 3. Choose the path

**Do you have a folder for this already? Then use its path below, in each command.** If not, take `docs/decisions`. Other paths:

- `docs/adr`: you call these pages ADRs, architecture decision records.
- `docs/architecture/decisions`: you keep what is about the architecture in one folder.

A path begins at the top folder of your project. It has only the letters a to z, digits and `. _ - /`.

## 4. See what will be added

This changes nothing:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look decisions=docs/decisions
```

You see:

```text
decisions at docs/decisions
  add docs/decisions/README.md
Put this row into the table "Where new things go" in AGENTS.md:
| A choice that somebody will question later | `docs/decisions/`, see its README if there is one |
Nothing was changed.
```

Do you have files there already? Then some lines differ, and all your files stay as they are:

- `keep`: you have a file of that name.
- `leave out`: our `README.md`, because the folder holds other files already.
- `You have ... already`: you may keep these files in another folder. Then write that path instead.

**Does it end with `Nothing to add.`?** Then no note is written. If you want the row that it printed, put it into `AGENTS.md` as in step 6. Then run `git add` with the name of each file that you changed, commit, and skip all other steps.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 5. Add the files

Do not commit yet: the row for `AGENTS.md` comes first.

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add decisions=docs/decisions
```

You see:

```text
decisions at docs/decisions
  add docs/decisions/README.md
Put this row into the table "Where new things go" in AGENTS.md:
| A choice that somebody will question later | `docs/decisions/`, see its README if there is one |
Added. The note is .parts/decisions.docs.decisions.toml.
Now run `git commit`.
```

## 6. Add a row to `AGENTS.md`

Must you leave `AGENTS.md` as it is ([Before you start](#before-you-start))? Then skip this step and the command `part check`.

`add` printed a row. Add it at the end of the table under "Where new things go" in `AGENTS.md`:

```text
| A choice that somebody will question later | `docs/decisions/`, see its README if there is one |
```

Did `add` print something else, for another path or fewer rows? Then copy what it printed. No such table? Say the same in your own words. No `AGENTS.md`? Skip this step and the command `part check`. Did `add` print no row? Then `AGENTS.md` holds its paths already: go on to the next step.

Then run:

```shell
git add AGENTS.md
```

This prints nothing.

## 7. Check and save

This looks in `AGENTS.md` for each path of what you added this way, as its row writes it, between backticks: your own words may differ, the path may not.

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part check
```

You see:

```text
AGENTS.md contains the paths of decisions at docs/decisions.
```

Did you add several parts this way? Then you see a line for each that has a row for `AGENTS.md`.

```shell
git status --short --untracked-files=no
```

You see `A`, for added, before each file on a line that begins with `add` and before the note, and `A` or `M` before `AGENTS.md` if you changed it.

Save them in Git:

```shell
git commit -m "Add the files of decisions"
```

## Take the README file out again

You may not want it. Do this only once a folder holds a file of yours that is saved in Git (committed): Git keeps no empty folder, so without one, other people would not get it.

First look whether anybody changed one of them. This only reads:

```shell
git --no-pager log --oneline --name-only -- docs/decisions/README.md
```

In the usual case you see one line that begins with letters and digits, for the commit (a saved step) that added the folders, and below it each name once. A name that you see more than once was changed by somebody. A name that you do not see is not saved, or not there. Leave both out of the next command. No name left? Then skip the next two commands.

Take out of the command each name that `look` did not show with `add`, and each `README.md` in which you or anybody else wrote: Git would delete that file.

```shell
git rm docs/decisions/README.md
```

Then:

```shell
git commit -m "Take out the README files"
```

Took it out? Then `part remove` finds no file and says `None of its files is at ...`. To remove the note too, run `git rm .parts/decisions.docs.decisions.toml` and commit. With another path, take the name of the note that `add` printed.

## If something goes wrong

- A line that begins with `stop:` says what to do.
- An error that names `part.sh`, without `stop:`: the folder from step 2 is not at `../project-folder-structures`. Write its real place in the command.
- Did you or your computer stop `add` in the middle? Files may be there with no note. This shows them, with `A` or `??`:

  ```shell
  git status --short --untracked-files=all
  ```

  Choose them and take them out. Write only the names that `add` printed with `add` and that `git status` shows: `add` prints this list before it writes. Is the list gone from your screen, or are you not sure whether you wrote in a file? Then leave that file alone. Any other file is yours. If it shows the note, `.parts/decisions.docs.decisions.toml` (with another path, its name holds your path), add that name to both commands too. Then begin again at step 4.

  ```shell
  git add docs/decisions/README.md
  ```

  ```shell
  git rm -f docs/decisions/README.md
  ```

## Remove it again

[Check for saved work](#before-you-start). You need the folder from step 2. Has it gone? Do that step again. Is your note `.parts/decisions.toml`, without a path, or is there no note at all? Then see [Added it without a path?](#added-it-without-a-path).

In the top folder of your project:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part remove decisions=docs/decisions
```

You see:

```text
removed: docs/decisions/README.md
AGENTS.md still names it. If you added a row for it, take that row out yourself.
```

A line with `kept` names a file that you changed. It stays yours. A line with `gone already` names a file that is not there any more.

Did you rename the folder? Then `remove` stops: give the folder its old name back, and run the command again.

Take out of `AGENTS.md` only the row that you added in step 6, and no other. Did you add none? Then change nothing. At the usual path, it is:

```text
| A choice that somebody will question later | `docs/decisions/`, see its README if there is one |
```

If you changed it, run:

```shell
git add AGENTS.md
```

This prints nothing.

Does a page that stays link to one that is gone? Take that link out, and run `git add` with the name of the page that stays.

Check the result:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file that was removed and before the note, and `M` before each file that you changed here.

Then:

```shell
git commit -m "Remove the files of decisions"
```

## Added it without a path?

Older pages of this collection put the files at one fixed place. Then your note is `.parts/decisions.toml`, without a path, and `part remove` does not read it. Take the files out with Git, after you [check for saved work](#before-you-start).

In the top folder of your project, first look whether anybody changed one of them. This only reads:

```shell
git --no-pager log --oneline --name-only -- docs/decisions/README.md
```

A name that you see more than once was changed by somebody. A name that you do not see is not saved, or not there.

Take out of the next command each such name, and each file in which you or anybody else wrote: Git would delete that file. The note stays in the command.

**No `.parts/decisions.toml`?** Older pages told some readers to leave it out. Then leave it out of the command, and also each file that you had before you took these: it is yours. No name left? Then skip the command.

```shell
git rm docs/decisions/README.md .parts/decisions.toml
```

Take out of `AGENTS.md` only the row that came with `decisions`, if it is there, and no other:

```text
| A choice that somebody will question later | `docs/decisions/`, see its README |
```

If you changed it, run `git add AGENTS.md`.

Does a page that stays link to one that is gone? Take that link out, and run `git add` with the name of the page that stays.

Then:

```shell
git commit -m "Remove the files of decisions"
```

Files in `.parts/` are notes of what you took. No credit needed ([MIT-0](../../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
