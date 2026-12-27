<!-- Written by tools/build.py. Change kinds/research.toml or ecosystems/, not this page. -->
# Start new research

You get a place for one question: the answer so far, what you found, and what shows it. Everything is plain text. You measure something yourself? Take `experiments` and `data-folders` too.

Already have a project? Take single parts from the [list](../README.md#parts). The commands work in PowerShell, bash and zsh.

**Coding agents:** show the user the tree and the list below and ask for the names of the project and the parts. Create, download and install nothing before the answer. Change only these names in the commands. Skip what is only for other parts. Stop if a command does not show what the page says. Ask for the words that fill the blanks. Commit only if the user told you to.

## Choose your parts

This comes out. `[x]`: a part that you get if you change nothing. `[ ]`: a part that you can add.

```text
my-project/
    .github/workflows/text.yml  [x] text-check
    .parts/                     notes on the parts you took
    data/
        processed/README.md     [ ] data-folders
        raw/README.md           [ ] data-folders
    docs/decisions/README.md    [ ] decisions
    experiments/README.md       [ ] experiments
    notes/README.md             [ ] reading-notes
    tests/check-text.sh         [x] text-check
    AGENTS.md                   [x] agents-file
    findings.md                 [x] research-notes
    README.md                   [x] research-notes
    sources.md                  [x] research-notes
```

The parts with a tick are in the commands below. No part is required. If you take none, stop after step 1: you have an empty Git repository.

- [x] [`agents-file`](../parts/agents-file/research.md): One page that tells coding agents and new people your commands and where new things go.
- [x] [`research-notes`](../parts/research-notes/README.md): The question with the answer so far, what you found and how sure it is, and where it comes from.
- [x] [`text-check`](../parts/text-check/README.md): Finds dead links between your own Markdown files, and skills that agents cannot load. It fits any project, also one with code. You can run it, and GitHub does so for each pull request and each push to your main branch.
- [ ] [`decisions`](../parts/decisions/README.md): One short page per decision that somebody will question later.
- [ ] [`experiments`](../parts/experiments/README.md): A folder for what you measure or try yourself, one folder for each trial with its results beside it. No run overwrites an earlier one: each has a folder with its day, as in [William Noble's guide](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1000424).
- [ ] [`data-folders`](../parts/data-folders/README.md): Two folders that keep original data separate from data made by a script, so that nobody has to guess which file is the original. After [Cookiecutter Data Science](https://cookiecutter-data-science.drivendata.org/).
- [ ] [`reading-notes`](../parts/reading-notes/README.md): A folder with one file for each source that you read in depth, when one row in `sources.md` is not enough space. What a source says stays apart from what you conclude. The idea is that of [child notes in Zotero](https://www.zotero.org/support/notes).

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.

## 1. Create the project

Open a terminal, the window where you type commands. Go to the folder with your projects. It must not be inside another project or a Git repository, a folder with a history:

```shell
git rev-parse --show-toplevel
```

Go on if you see `fatal: not a git repository`. Stop if you see the name of a folder, and go to another one.

Make a new folder, with the name of your project instead of `my-project`:

```shell
mkdir my-project
```

**Stop if you see an error:** the name is taken. Choose another.

Go into it, and stay there:

```shell
cd my-project
```

Make it a Git repository:

```shell
git init
```

You see `Initialized empty Git repository`.

## 2. Download the parts next to your project

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

If it says `already exists`, write any name that is not taken yet, such as `../template-draft-2`, here and in all later commands.

## 3. See what will be added

**You choose the part names, the same here and in step 4.** Delete those you do not take, and add others that you take.

This looks whether the files fit, and changes nothing:

```shell
git --git-dir=.git apply --index --check ../template-draft/patches/research/agents-file.patch ../template-draft/patches/research-notes.patch ../template-draft/patches/text-check.patch
```

This prints nothing.

This shows them, and changes nothing:

```shell
git --git-dir=.git apply --check --summary ../template-draft/patches/research/agents-file.patch ../template-draft/patches/research-notes.patch ../template-draft/patches/text-check.patch
```

You see:

```text
 create mode 100644 .parts/agents-file.toml
 create mode 100644 AGENTS.md
 create mode 100644 .parts/research-notes.toml
 create mode 100644 README.md
 create mode 100644 findings.md
 create mode 100644 sources.md
 create mode 100644 .github/workflows/text.yml
 create mode 100644 .parts/text-check.toml
 create mode 100644 tests/check-text.sh
```

- To add one, open its page to see what it needs. Then put a space and its name at the end of both commands:

  ```text
  ../template-draft/patches/decisions.patch
  ../template-draft/patches/experiments.patch
  ../template-draft/patches/data-folders.patch
  ../template-draft/patches/reading-notes.patch
  ```

**Stop if you see `error`, or no list.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/research/agents-file.patch ../template-draft/patches/research-notes.patch ../template-draft/patches/text-check.patch
```

This prints nothing.

## 5. Fill in the blanks

Only with `agents-file` or `research-notes`: some words only you know. This shows where they belong:

```shell
git grep FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Only with `agents-file`, but without `text-check`: delete the row with `check-text` from `AGENTS.md`.

Only with `agents-file`, and with `research-notes`, `decisions`, `experiments`, `data-folders` or `reading-notes`: in `AGENTS.md`, add the rows for the parts that you took at the end of the table under "Where new things go":

```text
| A source, as soon as you have read it | `sources.md`, with a number that `findings.md` can name |
| What you conclude, how sure it is and what shows it | `findings.md` |
| The answer, when it changes | `README.md`. It must agree with `findings.md` |
| A choice that somebody will question later | `docs/decisions/`, see its README |
| Something that you measure or try, with its results | `experiments/SHORT_NAME/`, see `experiments/README.md` |
| Data that several scripts or trials use | `data/raw/` as it came, never changed. `data/processed/` if a script made it |
| What one source says, if one row in `sources.md` is not enough space | `notes/`, named after its number, such as `S1.md` |
```

Only with `text-check`: if your main branch is not called `main` or `master`, write its name into `.github/workflows/text.yml`.

## 6. Check the result

Only with `text-check`: look for dead links:

```shell
git -c 'alias.check=!sh tests/check-text.sh' check
```

You see `Nothing is wrong`.

Your project is ready.

## 7. Save your first commit

A commit is a state that you can go back to. This lists its files:

```shell
git status --short --untracked-files=all
```

**Stop if you see a file that Git must not keep,** such as `.env`. Its name belongs in `.gitignore`.

Choose them all:

```shell
git add --all
```

Save them:

```shell
git commit -m "Start the project"
```

## If something goes wrong

- `already exists`: you did step 4 before.
- `'--index' outside a repository`: you are not in the top folder of your project.
- `error` only in step 4: some files may be missing. Start over.
- To start over, begin at step 1 with another name.

## Add a second question later

Make a folder for it, such as `studies/battery-life/`, with its own `README.md`, `findings.md` and `sources.md`. The first question stays where it is.

To add or remove a part later, open its page. Files in `.parts/` are only notes of what you took. No credit needed ([MIT-0](../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
