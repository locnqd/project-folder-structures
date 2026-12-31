<!-- Written by tools/build.py. Change kinds/backend.toml or ecosystems/, not this page. -->
# Start a new FastAPI backend

You get the skeleton for a backend that is an API: a program that waits for requests and answers them, and has no web page of its own. Other programs ask it, such as a phone app or a web page that lives elsewhere.

A program that runs on without anybody asking it, such as a bot or a worker that does jobs one after the other, is something else: a service, in [Python](service-python-app.md) or in [Go](service-go.md).

Already have a project? Take single parts from the [list](../README.md#parts). The commands work in PowerShell, bash and zsh.

**Coding agents:** show the user the tree and the list below and ask for the names of the project and the parts. Create, download and install nothing before the answer. Change only these names in the commands. Skip what is only for other parts. Stop if a command does not show what the page says. Ask for the words that fill the blanks. Commit only if the user told you to.

## Choose your parts

This comes out. `[x]`: a part that you get if you change nothing. `[ ]`: a part that you can add. After a folder, the box counts for all in it. No box: step 1 makes it.

```text
my-project/
    .github/
        ISSUE_TEMPLATE/            [ ] issue-forms
        workflows/check.yml        [x] ci
    .parts/                        notes on the parts you took
    deploy/README.md               [ ] deploy
    docs/
        decisions/README.md        [ ] decisions
        dev/
            README.md              [x] docs-dev
            releasing.md           [ ] changelog
        operations/
            postmortems/README.md  [ ] operations-pages
            runbooks/README.md     [ ] operations-pages
            run.md                 [x] operations
        product/README.md          [ ] docs-product
        user/README.md             [x] docs-user
    models/                        [x] code-folders
    queries/README.md              [ ] queries
    routers/                       [x] code-folders
    services/                      [x] code-folders
    tests/
        integration/README.md      [ ] tests-by-kind
        unit/README.md             [ ] tests-by-kind
        test_main.py               [x] first-test
    .env.example                   [x] env-example
    .gitignore                     [x] gitignore
    AGENTS.md                      [x] agents-file
    CHANGELOG.md                   [ ] changelog
    conftest.py                    [x] first-test
    CONTRIBUTING.md                [ ] contributing
    main.py
    pyproject.toml
    README.md
    SECURITY.md                    [ ] security-policy
    uv.lock
```

The parts with a tick are in the commands below. No part is required. If you take none, skip steps 2 to 5.

- [x] [`agents-file`](../parts/agents-file/fastapi.md): One page that tells coding agents and new people your commands and where new things go.
- [x] [`first-test`](../parts/first-test/fastapi.md): A small test that passes at once.
- [x] [`ci`](../parts/ci/fastapi.md): GitHub tests every pull request, a change that somebody proposes, and every push to your main branch.
- [x] [`env-example`](../parts/env-example/README.md): `.env.example` lists the settings of your project without their secret values, and Git ignores your own `.env`.
- [x] [`gitignore`](../parts/gitignore/fastapi.md): Keeps files such as build results and settings with passwords out of Git, also for everybody who gets a copy of your project.
- [x] [`operations`](../parts/operations/README.md): One page for the person who runs your app: start, stop, read the logs, go back and ask for help.
- [x] [`docs-user`](../parts/docs-user/README.md): A folder for pages that help people use your project.
- [x] [`docs-dev`](../parts/docs-dev/README.md): A folder for pages that help people and agents change your project.
- [ ] [`decisions`](../parts/decisions/README.md): One short page per decision that somebody will question later.
- [ ] [`operations-pages`](../parts/operations-pages/README.md): Two folders for an app that several people keep running: the steps for each job or failure, and a report on each outage.
- [ ] [`deploy`](../parts/deploy/README.md): A folder for the files that put your program online.
- [ ] [`queries`](../parts/queries/README.md): A folder for the SQL files of your program, one query in each.

**Ways to arrange your code. Take one of them, or none:** each adds folders with a short `README.md`, and no code. The commands below have `code-folders`. To take another instead, delete it from both commands of steps 3 and 4, and add the other. The tree shows `code-folders`. The others come in its place.

- [x] [`code-folders`](../parts/code-folders/fastapi.md): for a small app, or one that follows the examples of its framework.
- [ ] [`code-by-feature`](../parts/code-by-feature/fastapi.md): for an app where most changes stay inside one feature, such as billing or login.
- [ ] [`code-ports-adapters`](../parts/code-ports-adapters/README.md): for a FastAPI app whose database or outside services may be exchanged.

After step 7 you can add these, or others from the [list](../README.md#parts), each from its own page:

- [ ] [`tests-by-kind`](../parts/tests-by-kind/fastapi.md): Folders for your tests
- [ ] [`docs-product`](../parts/docs-product/README.md): What the project is for
- [ ] [`agent-limits`](../parts/agent-limits/README.md): Limits for coding agents
- [ ] [`changelog`](../parts/changelog/README.md): Changelog and release page
- [ ] [`contributing`](../parts/contributing/README.md): How to contribute
- [ ] [`security-policy`](../parts/security-policy/README.md): Security policy
- [ ] [`issue-forms`](../parts/issue-forms/README.md): Issue forms

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `uv --version` shows a version number. uv installs Python and packages for you. Missing? [Install uv](https://docs.astral.sh/uv/getting-started/installation/).

## 1. Create the project

Open a terminal, the window where you type commands. Go to the folder with your projects. It must not be inside another project or a Git repository, a folder with a history:

```shell
git rev-parse --show-toplevel
```

Go on if you see `fatal: not a git repository`. Stop if you see the name of a folder, and go to another one.

Look for a Python project in the folders above. The starter of the API would change it:

```shell
uv workspace dir
```

Go on if you see `found in current directory or any parent directory`. Stop if you see the name of a folder, and go to a folder outside it.

Make a new folder, with the name of your project instead of `my-project`:

```shell
mkdir my-project
```

**Stop if you see an error:** the name is taken. Choose another.

Go into it, and stay there:

```shell
cd my-project
```

Make the folder a Git repository:

```shell
git init
```

You see `Initialized empty Git repository`.

The [official starter](https://github.com/fastapi/fastapi-new) of FastAPI writes a small API into this folder and installs its packages:

```shell
uvx fastapi-new
```

You see `Success!`. Do not run the commands that it names.

Only with `first-test` or `ci`: install pytest, the tool that runs the tests:

```shell
uv add --dev pytest
```

You see `+ pytest`.

- Do you keep data in a database? [Alembic](https://alembic.sqlalchemy.org/en/latest/tutorial.html), the tool of SQLAlchemy for this, saves each change of its tables as a file. Its page writes the address of the database into `alembic.ini`. Do not do that with a password: Git keeps that file. Keep the address in `.env`, in a line that begins with `DATABASE_URL=`. Run `uv add alembic`, then `uv run alembic init migrations`, and put these two lines into `migrations/env.py`, below the line `config = context.config`: `import os` and `config.set_main_option("sqlalchemy.url", os.environ["DATABASE_URL"].replace("%", "%%"))`. Then go on with its page, and write `uv run --env-file .env` before each of its `alembic` commands. `init` needs a folder `migrations` that is empty or not there yet.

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
git -c alias.part='!sh ../project-folder-structures/part.sh' part look fastapi/agents-file fastapi/code-folders fastapi/first-test fastapi/ci env-example fastapi/gitignore operations docs-user docs-dev
```

You see:

```text
fastapi/agents-file at the top folder
  add AGENTS.md
fastapi/code-folders at the top folder
  add models/README.md
  add models/__init__.py
  add routers/README.md
  add routers/__init__.py
  add services/README.md
  add services/__init__.py
fastapi/first-test at the top folder
  add conftest.py
  add tests/test_main.py
fastapi/ci at the top folder
  add .github/workflows/check.yml
env-example at the top folder
  add .env.example
fastapi/gitignore at the top folder
  add .gitignore
operations at the top folder
  add docs/operations/run.md
docs-user at the top folder
  add docs/user/README.md
docs-dev at the top folder
  add docs/dev/README.md
Nothing was changed.
```

- To add one, open its page to see what it needs. Then put a space and its name at the end of the command, here and in step 4:

  ```text
  fastapi/code-by-feature
  fastapi/code-ports-adapters
  decisions
  operations-pages
  deploy
  queries
  ```

**Does a line say `keep`?** Step 1 writes none of these files, so your folder was not empty. Stop, and look at that file before you go on.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 4. Add the files

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add fastapi/agents-file fastapi/code-folders fastapi/first-test fastapi/ci env-example fastapi/gitignore operations docs-user docs-dev
```

It names each file again, and asks you to commit. Wait with that: step 7 does it.

## 5. Fill in the blanks

Only with `agents-file` or `operations`: some words only you know. This shows where they belong:

```shell
git grep FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Only with `agents-file`, but without `first-test`: delete the row "Test" from `AGENTS.md`.

Only with `code-folders` and `agents-file`: in `AGENTS.md`, put these rows in the place of the row "Code" in the table under "Where new things go":

```text
| API route | `routers/TOPIC.py`, and `main.py` adds it |
| The work behind a route | `services/TOPIC.py` |
| The fields of your data | `models/TOPIC.py` |
```

Only with `ci`: if your main branch is not called `main` or `master`, write its name into `.github/workflows/check.yml`.

Only with `env-example`, but without `gitignore`: add this at the end of `.gitignore`, or create the file:

```text
.env
.env.*
!.env.example
# Private keys. Is one of these a public certificate that Git should keep?
# Then add its own path below: !/ca.pem for one beside this file, !/certs/ca.pem for one in certs/
*.pem
*.key
```

Only with `agents-file`, and with `operations`, `docs-user` or `docs-dev`: in `AGENTS.md`, add the rows for the parts that you took at the end of the table under "Where new things go":

```text
| What somebody needs to keep the app running | `docs/operations/`, see `run.md` |
| A page for people who use the project | `docs/user/`, see its README |
| A page for people who change the project | `docs/dev/`, see its README |
```

Only with `code-by-feature` and `agents-file`: in `AGENTS.md`, put these rows in the place of the row "Code" in the table under "Where new things go":

```text
| API route, other code or test of one feature | `features/FEATURE_NAME/`, and `main.py` adds its routes |
| Code for several features | `shared/`, once a second feature needs it |
```

Only with `code-ports-adapters` and `agents-file`: in `AGENTS.md`, put these rows in the place of the row "Code" in the table under "Where new things go":

```text
| Rule of the app | `core/`, which never imports from `adapters/` |
| What the rules need from outside | `ports/`, without the code that does it |
| API route, or code for one database or service | `adapters/`, and `main.py` connects it |
```

Only with `agents-file`, and with `decisions`, `operations-pages`, `deploy` or `queries`: did `add` print `Put this row` or `Put these rows`? This step does not list them. Copy each row below such a line to the end of the table under "Where new things go" in `AGENTS.md`, once.

## 6. Check the result

Only with `first-test`: run the tests:

```shell
uv run python -m pytest
```

You see `passed` in the last line, without `failed` or `error`.

Do you have a `.env` file? Then start the API with `uv run --env-file .env fastapi dev` in place of the command below: `fastapi dev` does not read that file by itself. Start the app. It runs until you stop it:

```shell
uv run fastapi dev
```

Wait until you see its address.

Open `http://127.0.0.1:8000` in your browser. You see `Hello World`. `http://127.0.0.1:8000/docs` lists all that the API can do.

Press the keys Ctrl and C together to stop the app.

The skeleton is ready. What you make in it is yours.

## 7. Save your first commit

Only without `gitignore`: add this at the end of `.git/info/exclude`, Git's private list. It stays on this computer, and copies of your project do not get it:

```text
# Installed packages, and what Python and pytest write while they run
.venv/
__pycache__/
.pytest_cache/

*.log

# Settings and passwords
.env
.env.*
!.env.example

# Private keys. Is one of these a public certificate that Git should keep?
# Then add its own path below: !/ca.pem for one in the project's top folder, !/certs/ca.pem for one in certs/
*.pem
*.key

!uv.lock
```

The next command asks about secrets or installed packages. `private.pem` and `private.key` stand for any private key: you need no such file. It shows each name that Git leaves out:

```shell
git check-ignore .env .venv private.pem private.key
```

You see:

```text
.env
.venv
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
- `address already in use`: stop the other program that uses this address, then start the API again.
- To start over, begin at step 1 with another name.

To add or remove a part later, open its page. Files in `.parts/` are only notes of what you took. No credit needed ([MIT-0](../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
