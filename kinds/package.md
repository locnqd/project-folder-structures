# Start a new package

You get a project whose code other people can install and import, or run as a command. It has a first test that runs.

Already have a project? Take single parts from the [list](../README.md#parts). The commands are the same in PowerShell, bash and zsh. This page is for Python.

## What you can take

| Part | What you get | |
|---|---|---|
| `package-python` | `AGENTS.md` with your commands and the place for new things, a first test | always |
| `ci-python` | The tests run on GitHub for every pull request | recommended |
| `example-python` | An example that a test runs, so that it stays correct | recommended |
| `decisions` | A place for decisions that somebody will question later | optional |

With all four, your project looks like this:

```text
my-project/
├── .github/workflows/check.yml     ci-python
├── .gitignore                      uv
├── .parts/                         a note for each part that you took
├── .python-version                 uv
├── AGENTS.md                       package-python
├── README.md                       uv
├── docs/decisions/README.md        decisions
├── examples/quickstart.py          example-python
├── pyproject.toml                  uv
├── scripts/check.sh                ci-python
├── src/my_project/                 uv
├── tests/test_examples.py          example-python
├── tests/test_package.py           package-python
└── uv.lock                         uv
```

Choose your parts now. You can add or remove one later in the same way.

## Before you start

- `git --version` shows a version number. This means that Git is installed.
- `uv --version` shows a version number. If not, [install uv](https://docs.astral.sh/uv/getting-started/installation/).

## 1. Create the project

Open a terminal, go to the folder where you keep your projects and run this. Write the name of your own project instead of `my-project`, here and in step 2:

```shell
uv init --lib my-project
```

For a program that people run as a command, use `--package` instead of `--lib`.

uv writes your name and your Git email address into `pyproject.toml`. If you do not want that, add `--author-from none`.

## 2. Go into the new folder

Stay in this folder for all steps that follow.

```shell
cd my-project
```

## 3. Install the test tool

```shell
uv add --dev pytest
```

## 4. Download the parts next to your project

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

## 5. See what will be added

This changes nothing. Run it once for each part that you chose, with the name of the part:

```shell
git apply --check --summary ../template-draft/patches/package-python.patch
```

You see one line for each new file, such as ` create mode 100644 AGENTS.md`.

**Stop if you see `error`, or no lines at all.**

## 6. Add the files

Run this once for each part that you chose. It prints nothing. That is normal.

```shell
git apply ../template-draft/patches/package-python.patch
```

## 7. Add the lines for shared files

Some parts need a line in a file that your project already has. You add it yourself:

| Part | File | Line |
|---|---|---|
| `decisions` | `AGENTS.md`, in the table under "Where new things go" | `\| A choice that somebody will question later \| docs/decisions/, see its README \|` |
| `example-python` | `.gitignore`, at the end | `examples/output/` |

## 8. Fill in the blanks

`AGENTS.md` has blanks that only you can fill. This shows them:

```shell
git grep --untracked FILL_ME_IN
```

Replace each `FILL_ME_IN` with your own words. Run the command again: it prints nothing when you are done.

## 9. Check the result

```shell
uv run pytest
```

You see `passed` in the last line. Your package is ready.

## If something goes wrong

- `already exists in working directory`: you have a file with that name. Nothing from this part was added.
- `destination path '../template-draft' already exists`: you downloaded the parts before. Go on with step 5.
- `No module named pytest`: do step 3.

## Next

Save everything as your first commit:

```shell
git add --all
```

```shell
git commit -m "Start the package"
```
