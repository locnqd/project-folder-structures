<!-- Written by tools/build.py. Change kinds/package.toml or ecosystems/python.toml, not this page. -->
# Start a new Python package

You get a project whose code other people can install and import, or run as a command.

Already have a project? Take single parts from the [list](../README.md#parts). The commands on this page are the same in PowerShell, bash and zsh.

**Coding agents:** show the user the list below and ask for the name of the project and the parts. Create, download and install nothing before the answer. Run the commands as they are, and skip those that begin with "Only if you take" other parts. Ask for the words in step 6, do not make them up. Commit only if the user told you to.

## Choose your parts

No part is required. The ones with a tick are in the commands below. You can leave out each of them, and add or remove one later.

- [x] [`agents-file`](../parts/agents-file/python.md): One page that tells coding agents and new people your commands and where new things go. Files: `AGENTS.md`.
- [x] [`first-test`](../parts/first-test/python.md): A small test that passes at once. It checks that your package can be imported. Files: `tests/test_package.py`.
- [x] [`ci`](../parts/ci/python.md): GitHub runs your tests when somebody proposes a change (a pull request) and when your main branch changes. This is called CI. Files: `.github/workflows/check.yml`.
- [x] [`example`](../parts/example/python.md): A small example program, and a test that runs every file in `examples/`, so that none of them goes stale. Files: `examples/quickstart.py`, `tests/test_examples.py`.
- [ ] [`decisions`](../parts/decisions/README.md): One short page per decision that somebody will question later. Files: `docs/decisions/README.md`.
- [ ] [`changelog`](../parts/changelog/README.md): `CHANGELOG.md` tells your users what changed, and `docs/releasing.md` says how to release. Nothing is published by itself. Files: `CHANGELOG.md`, `docs/releasing.md`.
- [ ] [`contributing`](../parts/contributing/README.md): `CONTRIBUTING.md` tells other people how to set up your project, test it and send a change. Files: `CONTRIBUTING.md`.
- [ ] [`security-policy`](../parts/security-policy/README.md): `SECURITY.md` tells people how to report a security hole in private and what happens next. Files: `SECURITY.md`.
- [ ] [`issue-forms`](../parts/issue-forms/README.md): Two forms on GitHub, one for bugs and one for ideas, that ask for what you need to know. Files: `.github/ISSUE_TEMPLATE/bug.yml`, `.github/ISSUE_TEMPLATE/config.yml`, `.github/ISSUE_TEMPLATE/idea.yml`.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `uv --version` shows a version number. uv installs Python and packages for you. If the command is missing, [install uv](https://docs.astral.sh/uv/getting-started/installation/).

## 1. Choose the folder

Open a terminal, the window where you type commands. Go to the folder where you keep your projects. It must not be inside a Git repository, a project whose history Git keeps:

```shell
git rev-parse --show-toplevel
```

You see `fatal: not a git repository`. Here, that is good. **Stop if you see the name of a folder,** and go to another folder.

## 2. Create the project

Write the name of your own project instead of `my-project`.

uv makes the folder `my-project` and a Git repository in it. `--author-from none` keeps your email address out of the project:

```shell
uv init --lib --author-from none my-project
```

You see `Initialized project`.

Go into the new folder. Stay there for all steps that follow. This prints nothing:

```shell
cd my-project
```

Only if you take `first-test`, `ci` or `example`: install pytest, the tool that runs the tests:

```shell
uv add --dev pytest
```

You see `+ pytest` in the list.

- For a program that people run as a command, write `--package` instead of `--lib`. Try it at the end with `uv run my-project`.
- For no `README.md`, write `--lib --no-readme` instead of `--lib`. The one that uv writes is empty.

## 3. Download the parts next to your project

This makes the folder `template-draft` beside your own:

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

## 4. See what will be added

This changes nothing. The command holds the parts with a tick:

```shell
git --git-dir=.git apply --index --check --summary ../template-draft/patches/python/agents-file.patch ../template-draft/patches/python/first-test.patch ../template-draft/patches/python/ci.patch ../template-draft/patches/python/example.patch
```

- To leave a part out, delete its name, here and in step 5.
- To take one more, open its page to see what it needs. Then put a space and its name at the end, here and in step 5:

  ```text
  ../template-draft/patches/decisions.patch
  ../template-draft/patches/changelog.patch
  ../template-draft/patches/contributing.patch
  ../template-draft/patches/security-policy.patch
  ../template-draft/patches/issue-forms.patch
  ```

With the parts as they are, you see:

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

Files in `.parts/` are notes of what you took. No tool needs them.

**Stop if you see `error`, or no lines at all.** See [If something goes wrong](#if-something-goes-wrong).

## 5. Add the files

This prints nothing. That is normal.

```shell
git --git-dir=.git apply --index ../template-draft/patches/python/agents-file.patch ../template-draft/patches/python/first-test.patch ../template-draft/patches/python/ci.patch ../template-draft/patches/python/example.patch
```

## 6. Fill in the blanks

Only if you take `agents-file`, `changelog`, `contributing` or `security-policy`: some words only you know. This shows where they belong:

```shell
git grep --untracked FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Run the command again, until it prints nothing.

Only if you take `decisions` and `agents-file`: in `AGENTS.md`, add this row to the table under "Where new things go":

```text
| A choice that somebody will question later | `docs/decisions/`, see its README |
```

Only if you take `agents-file`, but none of `first-test`, `ci` and `example`: delete the two rows "Test" from `AGENTS.md`, until you have tests.

## 7. Check the result

Only if you take `first-test` or `example`: run the tests:

```shell
uv run pytest
```

You see `passed`.

Only if you take none of `first-test` and `example`: build the package:

```shell
uv build
```

It ends without an error.

Your project is ready.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: you have a file with that name, and it stays as it is. Leave that part out, or open its page from the list above.
- `'--index' outside a repository`: you are not in the top folder of your project, or it is not a Git repository yet. Nothing was added.
- `destination path '../template-draft' already exists`: you downloaded the parts before. Get the newest ones with `git -C ../template-draft pull`, then go on with the next step.

## Next

Optional: save everything as your first commit, a state that you can go back to. This chooses all files:

```shell
git add --all
```

This saves them:

```shell
git commit -m "Start the project"
```

To remove a part, open its page from the list above. To start over, delete the folder of your project, as long as it holds no work of yours. You need the folder `template-draft` again only to add or remove a part.

The files are yours, no credit needed ([MIT-0](../LICENSE)). We run the commands every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
