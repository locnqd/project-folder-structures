<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `decisions` to your project

One short page per decision that somebody will question later.

Starting from nothing? Use [Start a new package](../../kinds/package.md). The commands are the same in PowerShell, bash and zsh.

## Before you start

- `git --version` shows a version number. This means that Git is installed.
- `git status` shows no changes of yours that are not committed.

## 1. Go to the top folder of your project

Open a terminal, go to your project and run:

```shell
git rev-parse --show-prefix
```

You see an empty line. If you see the name of a folder, go up until the line is empty.

## 2. Download the parts next to your project

Skip this step if you did it before.

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

## 3. See what will be added

This changes nothing:

```shell
git apply --check --summary ../template-draft/patches/decisions.patch
```

You see:

```text
 create mode 100644 .parts/decisions.toml
 create mode 100644 docs/decisions/README.md
```

**Stop if you see `error`, or no lines at all.**

## 4. Add the files

This prints nothing. That is normal.

```shell
git apply ../template-draft/patches/decisions.patch
```

## 5. Add one line to `AGENTS.md`

Your project has its own `AGENTS.md`, so you add this line yourself. If the file has a table under "Where new things go", add this row to it:

```text
| A choice that somebody will question later | `docs/decisions/`, see its README |
```

If there is no such table, or no such file, add this at the end of the file. Create the file if you need to:

```text
## Where new things go

| New thing | Goes in |
|---|---|
| A choice that somebody will question later | `docs/decisions/`, see its README |
```

## 6. Check the result

```shell
git status --short -uall
```

You see the files from step 3, each with `??` in front. `??` means new and not committed yet.

## If something goes wrong

- `already exists in working directory`: you have a file with that name. Nothing was added. Your file stays as it is. To take the other files of this part, leave that file out, for example:

  ```shell
  git apply --exclude=docs/decisions/README.md ../template-draft/patches/decisions.patch
  ```

  Then compare your file with the one in [`parts/decisions/files`](files) and take over by hand what you need.
- `destination path '../template-draft' already exists`: you downloaded the parts before. Go on with step 3.

## Remove it again

```shell
git apply --reverse ../template-draft/patches/decisions.patch
```

If you changed one of the files, this fails and removes nothing. Delete the files yourself. Their names are in `.parts/decisions.toml`.

## Good to know

- In a repository with several projects, add it once, at the top.
- `.parts/decisions.toml` says what you took and in which version. Commit it with the other files.
