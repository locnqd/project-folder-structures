<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `research-notes` to your project

The question with the answer so far, what you found and how sure it is, and where it comes from.

In the top folder you get this. [Read the files first](../../patches/research-notes.patch): lines with `+` land in your project.

```text
my-project/
    findings.md
    README.md
    sources.md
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

**Do you have a folder for this already? Then use its path below, in each command.** If not, take `.`, the top folder. Other paths:

- `research`: the project is more than this question.
- `docs/research`: you keep it with your other pages.

`.` is the top folder itself. A path begins at the top folder of your project. It has only the letters a to z, digits and `. _ - /`.

## 4. See what will be added

This changes nothing:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look research-notes=.
```

You see:

```text
research-notes at the top folder
  add README.md
  add findings.md
  add sources.md
Put these rows into the table "Where new things go" in AGENTS.md:
| A source, as soon as you have read it | `sources.md`, with a number that the findings page can name |
| What you conclude, how sure it is and what shows it | `findings.md` |
| The answer, when it changes | `README.md`. It must agree with the findings page |
Nothing was changed.
```

Do you have files there already? Then some lines differ, and all your files stay as they are:

- `keep`: you have a file of that name. Keep your own page. If it is `README.md`, add the question, the answer so far and a link to `findings.md`.
- `You have ... already`: you may keep these files in another folder. Then write that path instead.

**Does it end with `Nothing to add.`?** Then no note is written. If you want the rows that it printed, put them into `AGENTS.md` as in step 6. A link to a file of yours that Git does not hold leads nowhere for other people. If others may see that file, add it with `git add` and its name. If it stays private, take each link to it out of the other pages, and run `git add` with the names of those pages. Then run `git add` with the name of each file that you changed, commit, and skip all other steps.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 5. Add the files

Do not commit yet: the rows for `AGENTS.md` come first.

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add research-notes=.
```

You see:

```text
research-notes at the top folder
  add README.md
  add findings.md
  add sources.md
Put these rows into the table "Where new things go" in AGENTS.md:
| A source, as soon as you have read it | `sources.md`, with a number that the findings page can name |
| What you conclude, how sure it is and what shows it | `findings.md` |
| The answer, when it changes | `README.md`. It must agree with the findings page |
Added. The note is .parts/research-notes.top.toml.
Now run `git commit`.
```

## 6. Add rows to `AGENTS.md`

Must you leave `AGENTS.md` as it is ([Before you start](#before-you-start))? Then skip this step and the command `part check`.

`add` printed rows. Add them at the end of the table under "Where new things go" in `AGENTS.md`:

```text
| A source, as soon as you have read it | `sources.md`, with a number that the findings page can name |
| What you conclude, how sure it is and what shows it | `findings.md` |
| The answer, when it changes | `README.md`. It must agree with the findings page |
```

Did `add` print something else, for another path or fewer rows? Then copy what it printed. No such table? Say the same in your own words. No `AGENTS.md`? Skip this step and the command `part check`. Did `add` print no row? Then `AGENTS.md` holds its paths already: go on to the next step.

Then run:

```shell
git add AGENTS.md
```

This prints nothing.

## 7. Fill in the blanks

This shows where your own words belong. No name left in the command? Then skip it:

```shell
git grep FILL_ME_IN -- README.md
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Then run:

```shell
git add README.md
```

This prints nothing.

## 8. Check and save

A file of yours that `add` kept and that Git does not hold is still only on this computer, also if a page of this part links to it. If others may see that file, add it with `git add` and its name. If it stays private, take each link to it out of the other pages, and run `git add` with the names of those pages.

