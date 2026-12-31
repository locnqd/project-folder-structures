<!-- Written by tools/build.py. Change kinds/novel.toml or ecosystems/, not this page. -->
# Start a new novel

You get a place for your chapters and for the notes behind them, so that you and a coding agent find what is written and what is planned. It fits any long story, also short stories and a script, but no comic or course. The last step saves it all as a commit: a state of your files that you can go back to.

Already have a project? Take single parts from the [list](../README.md#parts). The commands work in PowerShell, bash and zsh.

**Coding agents:** show the user the tree and the list below and ask for the names of the project and the parts. Create, download and install nothing before the answer. Change only these names in the commands. Skip what is only for other parts. Stop if a command does not show what the page says. Ask for the words that fill the blanks. Commit only if the user told you to.

## Choose your parts

This comes out. `[x]`: a part that you get if you change nothing. `[ ]`: a part that you can add.

```text
my-project/
    .parts/                   notes on the parts you took
    chapters/01-the-storm.md  [x] manuscript
    notes/
        characters/README.md  [x] story-notes
        locations/README.md   [x] story-notes
        outline.md            [x] story-notes
        README.md             [x] story-notes
        secrets.md            [x] story-notes
        story-so-far.md       [x] manuscript
        world.md              [x] story-notes
    .gitignore                step 7
    AGENTS.md                 [x] agents-file
    README.md                 [x] manuscript
```

The parts with a tick are in the commands below. No part is required. If you take none, stop after step 1: you have an empty Git repository.

- [x] [`agents-file`](../parts/agents-file/novel.md): One page that tells coding agents and new people your commands and where new things go.
- [x] [`story-notes`](../parts/story-notes/README.md): Notes behind the story of a book or a game: the plan, the secrets, the world, and one file for each person and place.
- [x] [`manuscript`](../parts/manuscript/README.md): A page that says what your story is, a folder with one file for each chapter, and a page with what is written so far.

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

**You choose the part names, the same here and in step 4.** Delete those you do not take. Keep each `=` and folder that a name has here, and add no other: the later steps use these folders.

This changes nothing:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look novel/agents-file story-notes=notes manuscript
```

You see:

```text
novel/agents-file at the top folder
  add AGENTS.md
story-notes at notes
  add notes/README.md
  add notes/characters/README.md
  add notes/locations/README.md
  add notes/outline.md
  add notes/secrets.md
  add notes/world.md
Put this row into the table "Where new things go" in AGENTS.md:
| The plan of the story, a secret, or a person or place in it | `notes/` |
manuscript at the top folder
  add README.md
  add chapters/01-the-storm.md
  add notes/story-so-far.md
Nothing was changed.
```

With `agents-file`: a row that `look` shows for `AGENTS.md` is in that file already, so `add` does not ask for it.

**Does a line say `keep`?** Step 1 writes none of these files, so your folder was not empty. Stop, and look at that file before you go on.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 4. Add the files

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add novel/agents-file story-notes=notes manuscript
```

It names each file again, and asks you to commit. Wait with that: step 7 does it.

## 5. Fill in the blanks

Only with `agents-file` or `manuscript`: some words only you know. This shows where they belong:

```shell
git grep FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

## 6. Check the result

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

## Begin to write, also a script or short stories

- **Plan first,** with `story-notes`, as far as you know it: the outline, the people, the places and the secrets, in `notes/`.
- **Name your first chapter,** with `manuscript`: `git mv chapters/01-the-storm.md chapters/01-YOUR-NAME.md`, and change its heading. With `git mv` the folder stays; if you delete the file first, an empty folder is gone.
- **After each chapter,** save it with all that you noted: `git add --all`, then `git commit -m "Write a chapter"`.
- **A part left out, added later or put somewhere else?** Change the paths in `AGENTS.md`, if you have it.
- **Short stories:** one file in `chapters/` for each story.
- **A script:** call the folder `episodes/`. With `manuscript`, run `git mv chapters episodes`. Write `episodes` for `chapters` in `README.md` and `AGENTS.md`, where you have them. If that changed anything, run `git commit -am "Call the folder episodes"`.
- **Scrivener, novelWriter and other writing apps** own their folder: do not edit its files by hand. Keep that folder apart from `chapters/`.

To add or remove a part later, open its page. Files in `.parts/` are only notes of what you took. No credit needed ([MIT-0](../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
