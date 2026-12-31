<!-- Written by tools/build.py. Change kinds/service.toml or ecosystems/, not this page. -->
# Start a new Python service

You get the skeleton for a service: a program that runs on by itself in the background. It has no web page. For example a bot, a worker that does jobs one after the other, or a program that wakes up every hour. A service may wait for messages, such as those of a chat.

An API is different: other programs send it requests at an address. For an API, start a [backend](../README.md#start-a-new-project).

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
        user/README.md             [ ] docs-user
    handlers/README.md             [ ] handlers-folder
    jobs/README.md                 [ ] jobs-folder
    queries/README.md              [ ] queries
    services/README.md             [ ] services-folder
    tests/test_main.py             [x] first-test
    .env.example                   [x] env-example
    .gitignore
    .python-version
    AGENTS.md                      [x] agents-file
    CHANGELOG.md                   [ ] changelog
    CONTRIBUTING.md                [ ] contributing
    main.py
    pyproject.toml
    README.md
    SECURITY.md                    [ ] security-policy
    uv.lock
```

The parts with a tick are in the commands below. No part is required. If you take none, skip steps 2 to 5.

- [x] [`agents-file`](../parts/agents-file/python-app.md): One page that tells coding agents and new people your commands and where new things go.
- [x] [`first-test`](../parts/first-test/python-app.md): A small test that passes at once.
- [x] [`ci`](../parts/ci/python-app.md): GitHub tests every pull request, a change that somebody proposes, and every push to your main branch.
- [x] [`env-example`](../parts/env-example/README.md): `.env.example` lists the settings of your project without their secret values, and Git ignores your own `.env`.
- [x] [`operations`](../parts/operations/README.md): One page for the person who runs your app: start, stop, read the logs, go back and ask for help.
- [x] [`docs-dev`](../parts/docs-dev/README.md): A folder for pages that help people and agents change your project.
- [ ] [`handlers-folder`](../parts/handlers-folder/README.md): For a service in Python: a folder `handlers/` for what your program does when a message or an event comes in, with a short `README.md`.
- [ ] [`jobs-folder`](../parts/jobs-folder/README.md): For a service in Python: a folder `jobs/` for what your program does at a time of its own, such as every hour, with a short `README.md`.
- [ ] [`services-folder`](../parts/services-folder/README.md): For a service in Python: a folder `services/` for the work of your program, with a short `README.md`.
- [ ] [`decisions`](../parts/decisions/README.md): One short page per decision that somebody will question later.
- [ ] [`operations-pages`](../parts/operations-pages/README.md): Two folders for an app that several people keep running: the steps for each job or failure, and a report on each outage.
- [ ] [`deploy`](../parts/deploy/README.md): A folder for the files that put your program online.
- [ ] [`queries`](../parts/queries/README.md): A folder for the SQL files of your program, one query in each.
- [ ] [`docs-user`](../parts/docs-user/README.md): A folder for pages that help people use your project.

After step 7 you can add these, or others from the [list](../README.md#parts), each from its own page:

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

Make a new folder, with the name of your project instead of `my-project`:

```shell
mkdir my-project
```

**Stop if you see an error:** the name is taken. Choose another.

Go into it, and stay there:

```shell
cd my-project
```

uv writes a small program, `main.py`, and makes the folder a Git repository. `--no-package` keeps the files flat, `--author-from none` keeps your email address out, and `--no-workspace` keeps the project apart from other projects:

```shell
uv init --no-workspace --author-from none --no-package
```

You see `Initialized project`.

uv's `.gitignore` does not name `.env`, the file for passwords and keys, or files with private keys, such as `*.pem` and `*.key`. Before you make or copy such a file into your project, add these lines at the end of `.gitignore`:

```text
.env
.env.*
!.env.example
# Private keys. Is one of these a public certificate that Git should keep?
# Then add its own path below: !/ca.pem for one beside this file, !/certs/ca.pem for one in certs/
*.pem
*.key
```

Only with `first-test` or `ci`: install pytest, the tool that runs the tests:

```shell
uv add --dev pytest
```

You see `+ pytest`.

- A server stops a program with the signal SIGTERM, not with Ctrl and C. It ends a Python program at once, in the middle of its work. To finish the work first, handle the signal with [`signal`](https://docs.python.org/3/library/signal.html).
- Nobody watches such a program. Write what it does with [`logging`](https://docs.python.org/3/library/logging.html): what `print` writes into a file can come much later, or be lost.
- Python reads no `.env` file by itself. If you have a `.env` file, start with `uv run --env-file .env main.py`. Your program gets each setting with `os.environ`.
- Once your program runs on by itself, write in `docs/operations/run.md`, if you have it, how somebody sees that it still runs, such as a message once an hour, and where its messages go.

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
git -c alias.part='!sh ../project-folder-structures/part.sh' part look python-app/agents-file python-app/first-test python-app/ci env-example operations docs-dev
```

You see:

```text
python-app/agents-file at the top folder
  add AGENTS.md
python-app/first-test at the top folder
  add tests/test_main.py
python-app/ci at the top folder
  add .github/workflows/check.yml
env-example at the top folder
  add .env.example
operations at the top folder
  add docs/operations/run.md
docs-dev at the top folder
  add docs/dev/README.md
Nothing was changed.
```

- To add one, open its page to see what it needs. Then put a space and its name at the end of the command, here and in step 4:

  ```text
  python-app/handlers-folder
  python-app/jobs-folder
  python-app/services-folder
  decisions
  operations-pages
  deploy
  queries
  docs-user
  ```

**Does a line say `keep`?** Step 1 writes none of these files, so your folder was not empty. Stop, and look at that file before you go on.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 4. Add the files

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add python-app/agents-file python-app/first-test python-app/ci env-example operations docs-dev
```

It names each file again, and asks you to commit. Wait with that: step 7 does it.

## 5. Fill in the blanks

Only with `agents-file` or `operations`: some words only you know. This shows where they belong:

```shell
git grep FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Only with `agents-file`, but without `first-test`: delete the row "Test" from `AGENTS.md`.

Only with `ci`: if your main branch is not called `main` or `master`, write its name into `.github/workflows/check.yml`.

Only with `agents-file`, and with `operations`, `docs-dev`, `handlers-folder`, `jobs-folder`, `services-folder` or `docs-user`: in `AGENTS.md`, add the rows for the parts that you took at the end of the table under "Where new things go":

```text
| What somebody needs to keep the app running | `docs/operations/`, see `run.md` |
| A page for people who change the project | `docs/dev/`, see its README |
| What happens when a message or an event comes in | `handlers/TOPIC.py` |
| What the clock starts | `jobs/TOPIC.py` |
| The work itself | `services/TOPIC.py` |
| A page for people who use the project | `docs/user/`, see its README |
```

Only with `agents-file`, and with `decisions`, `operations-pages`, `deploy` or `queries`: did `add` print `Put this row` or `Put these rows`? This step does not list them. Copy each row below such a line to the end of the table under "Where new things go" in `AGENTS.md`, once.

## 6. Check the result

Only with `first-test`: run the tests:

```shell
uv run python -m pytest
```

You see `passed` in the last line, without `failed` or `error`.

Start the program:

```shell
uv run main.py
```

You see `Hello from`. The name of your project follows these words. Then the program ends. Your work goes into `main()`, and a program that runs on has a loop there. To stop such a program, press the keys Ctrl and C together: Python then shows `KeyboardInterrupt`, which is right.

The skeleton is ready. What you make in it is yours.

## 7. Save your first commit

Add this at the end of `.gitignore`:

```text
!/uv.lock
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
- To start over, begin at step 1 with another name.

To add or remove a part later, open its page. Files in `.parts/` are only notes of what you took. No credit needed ([MIT-0](../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
