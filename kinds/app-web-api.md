<!-- Written by tools/build.py. Change kinds/app-web-api.toml or ecosystems/, not this page. -->
# Start a new app with a web page and an API

You get one Git repository for an app that you put online as two parts: a web page in `web/` (Vite, React, TypeScript), and in `api/` an API, the program that the page asks for data (FastAPI, Python).

Already have a project? Take single parts from the [list](../README.md#parts). The commands work in PowerShell, bash and zsh.

**Coding agents:** show the user the tree and the list below and ask for the names of the project and the parts. Create, download and install nothing before the answer. Change only these names in the commands. Skip what is only for other parts. Stop if a command does not show what the page says. Ask for the words that fill the blanks. Commit only if the user told you to.

## Choose your parts

This comes out. `[x]`: a part that you get if you change nothing. `[ ]`: a part that you can add. No box: step 1 makes it. `...`: more files.

```text
my-project/
    .github/
        ISSUE_TEMPLATE/
            bug.yml                [ ] issue-forms
            config.yml             [ ] issue-forms
            idea.yml               [ ] issue-forms
        workflows/check.yml        [x] ci
    .parts/                        notes on the parts you took
    api/
        .parts/                    notes on the parts you took
        models/
            __init__.py            [ ] code-folders
            README.md              [ ] code-folders
        routers/
            __init__.py            [ ] code-folders
            health.py              [x] api-types
            README.md              [ ] code-folders
        services/
            __init__.py            [ ] code-folders
            README.md              [ ] code-folders
        tests/
            integration/README.md  [ ] tests-by-kind
            unit/README.md         [ ] tests-by-kind
            test_main.py           [x] first-test
        .env.example               [x] env-example
        conftest.py                [x] first-test
        main.py                    changed by [x] api-types
        pyproject.toml
        README.md
        uv.lock
    docs/
        decisions/README.md        [ ] decisions
        dev/
            README.md              [x] docs-dev
            releasing.md           [ ] changelog
        operations/run.md          [x] operations
        product/README.md          [ ] docs-product
        user/README.md             [x] docs-user
    scripts/README.md              [ ] scripts-folder
    web/
        .parts/                    notes on the parts you took
        api-types/
            .gitignore             [x] api-types
            api.d.ts               [x] api-types
            package-lock.json      [x] api-types
            package.json           [x] api-types
            types.js               [x] api-types
        e2e/start.e2e.ts           [ ] e2e
        public/
        src/
            assets/
            components/README.md   [ ] code-folders
            lib/README.md          [ ] code-folders
            pages/README.md        [ ] code-folders
            App.test.tsx           [x] first-test
            App.tsx
            ...
        index.html
        package.json
        playwright.config.ts       [ ] e2e
        vite.config.ts             changed by [x] api-types
        ...
    work/
        archive/README.md          [ ] work-tracker
        items/README.md            [ ] work-tracker
        README.md                  [ ] work-tracker
    .gitignore                     [x] gitignore
    AGENTS.md                      [x] agents-file
    CHANGELOG.md                   [ ] changelog
    CONTRIBUTING.md                [ ] contributing
    SECURITY.md                    [ ] security-policy
```

Not in the tree: `code-by-feature` and `code-ports-adapters`. Each comes in the place of `code-folders`, as the list says.

The parts with a tick are in the commands below. No part is required. If you take none, skip steps 2 to 5.

- [x] [`agents-file`](../parts/agents-file/vite-fastapi.md): One page that tells coding agents and new people your commands and where new things go.
- [x] [`ci`](../parts/ci/vite-fastapi.md): GitHub tests every pull request, a change that somebody proposes, and every push to your main branch. This is called CI.
- [x] [`operations`](../parts/operations/README.md): One page for the person who runs your app: start, stop, read the logs, go back and ask for help.
- [x] [`docs-user`](../parts/docs-user/README.md): A folder for pages that help people use your project. Its `README.md` says where each kind of page goes and how to name it.
- [x] [`docs-dev`](../parts/docs-dev/README.md): A folder for pages that help people and agents change your project. Its `README.md` says where each kind of page goes and how to name it.
- [x] [`api-types`](../parts/api-types/README.md): `web/` gets its types from `api/`, and `ci` fails when they differ. Installs packages.
- [x] [`gitignore`](../parts/gitignore/vite-fastapi.md): Keeps installed packages, build results and settings with passwords out of Git, also for everybody who gets a copy of your project.
- [x] [`first-test`](../parts/first-test/README.md) in `web` and in `api`: A small test that passes at once. It loads your code.
- [x] [`env-example`](../parts/env-example/README.md) in `api`: `.env.example` lists the settings of your project without their secret values, and Git ignores your own `.env`.
- [ ] [`code-folders`](../parts/code-folders/README.md) in `web` and in `api`: Folders with a short `README.md` each, which says what belongs there. They hold no code.
- [ ] [`code-by-feature`](../parts/code-by-feature/README.md) in `web` and in `api`: One place for each thing that your app does: its code and tests stay together. The folders have a short `README.md` each and hold no code.
- [ ] [`code-ports-adapters`](../parts/code-ports-adapters/README.md) in `api`: For FastAPI: the rules of your app stay apart from its database and other outside services, so you can exchange one, or test the rules without it. The folders have a short `README.md` each and hold no code.

**These are different ways to arrange the same code. Take one of them, or none:**

- [`code-folders`](../parts/code-folders/README.md) is for a small app, or one that follows the examples of its framework.
- [`code-by-feature`](../parts/code-by-feature/README.md) is for an app where most changes stay inside one feature, such as billing or login.
- [`code-ports-adapters`](../parts/code-ports-adapters/README.md) is for a FastAPI app whose database or outside services may be exchanged.

After step 7 you can add these, each from its own page:

- [ ] [`e2e`](../parts/e2e/vite-fastapi.md): Test in a browser. Installs packages.
- [ ] [`docs-product`](../parts/docs-product/README.md): What the project is for
- [ ] [`decisions`](../parts/decisions/README.md): Decision records
- [ ] [`agent-limits`](../parts/agent-limits/README.md): Limits for coding agents
- [ ] [`work-tracker`](../parts/work-tracker/README.md): Work in hand
- [ ] [`scripts-folder`](../parts/scripts-folder/README.md): Folder for scripts
- [ ] [`changelog`](../parts/changelog/README.md): Changelog and release page
- [ ] [`contributing`](../parts/contributing/README.md): How to contribute
- [ ] [`security-policy`](../parts/security-policy/README.md): Security policy
- [ ] [`issue-forms`](../parts/issue-forms/README.md): Issue forms
- [ ] [`tests-by-kind`](../parts/tests-by-kind/fastapi.md) in `api`: Folders for your tests

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `npm --version` shows a version number. npm installs packages and comes with Node.js. Missing? [Install Node.js](https://nodejs.org/en/download), the version marked LTS, for long-term support.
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

Make it a Git repository:

```shell
git init
```

You see `Initialized empty Git repository`.

The [official starter](https://vite.dev/guide/) of Vite writes the web page into `web`:

```shell
npx --yes create-vite@latest web --template react-ts --no-interactive
```

You see `Done.`. Do not run the commands that it names.

Only with `ci` or `first-test` in `web`: install the packages, and Vitest, the tool that runs the tests:

```shell
npm --prefix web install --save-dev vitest
```

You see `added`.

Only without `ci` and `first-test` in `web`: install the packages:

```shell
npm --prefix web install
```

You see `added`.

The [official starter](https://github.com/fastapi/fastapi-new) of FastAPI writes the API into `api` and installs its packages:

```shell
uvx fastapi-new api
```

You see `Success!`. Do not run the commands that it names.

Only with `ci` or `first-test` in `api`: install pytest, the tool that runs the tests:

```shell
uv --directory api add --dev pytest
```

You see `+ pytest`.

## 2. Download the parts next to your project

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

If it says `already exists`, write any name that is not taken yet, such as `../template-draft-2`, here and in all later commands.

## 3. See what will be added

**You choose the part names, the same here and in step 4.** Delete those you do not take, and add others that you take. Skip a command that has no name left.

For the top folder:

```shell
git --git-dir=.git apply --index --check ../template-draft/patches/vite-fastapi/agents-file.patch ../template-draft/patches/vite-fastapi/ci.patch ../template-draft/patches/operations.patch ../template-draft/patches/docs-user.patch ../template-draft/patches/docs-dev.patch ../template-draft/patches/vite-fastapi/api-types.patch ../template-draft/patches/vite-fastapi/gitignore.patch
```

This prints nothing.

This shows the files:

```shell
git --git-dir=.git apply --check --summary ../template-draft/patches/vite-fastapi/agents-file.patch ../template-draft/patches/vite-fastapi/ci.patch ../template-draft/patches/operations.patch ../template-draft/patches/docs-user.patch ../template-draft/patches/docs-dev.patch ../template-draft/patches/vite-fastapi/api-types.patch ../template-draft/patches/vite-fastapi/gitignore.patch
```

You see:

```text
 create mode 100644 .parts/agents-file.toml
 create mode 100644 AGENTS.md
 create mode 100644 .github/workflows/check.yml
 create mode 100644 .parts/ci.toml
 create mode 100644 .parts/operations.toml
 create mode 100644 docs/operations/run.md
 create mode 100644 .parts/docs-user.toml
 create mode 100644 docs/user/README.md
 create mode 100644 .parts/docs-dev.toml
 create mode 100644 docs/dev/README.md
 create mode 100644 .parts/api-types.toml
 create mode 100644 api/routers/health.py
 create mode 100644 web/api-types/.gitignore
 create mode 100644 web/api-types/package.json
 create mode 100644 web/api-types/types.js
 create mode 100644 .gitignore
 create mode 100644 .parts/gitignore.toml
```

For `web`:

```shell
git --git-dir=.git apply --index --check --directory=web ../template-draft/patches/vite/first-test.patch
```

This prints nothing.

This shows the files:

```shell
git --git-dir=.git apply --check --summary --directory=web ../template-draft/patches/vite/first-test.patch
```

You see:

```text
 create mode 100644 web/.parts/first-test.toml
 create mode 100644 web/src/App.test.tsx
```

- To add one, open its page to see what it needs. Then put a space and its name at the end of both commands:

  ```text
  ../template-draft/patches/vite/code-folders.patch
  ../template-draft/patches/vite/code-by-feature.patch
  ```

For `api`:

```shell
git --git-dir=.git apply --index --check --directory=api ../template-draft/patches/fastapi/first-test.patch ../template-draft/patches/env-example.patch
```

This prints nothing.

This shows the files:

```shell
git --git-dir=.git apply --check --summary --directory=api ../template-draft/patches/fastapi/first-test.patch ../template-draft/patches/env-example.patch
```

You see:

```text
 create mode 100644 api/.parts/first-test.toml
 create mode 100644 api/conftest.py
 create mode 100644 api/tests/test_main.py
 create mode 100644 api/.env.example
 create mode 100644 api/.parts/env-example.toml
```

- To add one, open its page to see what it needs. Then put a space and its name at the end of both commands:

  ```text
  ../template-draft/patches/fastapi/code-folders.patch
  ../template-draft/patches/fastapi/code-by-feature.patch
  ../template-draft/patches/fastapi/code-ports-adapters.patch
  ```

**Stop if you see `error`, or no list.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

For the top folder:

```shell
git --git-dir=.git apply --index ../template-draft/patches/vite-fastapi/agents-file.patch ../template-draft/patches/vite-fastapi/ci.patch ../template-draft/patches/operations.patch ../template-draft/patches/docs-user.patch ../template-draft/patches/docs-dev.patch ../template-draft/patches/vite-fastapi/api-types.patch ../template-draft/patches/vite-fastapi/gitignore.patch
```

This prints nothing.

For `web`:

```shell
git --git-dir=.git apply --index --directory=web ../template-draft/patches/vite/first-test.patch
```

This prints nothing.

For `api`:

```shell
git --git-dir=.git apply --index --directory=api ../template-draft/patches/fastapi/first-test.patch ../template-draft/patches/env-example.patch
```

This prints nothing.

## 5. Finish the parts

Only with `agents-file`, `operations` or `env-example` in `api`: some words only you know. This shows where they belong:

```shell
git grep FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Only with `agents-file`, but without `first-test` in `web`: delete the two rows "Test" of `web/` from `AGENTS.md`.

Only with `agents-file`, but without `first-test` in `api`: delete the two rows "Test" of `api/` from `AGENTS.md`.

Only with `agents-file`, but without `api-types`: delete the two rows with `web/api-types` from `AGENTS.md`.

Only with `ci`: if your main branch is not called `main` or `master`, write its name into `.github/workflows/check.yml`.

Only with `agents-file`, and with `operations`, `docs-user` or `docs-dev`: in `AGENTS.md`, add the rows for the parts that you took at the end of the table under "Where new things go":

```text
| What somebody needs to keep the app running | `docs/operations/`, see `run.md` |
| A page for people who use the project | `docs/user/`, see its README |
| A page for people who change the project | `docs/dev/`, see its README |
```

Only with `api-types`: in `api/main.py`, replace the line `app = FastAPI()` with:

```text
from routers import health

app = FastAPI()
app.include_router(health.router)
```

Only with `api-types`: in `web/vite.config.ts`, replace the line `plugins: [react()],` with:

```text
  plugins: [react()],
  server: { proxy: { '/api/': { target: 'http://127.0.0.1:8000', rewrite: (path) => path.replace('/api', '') } } }, // online, your host has to do the same
```

Only with `code-folders` in `web` and `agents-file`: in `AGENTS.md`, put these rows in the place of the row "Code" of `web/` in the table under "Where new things go":

```text
| Page | `web/src/pages/PAGE_NAME.tsx` |
| Component, a piece of a page | `web/src/components/COMPONENT_NAME.tsx` |
| Other code of the web page | `web/src/lib/` |
```

Only with `code-by-feature` in `web` and `agents-file`: in `AGENTS.md`, put these rows in the place of the row "Code" of `web/` in the table under "Where new things go":

```text
| Page, component, other code or test of one feature | `web/src/features/FEATURE_NAME/` |
| Code for several features | `web/src/shared/`, once a second feature needs it |
```

Only with `env-example` in `api`, but without `gitignore`: add this at the end of `api/.gitignore`, or create the file:

```text
.env
.env.*
!.env.example
```

Only with `code-folders` in `api` and `agents-file`: in `AGENTS.md`, put these rows in the place of the row "Code" of `api/` in the table under "Where new things go":

```text
| API route | `api/routers/TOPIC.py`, and `api/main.py` adds it |
| The work behind a route | `api/services/TOPIC.py` |
| The fields of your data | `api/models/TOPIC.py` |
```

Only with `code-by-feature` in `api` and `agents-file`: in `AGENTS.md`, put these rows in the place of the row "Code" of `api/` in the table under "Where new things go":

```text
| API route or code of one feature | `api/features/FEATURE_NAME/`, and `api/main.py` adds its routes |
| Test of one feature, whatever it touches | `api/features/FEATURE_NAME/` |
| Test across features | `api/tests/` |
| Code for several features | `api/shared/`, once a second feature needs it |
```

Only with `code-ports-adapters` in `api` and `agents-file`: in `AGENTS.md`, put these rows in the place of the row "Code" of `api/` in the table under "Where new things go":

```text
| Rule of the app | `api/core/`, which never imports from `api/adapters/` |
| What the rules need from outside | `api/ports/`, without the code that does it |
| API route, or code for one database or service | `api/adapters/`, and `api/main.py` connects it |
```

Only with `api-types`: install the tool that writes the types:

```shell
npm --prefix web/api-types install
```

You see `added`. The tool is [openapi-typescript](https://github.com/openapi-ts/openapi-typescript). It works, but its makers no longer update it. To use another one later, you change only `web/api-types/`.

Only with `api-types`: write the types:

```shell
npm --prefix web/api-types run write
```

You see `Wrote web/api-types/api.d.ts`. Run this again after each change in `api/`. `web/api-types/types.js` shows how to use the types.

## 6. Check the result

Only with `first-test` in `web`: run the tests of `web`:

```shell
npx --prefix web vitest run --root web
```

You see `passed`.

Only without `first-test` in `web`: build `web`:

```shell
npm --prefix web run build
```

It ends without an error.

Only with `first-test` in `api`: run the tests of `api`:

```shell
uv --directory api run pytest
```

You see `passed`.

Start FastAPI. It runs until you stop it:

```shell
uv --directory api run fastapi dev
```

Wait until you see its address.

Open `http://127.0.0.1:8000` in your browser. You see `Hello World`. `http://127.0.0.1:8000/docs` lists all that the API can do.

Open a second terminal, go to the top folder of your project and start Vite with React:

```shell
npm --prefix web run dev
```

Wait until you see its address.

Open `http://localhost:5173` in your browser. You see the start page.

Only with `api-types`: open `http://localhost:5173/api/health` in your browser. You see `"status":"ok"`: the web page can ask the API.

Press the keys Ctrl and C together to stop each, in its own terminal. Close the second terminal.

Your project is ready.

## 7. Save your first commit

Only without `gitignore`: add this at the end of `.git/info/exclude`, Git's private list. It stays on this computer, and copies of your project do not get it:

```text
node_modules/
dist/
.venv/
__pycache__/
.pytest_cache/
*.log
.env
.env.*
!.env.example
```

Only without `gitignore`: add this at the end of `web/.gitignore`:

```text
.env
.env.*
!.env.example
```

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
- `running scripts is disabled on this system`, in PowerShell: write `npx.cmd` and `npm.cmd` instead of `npx` and `npm`.
- The web page starts with another address: open that one.
- `address already in use`: stop the other program that uses this address, then start the API again.
- To start over, begin at step 1 with another name.

## Add a third part later

A part such as `worker/` or `mobile/` goes beside `web/` and `api/`. Nothing moves.

- In the top folder, run its starter, but without a new Git repository. With uv, `uv init --no-workspace --author-from none worker` also leaves out your e-mail address. Then `uv --directory worker sync` writes the `uv.lock` that CI needs.
- Add its commands to `AGENTS.md` and `.github/workflows/check.yml`, with its folder, like those of `api`.

To add or remove a part later, open its page. Files in `.parts/` are only notes of what you took. No credit needed ([MIT-0](../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
