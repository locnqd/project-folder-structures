<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `package-python` to your project

AGENTS.md with the commands and the place for new things, and a first test that runs.

Starting from nothing? Use [Start a new package](../../kinds/package.md). The commands are the same in PowerShell, bash and zsh.

## Before you start

- `git --version` shows a version number. This means that Git is installed.
- `git status` shows no changes of yours that are not committed.
- Your project was made with `uv init --lib` or `uv init --package`, and uses pytest. If pytest is missing, run `uv add --dev pytest`.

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
git apply --check --summary ../template-draft/patches/package-python.patch
```

You see:

```text
 create mode 100644 .parts/package-python.toml
 create mode 100644 AGENTS.md
 create mode 100644 tests/test_package.py
```

**Stop if you see `error`, or no lines at all.**

## 4. Add the files

This prints nothing. That is normal.

```shell
git apply ../template-draft/patches/package-python.patch
```

## 5. Fill in the blanks

This shows every blank. Replace each `FILL_ME_IN` with your own words, until the command prints nothing:

```shell
git grep --untracked FILL_ME_IN
```

## 6. Check the result

```shell
git status --short -uall
```

You see the files from step 3, each with `??` in front. `??` means new and not committed yet.

Then run:

```shell
uv run pytest
```

It ends without an error.

## If something goes wrong

- `already exists in working directory`: you have a file with that name. Nothing was added. Your file stays as it is. To take the other files of this part, leave that file out, for example:

  ```shell
  git apply --exclude=AGENTS.md ../template-draft/patches/package-python.patch
  ```

  Then compare your file with the one in [`parts/package-python/files`](files) and take over by hand what you need.
- `destination path '../template-draft' already exists`: you downloaded the parts before. Go on with step 3.

## Remove it again

```shell
git apply --reverse ../template-draft/patches/package-python.patch
```

If you changed one of the files, this fails and removes nothing. Delete the files yourself. Their names are in `.parts/package-python.toml`.

## Good to know

- In a repository with several projects, add `--directory=packages/ui` after `git apply` in steps 3, 4 and in "Remove it again". Use the folder of your own project.
- `.parts/package-python.toml` says what you took and in which version. Commit it with the other files.
