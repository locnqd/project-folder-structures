<!-- Written by tools/build.py. Change the file in sets/ that ends in .toml, not this page. -->
# Add folders for your documentation

You get folders for your pages, sorted by who reads them, and a map. A person or an agent sees at once where a new page goes. What you write in them is yours.

It adds these parts:

- [`docs-user`](../parts/docs-user/README.md): `docs/user/README.md`
- [`docs-dev`](../parts/docs-dev/README.md): `docs/dev/README.md`
- [`docs-product`](../parts/docs-product/README.md): `docs/product/README.md`
- [`decisions`](../parts/decisions/README.md): `docs/decisions/README.md`
- [`operations`](../parts/operations/README.md): `docs/operations/run.md`
- [`docs-map`](../parts/docs-map/README.md): `docs/README.md`

No project yet? [Start a new one](../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. Stop if one does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- A later step may ask you to change a file by hand. Look first with `git ls-files -s NAME`, with the name of that file for `NAME`. It prints nothing for a file that is not saved in Git, and a line that begins with `120000` for a link to another place. Do not change such a file through this page.
- A later step adds files. Does `add` name one with `keep`? It is yours: leave it as it is, and take its name out of the `git` commands of the later steps, unless it is saved in Git, is no link, and you want in it what a step says. A command with no name left? Skip it.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, and `AGENTS.md` if it has `??`, but never `.env`.
- For `operations`: You have an app that somebody keeps running, such as a website or a service.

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

The commands below run the script [`part.sh`](../part.sh) from that folder. It uses Git and the tools that come with Git. You can read it first. On Windows, one of them can take half a minute.

## 3. See what will be added

No part is required. To leave one out, delete its name here and in step 4, and skip what is for it below.

This changes nothing:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look docs-user docs-dev docs-product decisions operations docs-map
```

You see:

```text
docs-user at the top folder
  add docs/user/README.md
docs-dev at the top folder
  add docs/dev/README.md
docs-product at the top folder
  add docs/product/README.md
decisions at docs/decisions
  add docs/decisions/README.md
Put this row into the table "Where new things go" in AGENTS.md:
| A choice that somebody will question later | `docs/decisions/`, see its README if there is one |
operations at the top folder
  add docs/operations/run.md
docs-map at the top folder
  add docs/README.md
Nothing was changed.
```

- `keep`: you have a file of that name, and it stays as it is. The page of its part says what to copy from ours.

**Does it end with `Nothing to add.`?** Then you have these files, or a line says why one is left out. No note is written: skip step 4, and what later steps say about new files.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 4. Add the files

Do not commit yet: step 7 comes first.

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add docs-user docs-dev docs-product decisions operations docs-map
```

You see:

```text
docs-user at the top folder
  add docs/user/README.md
Added. The note is .parts/docs-user.top.toml.
docs-dev at the top folder
  add docs/dev/README.md
Added. The note is .parts/docs-dev.top.toml.
docs-product at the top folder
  add docs/product/README.md
Added. The note is .parts/docs-product.top.toml.
decisions at docs/decisions
  add docs/decisions/README.md
Put this row into the table "Where new things go" in AGENTS.md:
| A choice that somebody will question later | `docs/decisions/`, see its README if there is one |
Added. The note is .parts/decisions.docs.decisions.toml.
operations at the top folder
  add docs/operations/run.md
Added. The note is .parts/operations.top.toml.
docs-map at the top folder
  add docs/README.md
Added. The note is .parts/docs-map.top.toml.
Now run `git commit`.
```

## 5. Add to `AGENTS.md`

In `AGENTS.md`, add the rows for the parts that you took at the end of the table under "Where new things go":

```text
| A page for people who use the project | `docs/user/`, see its README |
| A page for people who change the project | `docs/dev/`, see its README |
| What the project is for, what it will not do, and what comes next | `docs/product/`. Check a wish against it before you build |
| A choice that somebody will question later | `docs/decisions/`, see its README if there is one |
| What somebody needs to keep the app running | `docs/operations/`, see `run.md` |
| Any other page of documentation | See `docs/README.md` |
```

`add` printed the row for `decisions` too: put it into the table only once. No such table? Say the same in your own words. No `AGENTS.md`? Skip this step.

Then run:

```shell
git add AGENTS.md
```

## 6. Fill in the blanks

This shows where your own words belong. No name left in the command? Then skip it:

```shell
git grep FILL_ME_IN -- docs/product/README.md docs/operations/run.md
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Then choose your changes, without a file that you left out. No name left? Then skip the command:

```shell
git add docs/product/README.md docs/operations/run.md
```

## 7. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file on a line that begins with `add` and before the notes, and `A` or `M` before `AGENTS.md` if you changed it.

Save them in Git:

```shell
git commit -m "Add the parts"
```

## If something goes wrong

- A line that begins with `stop:` says what to do.
- An error that names `part.sh`, without `stop:`: the folder from step 2 is not at `../project-folder-structures`. Write its real place in the command.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command.
- Did you or your computer stop `add` in the middle? Files may be there with no note. This shows them, with `A` or `??`:

  ```shell
  git status --short --untracked-files=all
  ```

  Choose them and take them out. Write only the names that `add` printed with `add` and that `git status` shows: `add` prints this list before it writes. Is the list gone from your screen, or are you not sure whether you wrote in a file? Then leave that file alone. Any other file is yours. If it shows one of the notes, `.parts/docs-user.top.toml`, `.parts/docs-dev.top.toml`, `.parts/docs-product.top.toml`, `.parts/decisions.docs.decisions.toml`, `.parts/operations.top.toml` or `.parts/docs-map.top.toml` (with another path, its name holds your path), add that name to both commands too. Then begin again at step 3.

  ```shell
  git add docs/user/README.md docs/dev/README.md docs/product/README.md docs/decisions/README.md docs/operations/run.md docs/README.md
  ```

  ```shell
  git rm -f docs/user/README.md docs/dev/README.md docs/product/README.md docs/decisions/README.md docs/operations/run.md docs/README.md
  ```

## Remove it again

Remove one part at a time. The page of each part, in the list above, says how.

No credit needed ([MIT-0](../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
