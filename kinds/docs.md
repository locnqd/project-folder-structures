<!-- Written by tools/build.py. Change kinds/docs.toml or ecosystems/, not this page. -->
# Start new documentation

You get pages that people read to learn something or to look it up, such as a handbook or the guide to a product. They are plain text files in the folder `docs/`, and GitHub shows them as pages.

Already have a project? Take single parts from the [list](../README.md#parts). The commands work in PowerShell, bash and zsh.

**Coding agents:** show the user the list below and ask for the names of the project and the parts. Create, download and install nothing before the answer. Change only these names in the commands. Skip what is only for other parts. Stop if a command does not show what the page says. Ask for the words that fill the blanks. Commit only if the user told you to.

## Choose your parts

The parts with a tick are in the commands below. No part is required. If you take none, stop after step 1: you have an empty Git repository.

- [x] [`agents-file`](../parts/agents-file/docs.md): One page that tells coding agents and new people your commands and where new things go. Files: `AGENTS.md`.
- [x] [`docs-pages`](../parts/docs-pages/README.md): A list of all pages, and one page that takes a new reader from the start to a first result. Files: `docs/getting-started.md`, `docs/index.md`.
- [x] [`text-check`](../parts/text-check/README.md): Finds dead links between your own Markdown files, and skills that agents cannot load. You can run it, and GitHub does so for each change. Files: `.github/workflows/text.yml`, `tests/check-text.sh`.
- [ ] [`decisions`](../parts/decisions/README.md): One short page per decision that somebody will question later. Files: `docs/decisions/README.md`.
- [ ] [`issue-forms`](../parts/issue-forms/README.md): Two forms on GitHub, one for bugs and one for ideas, that ask for what you need to know. Files: `.github/ISSUE_TEMPLATE/bug.yml`, `.github/ISSUE_TEMPLATE/config.yml`, `.github/ISSUE_TEMPLATE/idea.yml`.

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

If it says `already exists`, write another name, such as `../template-draft-2`, here and later.

## 3. See what will be added

**You choose the part names, the same here and in step 4.** Delete those you do not take, and add others that you take.

This changes nothing:

```shell
git --git-dir=.git apply --index --check --summary ../template-draft/patches/docs/agents-file.patch ../template-draft/patches/docs-pages.patch ../template-draft/patches/text-check.patch
```

You see:

```text
 create mode 100644 .parts/agents-file.toml
 create mode 100644 AGENTS.md
 create mode 100644 .parts/docs-pages.toml
 create mode 100644 docs/getting-started.md
 create mode 100644 docs/index.md
 create mode 100644 .github/workflows/text.yml
 create mode 100644 .parts/text-check.toml
 create mode 100644 tests/check-text.sh
```

- To add one, open its page to see what it needs. Then put a space and its name at the end:

  ```text
  ../template-draft/patches/decisions.patch
  ../template-draft/patches/issue-forms.patch
  ```

**Stop if you see `error`, or no lines.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/docs/agents-file.patch ../template-draft/patches/docs-pages.patch ../template-draft/patches/text-check.patch
```

This prints nothing.

## 5. Fill in the blanks

Only with `agents-file` or `docs-pages`: some words only you know. This shows where they belong:

```shell
git grep FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Only with `agents-file`, but without `text-check`: delete the row "The links work, after `git add` with the names of new files" from `AGENTS.md`.

Only with `text-check`: if your main branch is not called `main` or `master`, write its name into `.github/workflows/text.yml`.

Only with `decisions` and `agents-file`: in `AGENTS.md`, add this row to the table under "Where new things go":

```text
| A choice that somebody will question later | `docs/decisions/`, see its README |
```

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

- `already exists in index`: you did this step before.
- `'--index' outside a repository`: you are not in the top folder of your project.
- `error` only in step 4: some files may be missing. Start over.
- To start over, begin at step 1 with another name.

## Make a website of it later

GitHub can show the folder `docs/` as a website, and you install nothing. In the settings of your repository, open **Pages**, choose **Deploy from a branch**, then your main branch and `/docs`. [GitHub explains it](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

**Everybody can read that website,** often even if your repository is private.

To add or remove a part later, open its page. Files in `.parts/` are only notes of what you took. The files are yours, no credit needed ([MIT-0](../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
