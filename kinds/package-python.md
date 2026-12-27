<!-- Written by tools/build.py. Change kinds/package.toml or ecosystems/, not this page. -->
# Start a new Python package

You get a project whose code other people can install and import, or run as a command.

Already have a project? Take single parts from the [list](../README.md#parts). The commands work in PowerShell, bash and zsh.

**Coding agents:** show the user the tree and the list below and ask for the names of the project and the parts. Create, download and install nothing before the answer. Change only these names in the commands. Skip what is only for other parts. Stop if a command does not show what the page says. Ask for the words that fill the blanks. Commit only if the user told you to.

## Choose your parts

This comes out. `[x]`: a part that you get if you change nothing. `[ ]`: a part that you can add. No box: the official starter writes it. `...`: more of its files.

```text
my-project/
    .github/
        ISSUE_TEMPLATE/
            bug.yml          [ ] issue-forms
            config.yml       [ ] issue-forms
            idea.yml         [ ] issue-forms
        workflows/check.yml  [x] ci
    .parts/                  notes on the parts you took
    docs/
        decisions/README.md  [ ] decisions
        dev/
            README.md        [ ] docs-dev
            releasing.md     [ ] changelog
        product/README.md    [ ] docs-product
        user/README.md       [ ] docs-user
    examples/quickstart.py   [x] example
    scripts/README.md        [ ] scripts-folder
    src/my_project/
        __init__.py
        py.typed
    tests/
        integration/
            __init__.py      [ ] tests-by-kind
            README.md        [ ] tests-by-kind
        unit/
            __init__.py      [ ] tests-by-kind
            README.md        [ ] tests-by-kind
        __init__.py          [ ] tests-by-kind
        test_examples.py     [x] example
        test_package.py      [x] first-test
    work/
        archive/README.md    [ ] work-tracker
        items/README.md      [ ] work-tracker
        README.md            [ ] work-tracker
    .gitignore
    .python-version
    AGENTS.md                [x] agents-file
    CHANGELOG.md             [ ] changelog
    CONTRIBUTING.md          [ ] contributing
    pyproject.toml
    README.md
    SECURITY.md              [ ] security-policy
    uv.lock
```

The parts with a tick are in the commands below. No part is required. If you take none, skip steps 2 to 5.

- [x] [`agents-file`](../parts/agents-file/python.md): One page that tells coding agents and new people your commands and where new things go.
- [x] [`first-test`](../parts/first-test/python.md): A small test that passes at once. It loads your code.
- [x] [`ci`](../parts/ci/python.md): GitHub tests every pull request, a change that somebody proposes, and every push to your main branch. This is called CI.
- [x] [`example`](../parts/example/python.md): A small example program, and a test that runs every program directly in `examples/`, but none in folders below it.
- [ ] [`docs-user`](../parts/docs-user/README.md): A folder for pages that help people use your project. Its `README.md` says where each kind of page goes and how to name it.
- [ ] [`docs-dev`](../parts/docs-dev/README.md): A folder for pages that help people and agents change your project. Its `README.md` says where each kind of page goes and how to name it.
- [ ] [`docs-product`](../parts/docs-product/README.md): One page that says who your project is for, which problem it solves and what it will not do. An agent can check a wish against it before it builds.
- [ ] [`decisions`](../parts/decisions/README.md): One short page per decision that somebody will question later.
- [ ] [`work-tracker`](../parts/work-tracker/README.md): `work/` has one file for each piece of work: its goal, who has it and the next step. People and agents see what is going on without another service.
- [ ] [`scripts-folder`](../parts/scripts-folder/README.md): `scripts/` keeps your helper scripts in one place, with a table that says what each one does and how to run it.
- [ ] [`changelog`](../parts/changelog/README.md): `CHANGELOG.md` tells your users what changed, and `docs/dev/releasing.md` says how to release. Nothing is published by itself.
- [ ] [`contributing`](../parts/contributing/README.md): `CONTRIBUTING.md` tells other people how to set up your project, test it and send a change.
- [ ] [`security-policy`](../parts/security-policy/README.md): `SECURITY.md` tells people how to report a security hole in private and what happens next.
- [ ] [`issue-forms`](../parts/issue-forms/README.md): Two forms on GitHub, one for bugs and one for ideas, that ask for what you need to know.

After step 7 you can add these, each from its own page:

- [ ] [`tests-by-kind`](../parts/tests-by-kind/python.md): Folders for your tests
- [ ] [`agent-limits`](../parts/agent-limits/README.md): Limits for coding agents

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `uv --version` shows a version number. uv installs Python and packages for you. Missing? [Install uv](https://docs.astral.sh/uv/getting-started/installation/).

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

uv writes the project and makes it a Git repository. `--author-from none` keeps your email address out, and `--no-workspace` keeps it apart from other projects:

```shell
uv init --lib --author-from none --no-workspace
```

You see `Initialized project`.

Only with `first-test`, `ci` or `example`: install pytest, the tool that runs the tests:

```shell
uv add --dev pytest
```

You see `+ pytest`.

- For a program that people run as a command, write `--package` instead of `--lib`. Try it at the end with `uv run my-project`.
- For no `README.md`, write `--lib --no-readme` instead of `--lib`. The one that uv writes is empty.

## 2. Download the parts next to your project

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

If it says `already exists`, write any name that is not taken yet, such as `../template-draft-2`, here and in all later commands.

## 3. See what will be added

**You choose the part names, the same here and in step 4.** Delete those you do not take, and add others that you take.

This looks whether the files fit, and changes nothing:

```shell
git --git-dir=.git apply --index --check ../template-draft/patches/python/agents-file.patch ../template-draft/patches/python/first-test.patch ../template-draft/patches/python/ci.patch ../template-draft/patches/python/example.patch
```

This prints nothing.

This shows them, and changes nothing:

```shell
git --git-dir=.git apply --check --summary ../template-draft/patches/python/agents-file.patch ../template-draft/patches/python/first-test.patch ../template-draft/patches/python/ci.patch ../template-draft/patches/python/example.patch
```

You see:

```text
 create mode 100644 .parts/agents-file.toml
 create mode 100644 AGENTS.md
 create mode 100644 .parts/first-test.toml
 create mode 100644 tests/test_package.py
 create mode 100644 .github/workflows/check.yml
 create mode 100644 .parts/ci.toml
 create mode 100644 .parts/example.toml
 create mode 100644 examples/quickstart.py
 create mode 100644 tests/test_examples.py
```

- To add one, open its page to see what it needs. Then put a space and its name at the end of both commands:

  ```text
  ../template-draft/patches/docs-user.patch
  ../template-draft/patches/docs-dev.patch
  ../template-draft/patches/docs-product.patch
  ../template-draft/patches/decisions.patch
  ../template-draft/patches/work-tracker.patch
  ../template-draft/patches/scripts-folder.patch
  ../template-draft/patches/changelog.patch
  ../template-draft/patches/contributing.patch
  ../template-draft/patches/security-policy.patch
  ../template-draft/patches/issue-forms.patch
  ```

**Stop if you see `error`, or no list.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/python/agents-file.patch ../template-draft/patches/python/first-test.patch ../template-draft/patches/python/ci.patch ../template-draft/patches/python/example.patch
```

This prints nothing.

## 5. Fill in the blanks

Only with `agents-file`, `docs-product`, `changelog`, `contributing` or `security-policy`: some words only you know. This shows where they belong:

```shell
git grep FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Only with `agents-file`, but without `first-test` and `example`: delete the two rows "Test" from `AGENTS.md`.

Only with `ci`: if your main branch is not called `main` or `master`, write its name into `.github/workflows/check.yml`.

Only with `agents-file`, and with `docs-user`, `docs-dev`, `docs-product`, `decisions`, `work-tracker` or `scripts-folder`: in `AGENTS.md`, add the rows for the parts that you took at the end of the table under "Where new things go":

```text
| A page for people who use the project | `docs/user/`, see its README |
| A page for people who change the project | `docs/dev/`, see its README |
| What the project is for, what it will not do, and what comes next | `docs/product/`. Check a wish against it before you build |
| A choice that somebody will question later | `docs/decisions/`, see its README |
| A piece of work, or an idea for later | `work/items/`, finished work in `work/archive/`, see `work/README.md`. No name under "Who", no start |
| A script that somebody starts by hand | `scripts/`, with a row in its README |
```

## 6. Check the result

Only with `first-test` or `example`: run the tests:

```shell
uv run pytest
```

You see `passed`.

Only without `first-test` and `example`: build it:

```shell
uv build
```

It ends without an error.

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

To add or remove a part later, open its page. Files in `.parts/` are only notes of what you took. No credit needed ([MIT-0](../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
