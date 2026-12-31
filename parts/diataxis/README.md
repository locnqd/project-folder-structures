<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `diataxis` to your project

Four folders for pages: lessons, steps, facts and explanations, instead of one pile of pages. Put them where their readers look. The method is [Diátaxis](https://diataxis.fr/).

At the usual path you get this. [Read the files first](../../patches/diataxis.patch): lines with `+` land in your project.

```text
my-project/
    docs/user/
        explanation/README.md
        how-to/README.md
        reference/README.md
        tutorials/README.md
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

**Do you have a folder for this already? Then use its path below, in each command.** If not, take `docs/user`. Other paths:

- `docs/dev`: the pages are for people who change the project.
- `docs`: one set of these folders for everybody is enough.

A path begins at the top folder of your project. It has only the letters a to z, digits and `. _ - /`.

Do you make a website from these pages with a tool such as [MkDocs](https://www.mkdocs.org/user-guide/writing-your-docs/) or [Docusaurus](https://docusaurus.io/docs/create-doc)? It may publish each `README.md` as the first page of its folder. [Take them out](#take-the-readme-files-out-again) once you have pages of your own.

## 4. See what will be added

This changes nothing:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look diataxis=docs/user
```

You see:

```text
diataxis at docs/user
  add docs/user/explanation/README.md
  add docs/user/how-to/README.md
  add docs/user/reference/README.md
  add docs/user/tutorials/README.md
Put this row into the table "Where new things go" in AGENTS.md:
| For people who use or change the project: a lesson, the steps to a goal, facts to look up, or how something works | `docs/user/tutorials/`, `docs/user/how-to/`, `docs/user/reference/` or `docs/user/explanation/` |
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
git -c alias.part='!sh ../project-folder-structures/part.sh' part add diataxis=docs/user
```

You see:

```text
diataxis at docs/user
  add docs/user/explanation/README.md
  add docs/user/how-to/README.md
  add docs/user/reference/README.md
  add docs/user/tutorials/README.md
Put this row into the table "Where new things go" in AGENTS.md:
| For people who use or change the project: a lesson, the steps to a goal, facts to look up, or how something works | `docs/user/tutorials/`, `docs/user/how-to/`, `docs/user/reference/` or `docs/user/explanation/` |
Added. The note is .parts/diataxis.docs.user.toml.
Now run `git commit`.
```

## 6. Add a row to `AGENTS.md`

Must you leave `AGENTS.md` as it is ([Before you start](#before-you-start))? Then skip this step and the command `part check`.

`add` printed a row. Add it at the end of the table under "Where new things go" in `AGENTS.md`:

```text
| For people who use or change the project: a lesson, the steps to a goal, facts to look up, or how something works | `docs/user/tutorials/`, `docs/user/how-to/`, `docs/user/reference/` or `docs/user/explanation/` |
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
AGENTS.md contains the paths of diataxis at docs/user.
```

Did you add several parts this way? Then you see a line for each that has a row for `AGENTS.md`.

```shell
git status --short --untracked-files=no
```

You see `A`, for added, before each file on a line that begins with `add` and before the note, and `A` or `M` before `AGENTS.md` if you changed it.

Save them in Git:

```shell
git commit -m "Add the files of diataxis"
```

## Take the README files out again

You may not want them. Do this only once each of these folders holds a file of yours that is saved in Git (committed): Git keeps no empty folder, so without one, other people would not get it. You may do this for some of the folders only: take the other names out of the command.

First look whether anybody changed one of them. This only reads:

```shell
git --no-pager log --oneline --name-only -- docs/user/explanation/README.md docs/user/how-to/README.md docs/user/reference/README.md docs/user/tutorials/README.md
```

In the usual case you see one line that begins with letters and digits, for the commit (a saved step) that added the folders, and below it each name once. A name that you see more than once was changed by somebody. A name that you do not see is not saved, or not there. Leave both out of the next command. No name left? Then skip the next two commands.

Take out of the command each name that `look` did not show with `add`, and each `README.md` in which you or anybody else wrote: Git would delete that file.

```shell
git rm docs/user/explanation/README.md docs/user/how-to/README.md docs/user/reference/README.md docs/user/tutorials/README.md
```

Then:

```shell
git commit -m "Take out the README files"
```

Took them all out? Then `part remove` finds no file and says `None of its files is at ...`. To remove the note too, run `git rm .parts/diataxis.docs.user.toml` and commit. With another path, take the name of the note that `add` printed.

## If something goes wrong

- A line that begins with `stop:` says what to do.
- An error that names `part.sh`, without `stop:`: the folder from step 2 is not at `../project-folder-structures`. Write its real place in the command.
- Did you or your computer stop `add` in the middle? Files may be there with no note. This shows them, with `A` or `??`:

  ```shell
  git status --short --untracked-files=all
  ```

  Choose them and take them out. Write only the names that `add` printed with `add` and that `git status` shows: `add` prints this list before it writes. Is the list gone from your screen, or are you not sure whether you wrote in a file? Then leave that file alone. Any other file is yours. If it shows the note, `.parts/diataxis.docs.user.toml` (with another path, its name holds your path), add that name to both commands too. Then begin again at step 4.

  ```shell
  git add docs/user/explanation/README.md docs/user/how-to/README.md docs/user/reference/README.md docs/user/tutorials/README.md
  ```

  ```shell
  git rm -f docs/user/explanation/README.md docs/user/how-to/README.md docs/user/reference/README.md docs/user/tutorials/README.md
  ```

## Remove it again

[Check for saved work](#before-you-start). You need the folder from step 2. Has it gone? Do that step again. Is your note `.parts/docs-user-diataxis.toml` or `.parts/docs-dev-diataxis.toml`, without a path, or is there no note at all? Then see [Added it without a path?](#added-it-without-a-path).

In the top folder of your project:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part remove diataxis=docs/user
```

You see:

```text
removed: docs/user/explanation/README.md
removed: docs/user/how-to/README.md
removed: docs/user/reference/README.md
removed: docs/user/tutorials/README.md
AGENTS.md still names it. If you added a row for it, take that row out yourself.
```

A line with `kept` names a file that you changed. It stays yours. A line with `gone already` names a file that is not there any more.

Did you rename the folder? Then `remove` stops: give the folder its old name back, and run the command again.

Take out of `AGENTS.md` only the row that you added in step 6, and no other. Did you add none? Then change nothing. At the usual path, it is:

```text
| For people who use or change the project: a lesson, the steps to a goal, facts to look up, or how something works | `docs/user/tutorials/`, `docs/user/how-to/`, `docs/user/reference/` or `docs/user/explanation/` |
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
git commit -m "Remove the files of diataxis"
```

## Added it without a path?

Older pages of this collection put the files at one fixed place. Then your note is `.parts/docs-user-diataxis.toml` or `.parts/docs-dev-diataxis.toml`, without a path, and `part remove` does not read it. Take the files out with Git, after you [check for saved work](#before-you-start).

**The note `.parts/docs-user-diataxis.toml`, with the files in `docs/user/`.** In the top folder of your project, first look whether anybody changed one of them. This only reads:

```shell
git --no-pager log --oneline --name-only -- docs/user/explanation/README.md docs/user/how-to/README.md docs/user/reference/README.md docs/user/tutorials/README.md
```

A name that you see more than once was changed by somebody. A name that you do not see is not saved, or not there.

Take out of the next command each such name, and each file in which you or anybody else wrote: Git would delete that file. The note stays in the command.

**No `.parts/docs-user-diataxis.toml`?** Older pages told some readers to leave it out. Then leave it out of the command, and also each file that you had before you took these: it is yours. No name left? Then skip the command.

```shell
git rm docs/user/explanation/README.md docs/user/how-to/README.md docs/user/reference/README.md docs/user/tutorials/README.md .parts/docs-user-diataxis.toml
```

Take out of `AGENTS.md` only the row that came with `docs-user-diataxis`, if it is there, and no other:

```text
| For people who use the project: a lesson, the steps to a goal, facts to look up, or how something works | `tutorials/`, `how-to/`, `reference/` or `explanation/` in `docs/user` |
```

If you changed it, run `git add AGENTS.md`.

Does a page that stays link to one that is gone? Take that link out, and run `git add` with the name of the page that stays.

Then:

```shell
git commit -m "Remove the files of docs-user-diataxis"
```

**The note `.parts/docs-dev-diataxis.toml`, with the files in `docs/dev/`.** In the top folder of your project, first look whether anybody changed one of them. This only reads:

```shell
git --no-pager log --oneline --name-only -- docs/dev/explanation/README.md docs/dev/how-to/README.md docs/dev/reference/README.md docs/dev/tutorials/README.md
```

A name that you see more than once was changed by somebody. A name that you do not see is not saved, or not there.

Take out of the next command each such name, and each file in which you or anybody else wrote: Git would delete that file. The note stays in the command.

**No `.parts/docs-dev-diataxis.toml`?** Older pages told some readers to leave it out. Then leave it out of the command, and also each file that you had before you took these: it is yours. No name left? Then skip the command.

```shell
git rm docs/dev/explanation/README.md docs/dev/how-to/README.md docs/dev/reference/README.md docs/dev/tutorials/README.md .parts/docs-dev-diataxis.toml
```

Take out of `AGENTS.md` only the row that came with `docs-dev-diataxis`, if it is there, and no other:

```text
| For people who change the project: a lesson, the steps to a goal, facts to look up, or how something works | `tutorials/`, `how-to/`, `reference/` or `explanation/` in `docs/dev` |
```

If you changed it, run `git add AGENTS.md`.

Does a page that stays link to one that is gone? Take that link out, and run `git add` with the name of the page that stays.

Then:

```shell
git commit -m "Remove the files of docs-dev-diataxis"
```

Files in `.parts/` are notes of what you took. No credit needed ([MIT-0](../../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
