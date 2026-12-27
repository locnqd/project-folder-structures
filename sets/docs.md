<!-- Written by tools/build.py. Change the file in sets/ that ends in .toml, not this page. -->
# Add a frame for your documentation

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
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

If it says `already exists`, write any name that is not taken yet, such as `../template-draft-2`, here and in all later commands.

## 3. See what will be added

This looks whether the files fit, and changes nothing:

```shell
git --git-dir=.git apply --index --check ../template-draft/patches/docs-user.patch ../template-draft/patches/docs-dev.patch ../template-draft/patches/docs-product.patch ../template-draft/patches/decisions.patch ../template-draft/patches/operations.patch ../template-draft/patches/docs-map.patch
```

This prints nothing.

This shows them, and changes nothing:

```shell
git --git-dir=.git apply --check --summary ../template-draft/patches/docs-user.patch ../template-draft/patches/docs-dev.patch ../template-draft/patches/docs-product.patch ../template-draft/patches/decisions.patch ../template-draft/patches/operations.patch ../template-draft/patches/docs-map.patch
```

You see:

```text
 create mode 100644 .parts/docs-user.toml
 create mode 100644 docs/user/README.md
 create mode 100644 .parts/docs-dev.toml
 create mode 100644 docs/dev/README.md
 create mode 100644 .parts/docs-product.toml
 create mode 100644 docs/product/README.md
 create mode 100644 .parts/decisions.toml
 create mode 100644 docs/decisions/README.md
 create mode 100644 .parts/operations.toml
 create mode 100644 docs/operations/run.md
 create mode 100644 .parts/docs-map.toml
 create mode 100644 docs/README.md
```

No part is required. To leave one out, delete its name in both commands and in step 4, and skip what is for it below. Skip a command that then has nothing left to do: `git apply` without a name, or `git add` of a file that you do not have.

**Stop if you see `error`, or no list.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/docs-user.patch ../template-draft/patches/docs-dev.patch ../template-draft/patches/docs-product.patch ../template-draft/patches/decisions.patch ../template-draft/patches/operations.patch ../template-draft/patches/docs-map.patch
```

This prints nothing.

## 5. Add to `AGENTS.md`

In `AGENTS.md`, add the rows for the parts that you took at the end of the table under "Where new things go":

```text
| A page for people who use the project | `docs/user/`, see its README |
| A page for people who change the project | `docs/dev/`, see its README |
| What the project is for, what it will not do, and what comes next | `docs/product/`. Check a wish against it before you build |
| A choice that somebody will question later | `docs/decisions/`, see its README |
| What somebody needs to keep the app running | `docs/operations/`, see `run.md` |
| Any other page of documentation | See `docs/README.md` |
```

No such table? Say the same in your own words. No `AGENTS.md`? Skip this step.

Then run:

```shell
git add AGENTS.md
```

## 6. Fill in the blanks

This shows where your own words belong:

```shell
git grep FILL_ME_IN -- docs/product/README.md docs/operations/run.md
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Then choose your changes, without a file that you left out:

```shell
git add docs/product/README.md docs/operations/run.md
```

## 7. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file from step 3, and `A` or `M` before `AGENTS.md` if you changed it.

Commit only these files.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. Leave out the part that brings it: delete its name in steps 3 and 4, and its file in step 6, and begin again at step 3. Leave out its row for `AGENTS.md` too, if it has one. Then open its page from the list above.
- `is beyond a symbolic link`: a folder of yours is a link to another place, and Git could overwrite files there. Do not go on. This needs a real folder with that name.
- `'--index' outside a repository`: this is not the top folder of a Git repository.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and begin again at step 3.

## Remove it again

Remove one part at a time. The page of each part, in the list above, says how.

No credit needed ([MIT-0](../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
