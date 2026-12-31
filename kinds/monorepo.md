<!-- Written by tools/build.py. Change kinds/monorepo.toml or ecosystems/, not this page. -->
# Start a new monorepo

You get one Git repository for several Python packages or programs that share code. Each has its own folder, and uv, the tool that installs Python and packages, keeps them together. uv calls this a workspace, and each package or program in it a member.

Already have a project? Take single parts from the [list](../README.md#parts). The commands work in PowerShell, bash and zsh.

**Coding agents:** show the user the tree and the list below and ask for the names of the project and the parts. Create, download and install nothing before the answer. Change only these names in the commands. Skip what is only for other parts. Stop if a command does not show what the page says. Ask for the words that fill the blanks. Commit only if the user told you to.

## Choose your parts

This comes out. `[x]`: a part that you get if you change nothing. `[ ]`: a part that you can add. After a folder, the box counts for all in it. No box: step 1 makes it.

```text
my-project/
    .github/
        ISSUE_TEMPLATE/             [ ] issue-forms
        workflows/check.yml         [x] ci
    .parts/                         notes on the parts you took
    apps/README.md                  [x] workspace-folders
    docs/
        decisions/README.md         [ ] decisions
        dev/README.md               [ ] docs-dev
        product/README.md           [ ] docs-product
        user/README.md              [ ] docs-user
    packages/
        my-lib/
            examples/quickstart.py  [ ] example
            src/my_lib/
                __init__.py
                py.typed
            tests/
                test_examples.py    [ ] example
                test_package.py     [x] first-test
            .python-version
            pyproject.toml
            README.md
        README.md                   [x] workspace-folders
    .gitignore                      [x] gitignore
    AGENTS.md                       [x] agents-file
    CONTRIBUTING.md                 [ ] contributing
    pyproject.toml
    SECURITY.md                     [ ] security-policy
    uv.lock                         once a package is installed
```

The parts with a tick are in the commands below. No part is required. If you take none, skip steps 2 to 5.

- [x] [`agents-file`](../parts/agents-file/uv-workspace.md): One page that tells coding agents and new people your commands and where new things go.
- [x] [`workspace-folders`](../parts/workspace-folders/README.md): `packages/` for code that others use and `apps/` for programs, each with a short `README.md` that says what belongs there.
- [x] [`ci`](../parts/ci/uv-workspace.md): GitHub tests every pull request, a change that somebody proposes, and every push to your main branch.
- [x] [`gitignore`](../parts/gitignore/uv-workspace.md): Keeps files such as build results and settings with passwords out of Git, also for everybody who gets a copy of your project.
- [x] [`first-test`](../parts/first-test/python.md) in `packages/my-lib`: A small test that passes at once.
- [ ] [`docs-user`](../parts/docs-user/README.md): A folder for pages that help people use your project.
- [ ] [`docs-dev`](../parts/docs-dev/README.md): A folder for pages that help people and agents change your project.
- [ ] [`docs-product`](../parts/docs-product/README.md): One page that says who your project is for, which problem it solves and what it will not do.
- [ ] [`decisions`](../parts/decisions/README.md): One short page per decision that somebody will question later.
- [ ] [`example`](../parts/example/python.md) in `packages/my-lib`: A small example for the people who use your code.

After step 7 you can add these, or others from the [list](../README.md#parts), each from its own page:

- [ ] [`contributing`](../parts/contributing/README.md): How to contribute
- [ ] [`security-policy`](../parts/security-policy/README.md): Security policy
- [ ] [`issue-forms`](../parts/issue-forms/README.md): Issue forms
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

Make it a Git repository:

```shell
git init
```

You see `Initialized empty Git repository`.

Make the top folder a uv project. It holds no code, only the list of its members. `--no-workspace` keeps it apart from other projects:

```shell
uv init --bare --no-workspace
```

You see `Initialized project`.

Make the first member, a package called `my-lib`. uv adds it to the list in `pyproject.toml`. `--author-from none` keeps your email address out. The member and your project must have different names, and uv treats `my_lib` and `my-lib` alike. For another name, write it instead of `my-lib` here and in all later commands:

```shell
uv init --lib --author-from none packages/my-lib
```

You see `as member of workspace`.

Only with `ci`, `first-test` in `packages/my-lib` or `example` in `packages/my-lib`: install pytest, the tool that runs the tests:

```shell
uv --directory packages/my-lib add --dev pytest
```

You see `+ pytest`.

## 2. Download the parts next to your project

```shell
git clone https://github.com/locnqd/project-folder-structures ../project-folder-structures
```

If it says `already exists`, write any name that is not taken yet, such as `../project-folder-structures-2`, here and in all later commands.

The commands below run the script [`part.sh`](../part.sh) from that folder. It uses Git and the tools that come with Git. You can read it first. On Windows, one of them can take half a minute.

## 3. See what will be added

**You choose the part names, the same here and in step 4.** Delete those you do not take, and add others that you take. Skip a command that has no name left. Do not add `=` and a folder to a name: the later steps use the usual folders.

For the top folder:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look uv-workspace/agents-file uv-workspace/workspace-folders uv-workspace/ci uv-workspace/gitignore
```

You see:

```text
uv-workspace/agents-file at the top folder
  add AGENTS.md
uv-workspace/workspace-folders at the top folder
  add apps/README.md
  add packages/README.md
uv-workspace/ci at the top folder
  add .github/workflows/check.yml
uv-workspace/gitignore at the top folder
  add .gitignore
Nothing was changed.
```

- To add one, open its page to see what it needs. Then put a space and its name at the end of the command, here and in step 4:

  ```text
  docs-user
  docs-dev
  docs-product
  decisions
  ```

For `packages/my-lib`:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look python/first-test=packages/my-lib
```

You see:

```text
python/first-test at packages/my-lib
  add packages/my-lib/tests/test_package.py
Nothing was changed.
```

- To add one, open its page to see what it needs. Then put a space and its name at the end of the command, here and in step 4:

  ```text
  python/example=packages/my-lib
  ```

**Does a line say `keep`?** Step 1 writes none of these files, so your folder was not empty. Stop, and look at that file before you go on.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 4. Add the files

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add uv-workspace/agents-file uv-workspace/workspace-folders uv-workspace/ci uv-workspace/gitignore
```

It names each file again, and asks you to commit. Wait with that: step 7 does it.

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add python/first-test=packages/my-lib
```

It names each file again, and asks you to commit. Wait with that: step 7 does it.

## 5. Fill in the blanks

Only with `agents-file` or `docs-product`: some words only you know. This shows where they belong:

```shell
git grep FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Only with `agents-file`, but without `first-test` in `packages/my-lib` and `example` in `packages/my-lib`: delete the two rows "Test" and "Test one member" from `AGENTS.md`.

Only with `agents-file`, but without `workspace-folders`: delete the two rows with `of the workspace` from `AGENTS.md`.

Only with `ci`: if your main branch is not called `main` or `master`, write its name into `.github/workflows/check.yml`.

Only with `agents-file`, and with `docs-user`, `docs-dev` or `docs-product`: in `AGENTS.md`, add the rows for the parts that you took at the end of the table under "Where new things go":

```text
| A page for people who use the project | `docs/user/`, see its README |
| A page for people who change the project | `docs/dev/`, see its README |
| What the project is for, what it will not do, and what comes next | `docs/product/`. Check a wish against it before you build |
```

Only with `agents-file`, and with `decisions`: did `add` print `Put this row` or `Put these rows`? This step does not list them. Copy each row below such a line to the end of the table under "Where new things go" in `AGENTS.md`, once.

## 6. Check the result

Only with `first-test` in `packages/my-lib` or `example` in `packages/my-lib`: run the tests:

```shell
uv run --all-packages pytest --import-mode=importlib .
```

You see `passed` in the last line, without `failed` or `error`.

Only without `first-test` in `packages/my-lib` and `example` in `packages/my-lib`: build it:

```shell
uv build --all-packages
```

It ends without an error.

The skeleton is ready. What you make in it is yours.

## 7. Save your first commit

Only without `gitignore`: add this at the end of `.git/info/exclude`, Git's private list. It stays on this computer, and copies of your project do not get it:

```text
.venv/
__pycache__/
.pytest_cache/
dist/
*.egg-info/
*.log
.env
.env.*
!.env.example

# Private keys. Is one of these a public certificate that Git should keep?
# Then add its own path below: !/ca.pem for one in the project's top folder, !/certs/ca.pem for one in certs/
*.pem
*.key
!/uv.lock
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
- `import file mismatch`: two members have a test file with the same name. Run the tests with `--import-mode=importlib`, as the page says.
- To start over, begin at step 1 with another name.

## Add a second member later

Nothing moves. Each new member is a step of its own: begin from saved work, in the top folder. This example is a program in `apps/my-app` that uses `my-lib`:

- Make it: `uv init --package --author-from none apps/my-app`. For a package that others use, write `--lib` instead of `--package`, and `packages/` instead of `apps/`. Write your folder in all later commands. No other member may have that name, nor your project.
- If it uses another member: `uv --directory apps/my-app add my-lib`.
- If it gets tests: `uv --directory apps/my-app add --dev pytest`.
- If it is a program, start it: `uv --directory apps/my-app run my-app`. The last word is its name under `[project.scripts]` in its `pyproject.toml`.
- Only with `agents-file`: add its row to the table "Members" in `AGENTS.md`.
- Run `uv lock`, which writes the new member into `uv.lock`. Then save everything as in step 7.
- Only now add parts to it, such as [`first-test`](../parts/first-test/python.md). "Several projects in one repository" on that page says how its commands change. Write `apps/my-app` where it says `packages/ui`.

To add or remove a part later, open its page. Files in `.parts/` are only notes of what you took. No credit needed ([MIT-0](../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