This looks in `AGENTS.md` for each path of what you added this way, as its row writes it, between backticks: your own words may differ, the path may not.

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part check
```

You see:

```text
AGENTS.md contains the paths of research-notes at the top folder.
```

Did you add several parts this way? Then you see a line for each that has a row for `AGENTS.md`.

```shell
git status --short --untracked-files=no
```

You see `A`, for added, before each file on a line that begins with `add` and before the note, and `A` or `M` before `AGENTS.md` if you changed it, and `M` before a file of yours that you changed.

Save them in Git:

```shell
git commit -m "Add the files of research-notes"
```

## If something goes wrong

- A line that begins with `stop:` says what to do.
- An error that names `part.sh`, without `stop:`: the folder from step 2 is not at `../project-folder-structures`. Write its real place in the command.
- Did you or your computer stop `add` in the middle? Files may be there with no note. This shows them, with `A` or `??`:

  ```shell
  git status --short --untracked-files=all
  ```

  Choose them and take them out. Write only the names that `add` printed with `add` and that `git status` shows: `add` prints this list before it writes. Is the list gone from your screen, or are you not sure whether you wrote in a file? Then leave that file alone. Any other file is yours. If it shows the note, `.parts/research-notes.top.toml` (with another path, its name holds your path), add that name to both commands too. Then begin again at step 4.

  ```shell
  git add README.md findings.md sources.md
  ```

  ```shell
  git rm -f README.md findings.md sources.md
  ```

## Remove it again

[Check for saved work](#before-you-start). You need the folder from step 2. Has it gone? Do that step again. Is your note `.parts/research-notes.toml`, without a path, or is there no note at all? Then see [Added it without a path?](#added-it-without-a-path).

In the top folder of your project:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part remove research-notes=.
```

You see:

```text
kept, because you changed it or took it out of Git: README.md
removed: findings.md
removed: sources.md
AGENTS.md still names it. If you added a row for it, take that row out yourself.
```

A line with `kept` names a file that you changed. It stays yours. A line with `gone already` names a file that is not there any more. You filled in `README.md`, so it stays. If you do not need it, delete it and run `git add README.md`.

Did you rename the folder? Then `remove` stops: give the folder its old name back, and run the command again.

Take out of `AGENTS.md` only the rows that you added in step 6, and no other. Did you add none? Then change nothing. At the usual path, they are:

```text
| A source, as soon as you have read it | `sources.md`, with a number that the findings page can name |
| What you conclude, how sure it is and what shows it | `findings.md` |
| The answer, when it changes | `README.md`. It must agree with the findings page |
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
git commit -m "Remove the files of research-notes"
```

## Added it without a path?

Older pages of this collection put the files at one fixed place. Then your note is `.parts/research-notes.toml`, without a path, and `part remove` does not read it. Take the files out with Git, after you [check for saved work](#before-you-start). Are they inside a folder of your project, such as `packages/ui/`? Then write `packages/ui/` before each name in the commands below.

In the top folder of your project, first look whether anybody changed one of them. This only reads:

```shell
git --no-pager log --oneline --name-only -- findings.md sources.md
```

A name that you see more than once was changed by somebody. A name that you do not see is not saved, or not there.

Take out of the next command each such name, and each file in which you or anybody else wrote: Git would delete that file. The note stays in the command. `README.md` may hold your own words, so it is not in the command.

**No `.parts/research-notes.toml`?** Older pages told some readers to leave it out. Then leave it out of the command, and also each file that you had before you took these: it is yours. No name left? Then skip the command.

```shell
git rm findings.md sources.md .parts/research-notes.toml
```

Take out of `AGENTS.md` only the rows that came with `research-notes`, if they are there, and no other:

```text
| A source, as soon as you have read it | `sources.md`, with a number that `findings.md` can name |
| What you conclude, how sure it is and what shows it | `findings.md` |
| The answer, when it changes | `README.md`. It must agree with `findings.md` |
```

If you changed it, run `git add AGENTS.md`.

Does a page that stays link to one that is gone? Take that link out, and run `git add` with the name of the page that stays.

Then:

```shell
git commit -m "Remove the files of research-notes"
```

Files in `.parts/` are notes of what you took. No credit needed ([MIT-0](../../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
