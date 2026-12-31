<!-- Written by tools/build.py. Change kinds/collection.toml or ecosystems/, not this page. -->
# Start a new collection of skills

You get a place for many small things of one sort, from which people take single ones. The page uses skills: pages of instructions that a coding agent opens when a task needs them.

Already have a project? Take single parts from the [list](../README.md#parts). The commands work in PowerShell, bash and zsh.

**Coding agents:** show the user the tree and the list below and ask for the names of the project and the parts. Create, download and install nothing before the answer. Change only these names in the commands. Skip what is only for other parts. Stop if a command does not show what the page says. Ask for the words that fill the blanks. Commit only if the user told you to.

## Choose your parts

This comes out. `[x]`: a part that you get if you change nothing. `[ ]`: a part that you can add. After a folder, the box counts for all in it.

```text
my-project/
    .github/
        ISSUE_TEMPLATE/      [ ] issue-forms
        workflows/text.yml   [x] text-check
    .parts/                  notes on the parts you took
    docs/
        decisions/README.md  [ ] decisions
        dev/README.md        [ ] docs-dev
        product/README.md    [ ] docs-product
        user/README.md       [ ] docs-user
    skills/README.md         [x] skills-folder
    tests/check-text.sh      [x] text-check
    .gitignore               step 7
    AGENTS.md                [x] agents-file
    README.md                [x] collection-readme
```

The parts with a tick are in the commands below. No part is required. If you take none, stop after step 1: you have an empty Git repository.

- [x] [`agents-file`](../parts/agents-file/collection.md): One page that tells coding agents and new people your commands and where new things go.
- [x] [`collection-readme`](../parts/collection-readme/README.md): The front page of a collection on GitHub: what it is, a table of what is in it, and how to take one.
- [x] [`skills-folder`](../parts/skills-folder/README.md): The folder `skills/`, with a page that says where a skill lies, what it consists of and how to name it, after the rules of [Agent Skills](https://agentskills.io/specification).
- [x] [`text-check`](../parts/text-check/README.md): Finds dead links between your own Markdown files, and skills that agents cannot load.
- [ ] [`docs-user`](../parts/docs-user/README.md): A folder for pages that help people use your project.
- [ ] [`docs-dev`](../parts/docs-dev/README.md): A folder for pages that help people and agents change your project.
- [ ] [`docs-product`](../parts/docs-product/README.md): One page that says who your project is for, which problem it solves and what it will not do.
- [ ] [`decisions`](../parts/decisions/README.md): One short page per decision that somebody will question later.
- [ ] [`issue-forms`](../parts/issue-forms/README.md): Two forms on GitHub, one for bugs and one for ideas, that ask for what you need to know.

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
git clone https://github.com/locnqd/project-folder-structures ../project-folder-structures
```

If it says `already exists`, write any name that is not taken yet, such as `../project-folder-structures-2`, here and in all later commands.

The commands below run the script [`part.sh`](../part.sh) from that folder. It uses Git and the tools that come with Git. You can read it first. On Windows, one of them can take half a minute.

## 3. See what will be added

**You choose the part names, the same here and in step 4.** Delete those you do not take, and add others that you take. Do not add `=` and a folder to a name: the later steps use the usual folders.

This changes nothing:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look collection/agents-file collection-readme skills-folder=skills text-check
```

You see:

```text
collection/agents-file at the top folder
  add AGENTS.md
collection-readme at the top folder
  add README.md
skills-folder at skills
  add skills/README.md
text-check at the top folder
  add .github/workflows/text.yml
  add tests/check-text.sh
Nothing was changed.
```

- To add one, open its page to see what it needs. Then put a space and its name at the end of the command, here and in step 4:

  ```text
  docs-user
  docs-dev
  docs-product
  decisions
  issue-forms
  ```

**Does a line say `keep`?** Step 1 writes none of these files, so your folder was not empty. Stop, and look at that file before you go on.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 4. Add the files

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add collection/agents-file collection-readme skills-folder=skills text-check
```

It names each file again, and asks you to commit. Wait with that: step 7 does it.

## 5. Fill in the blanks

Only with `agents-file`, `collection-readme` or `docs-product`: some words only you know. This shows where they belong:

```shell
git grep FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Only with `agents-file`, but without `text-check`: delete the row with `check-text` from `AGENTS.md`.

Only with `text-check`: if your main branch is not called `main` or `master`, write its name into `.github/workflows/text.yml`.

Only with `agents-file`, and with `docs-user`, `docs-dev` or `docs-product`: in `AGENTS.md`, add the rows for the parts that you took at the end of the table under "Where new things go":

```text
| A page for people who use the project | `docs/user/`, see its README |
| A page for people who change the project | `docs/dev/`, see its README |
| What the project is for, what it will not do, and what comes next | `docs/product/`. Check a wish against it before you build |
```

Only with `agents-file`, and with `decisions`: did `add` print `Put this row` or `Put these rows`? This step does not list them. Copy each row below such a line to the end of the table under "Where new things go" in `AGENTS.md`, once.

## 6. Check the result

Only with `text-check`: look for dead links:

```shell
git -c 'alias.check=!sh tests/check-text.sh' check
```

You see `Nothing is wrong`.

The skeleton is ready. What you make in it is yours.

## 7. Save your first commit

Add this at the end of `.gitignore`, or create the file:

```text
# Private keys. Is one of these a public certificate that Git should keep?
# Then add its own path below: !/ca.pem for one beside this file, !/certs/ca.pem for one in certs/
*.pem
*.key
```

The next command asks about private keys. `private.pem` and `private.key` stand for any private key: you need no such file. It shows each name that Git leaves out:

```shell
git check-ignore private.pem private.key
```

You see:

```text
private.pem
private.key
```

**Stop if a name is missing,** and add it to `.gitignore`. For `private.pem` or `private.key`, add `*.pem` or `*.key`.

A commit is a state that you can go back to. This lists its files:

```shell
git status --short --untracked-files=all
```

**Stop if you see a file that Git must not keep,** such as `.env` or a private key, often a file `*.pem` or `*.key`. Move a private key out of the folder of your project. Write the name of any other such file into `.gitignore`.

Choose them all:

```shell
git add --all
```

Save them:

```shell
git commit -m "Start the project"
```

## If something goes wrong

- A line that begins with `stop:` says what to do.
- An error that names `part.sh`, without `stop:`: the folder from step 2 is not at `../project-folder-structures`. Write its real place in the command.
- `error` only in step 4: some files may be missing. Start over.
- To start over, begin at step 1 with another name.

## Share it later

- When your collection is on GitHub, people with Node.js can take a skill with `npx skills add OWNER/REPOSITORY`. Put that line into your `README.md`. That runs [a tool by Vercel](https://github.com/vercel-labs/skills), which finds the folder `skills/`. Without it, they copy the folder of the skill.
- You collect something else? Name the folder after it, such as `prompts/`, and leave out `skills-folder`. In `README.md` and `AGENTS.md`, change what is said about skills. The check still looks at the links.

To add or remove a part later, open its page. Files in `.parts/` are only notes of what you took. No credit needed ([MIT-0](../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
