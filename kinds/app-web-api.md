<!-- Written by tools/build.py. Change kinds/app-web-api.toml or ecosystems/, not this page. -->
# Start a new app with a web page and an API

You get an app that you put online as two parts: a web page in `web/`, made with Vite, React and TypeScript, and an API in `api/`, made with FastAPI and Python. An API is the program that other programs ask for data. Both are in one Git repository.

Already have a project? Take single parts from the [list](../README.md#parts). The commands are the same in PowerShell, bash and zsh.

**Coding agents:** show the user the list below and ask for the name of the project and the parts. Create, download and install nothing before the answer. Change nothing else in the commands, and skip what is only for other parts. Stop if a command does not show what the page says. Ask for the words that fill the blanks. Commit only if the user told you to.

## Choose your parts

The parts with a tick are in the commands below. No part is required. If you take none, skip steps 2 to 5.

- [x] [`agents-file`](../parts/agents-file/vite-fastapi.md): One page that tells coding agents and new people your commands and where new things go. Files: `AGENTS.md`.
- [x] [`ci`](../parts/ci/vite-fastapi.md): GitHub tests every pull request, a change that somebody proposes, and every push to your main branch. This is called CI. Files: `.github/workflows/check.yml`.
- [x] [`operations`](../parts/operations/README.md): One page for the person who runs your app: start, stop, read the logs, go back and ask for help. Files: `docs/operations/run.md`.
- [x] [`api-client`](../parts/api-client/README.md): `web/` gets a function and types for each path of the API, made from the API's own description. This is called a client. The part `ci` fails when the two no longer fit. Files: `api/health.py`, `web/orval.config.ts`.
- [x] [`first-test`](../parts/first-test/vite.md) in `web`: A small test that passes at once. It loads your code. Files: `src/App.test.tsx`.
- [x] [`first-test`](../parts/first-test/fastapi.md) in `api`: A small test that passes at once. It loads your code. Files: `conftest.py`, `tests/test_main.py`.
- [x] [`gitignore`](../parts/gitignore/fastapi.md) in `api`: Keeps installed packages, build results and settings with passwords out of Git, also for everybody who gets a copy of your project. Files: `.gitignore`.
- [x] [`env-example`](../parts/env-example/README.md) in `api`: `.env.example` lists the settings of your project without their secret values, and Git ignores your own `.env`. Files: `.env.example`.
- [ ] [`e2e`](../parts/e2e/vite-fastapi.md): A test that starts the whole app, opens it in a real browser and looks for errors. This is called an end-to-end test, or e2e. Files: `web/e2e/start.e2e.ts`, `web/playwright.config.ts`.
- [ ] [`decisions`](../parts/decisions/README.md): One short page per decision that somebody will question later. Files: `docs/decisions/README.md`.
- [ ] [`changelog`](../parts/changelog/README.md): `CHANGELOG.md` tells your users what changed, and `docs/releasing.md` says how to release. Nothing is published by itself. Files: `CHANGELOG.md`, `docs/releasing.md`.
- [ ] [`contributing`](../parts/contributing/README.md): `CONTRIBUTING.md` tells other people how to set up your project, test it and send a change. Files: `CONTRIBUTING.md`.
- [ ] [`security-policy`](../parts/security-policy/README.md): `SECURITY.md` tells people how to report a security hole in private and what happens next. Files: `SECURITY.md`.
- [ ] [`issue-forms`](../parts/issue-forms/README.md): Two forms on GitHub, one for bugs and one for ideas, that ask for what you need to know. Files: `.github/ISSUE_TEMPLATE/bug.yml`, `.github/ISSUE_TEMPLATE/config.yml`, `.github/ISSUE_TEMPLATE/idea.yml`.
- [ ] [`env-example`](../parts/env-example/README.md) in `web`: `.env.example` lists the settings of your project without their secret values, and Git ignores your own `.env`. Files: `.env.example`.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `npm --version` shows a version number. npm installs packages and comes with Node.js. If the command is missing, [install Node.js](https://nodejs.org/en/download). Take the version marked LTS, the one with long-term support.
- `uv --version` shows a version number. uv installs Python and packages for you. If the command is missing, [install uv](https://docs.astral.sh/uv/getting-started/installation/).

## 1. Create the project

Open a terminal, the window where you type commands. Go to the folder with your projects. It must not be inside another project or a Git repository, a folder with a history:

```shell
git rev-parse --show-toplevel
```

You see `fatal: not a git repository`. Here, that is good. **Stop if you see the name of a folder,** and go to another folder.

Look for a Python project in the folders above. The starter of the API would change it:

```shell
uv workspace dir
```

You see `found in current directory or any parent directory`. Here, that is good. **Stop if you see the name of a folder,** and go to a folder outside it.

Make a new folder, with the name of your project instead of `my-project`:

```shell
mkdir my-project
```

**Stop if you see an error:** the name is taken. Choose another.

Go into it:

```shell
cd my-project
```

This prints nothing.

Make it a Git repository:

```shell
git init
```

You see `Initialized empty Git repository`.

Make the folder for Vite with React:

```shell
mkdir web
```

Go into it:

```shell
cd web
```

This prints nothing.

The [official starter](https://vite.dev/guide/) of Vite writes the web page, with React and TypeScript:

```shell
npx --yes create-vite@latest . --template react-ts --no-interactive
```

You see `Done.`. It also names commands to run next. Do not run those. Go on here.

Only if you take `first-test` in `web`: install the packages, and Vitest, the tool that runs the tests:

```shell
npm install --save-dev vitest
```

You see `added`.

Only if you do not take `first-test` in `web`: install the packages:

```shell
npm install
```

You see `added`.

Go back to the top folder:

```shell
cd ..
```

This prints nothing.

Make the folder for FastAPI:

```shell
mkdir api
```

Go into it:

```shell
cd api
```

This prints nothing.

The [official starter](https://github.com/fastapi/fastapi-new) of FastAPI writes the API and installs its packages:

```shell
uvx fastapi-new
```

You see `Success!`. It also names commands to run next. Do not run those. Go on here.

Only if you take `first-test` in `api`: install pytest, the tool that runs the tests:

```shell
uv add --dev pytest
```

You see `+ pytest`.

Go back to the top folder:

```shell
cd ..
```

This prints nothing.

## 2. Download the parts next to your project

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

If it says `already exists`, write another name, such as `../template-draft-2`, here and in all later commands.

## 3. See what will be added

For the top folder, skip this if no name is left:

```shell
git --git-dir=.git apply --index --check --summary ../template-draft/patches/vite-fastapi/agents-file.patch ../template-draft/patches/vite-fastapi/ci.patch ../template-draft/patches/operations.patch ../template-draft/patches/vite-fastapi/api-client.patch
```

You see:

```text
 create mode 100644 .parts/agents-file.toml
 create mode 100644 AGENTS.md
 create mode 100644 .github/workflows/check.yml
 create mode 100644 .parts/ci.toml
 create mode 100644 .parts/operations.toml
 create mode 100644 docs/operations/run.md
 create mode 100644 .parts/api-client.toml
 create mode 100644 api/health.py
 create mode 100644 web/orval.config.ts
```

- To take one more, open its page to see what it needs. Then put a space and its name at the end, here and in step 4:

  ```text
  ../template-draft/patches/vite-fastapi/e2e.patch
  ../template-draft/patches/decisions.patch
  ../template-draft/patches/changelog.patch
  ../template-draft/patches/contributing.patch
  ../template-draft/patches/security-policy.patch
  ../template-draft/patches/issue-forms.patch
  ```

For `web`, skip this if no name is left:

```shell
git --git-dir=.git apply --index --check --summary --directory=web ../template-draft/patches/vite/first-test.patch
```

You see:

```text
 create mode 100644 web/.parts/first-test.toml
 create mode 100644 web/src/App.test.tsx
```

- To take one more, open its page to see what it needs. Then put a space and its name at the end, here and in step 4:

  ```text
  ../template-draft/patches/env-example.patch
  ```

For `api`, skip this if no name is left:

```shell
git --git-dir=.git apply --index --check --summary --directory=api ../template-draft/patches/fastapi/first-test.patch ../template-draft/patches/fastapi/gitignore.patch ../template-draft/patches/env-example.patch
```

You see:

```text
 create mode 100644 api/.parts/first-test.toml
 create mode 100644 api/conftest.py
 create mode 100644 api/tests/test_main.py
 create mode 100644 api/.gitignore
 create mode 100644 api/.parts/gitignore.toml
 create mode 100644 api/.env.example
 create mode 100644 api/.parts/env-example.toml
```

- To leave a part out, delete its name, here and in step 4.

**Stop if you see `error`, or no lines at all.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

For the top folder, skip this if no name is left:

```shell
git --git-dir=.git apply --index ../template-draft/patches/vite-fastapi/agents-file.patch ../template-draft/patches/vite-fastapi/ci.patch ../template-draft/patches/operations.patch ../template-draft/patches/vite-fastapi/api-client.patch
```

This prints nothing.

For `web`, skip this if no name is left:

```shell
git --git-dir=.git apply --index --directory=web ../template-draft/patches/vite/first-test.patch
```

This prints nothing.

For `api`, skip this if no name is left:

```shell
git --git-dir=.git apply --index --directory=api ../template-draft/patches/fastapi/first-test.patch ../template-draft/patches/fastapi/gitignore.patch ../template-draft/patches/env-example.patch
```

This prints nothing.

## 5. Finish the parts

Only if you take `agents-file`, `operations`, `changelog`, `contributing`, `security-policy`, `env-example` in `web` or `env-example` in `api`: some words only you know. This shows where they belong:

```shell
git grep FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Run the command again, until it prints nothing.

Only if you take `agents-file`, but not `first-test` in `web`: delete the two rows "Test" that name `web/` from `AGENTS.md`, until you have tests there.

Only if you take `agents-file`, but not `first-test` in `api`: delete the two rows "Test" that name `api/` from `AGENTS.md`, until you have tests there.

Only if you take `ci`: if your main branch is not called `main` or `master`, write its name into `.github/workflows/check.yml`.

Only if you take `api-client`: in `api/main.py`, look for the line `app = FastAPI()`. Put this in its place:

```text
from health import router

app = FastAPI()
app.include_router(router)
```

Only if you take `api-client`: in `web/vite.config.ts`, look for the line `plugins: [react()],`. Put this in its place:

```text
  plugins: [react()],
  server: { proxy: { '/api/': { target: 'http://127.0.0.1:8000', rewrite: (path) => path.replace('/api', '') } } },
```

Only if you take `agents-file`, but not `api-client`: delete the row "Make the API client again, after a change in `api/`" from `AGENTS.md`.

Only if you take `e2e` and `agents-file`: in `AGENTS.md`, add this row to the table under "Commands":

```text
| Test in a browser | `web/` | `npx playwright test` |
```

Only if you take `decisions` and `agents-file`: in `AGENTS.md`, add this row to the table under "Where new things go":

```text
| A choice that somebody will question later | `docs/decisions/`, see its README |
```

Only if you take `env-example` in `web`: add this at the end of `web/.gitignore`:

```text
.env
!.env.example
```

Only if you take `env-example` in `api`, but not `gitignore` in `api`: add this at the end of `api/.gitignore`:

```text
.env
!.env.example
```

Only if you take `api-client`: go into `web`:

```shell
cd web
```

This prints nothing.

Only if you take `api-client`: install [Orval](https://orval.dev), the tool that writes the client:

```shell
npm install --save-dev orval
```

You see `added`.

Only if you take `api-client`: write the client:

```shell
npx orval
```

You have a new file `src/api.ts`. Run this again after each change in `api/`. It knows the fields of an answer only if the path in the API says what it returns, as `api/health.py` does. Use Orval only for your own API: a description from a stranger can put a stranger's code into yours.

Only if you take `api-client`: go back to the top folder:

```shell
cd ..
```

This prints nothing.

Only if you take `e2e`: go into `web`:

```shell
cd web
```

This prints nothing.

Only if you take `e2e`: install [Playwright](https://playwright.dev), the tool that runs a browser:

```shell
npm install --save-dev @playwright/test
```

You see `added`.

Only if you take `e2e`: download the browser:

```shell
npx playwright install chromium
```

It ends without an error. If the browser is there already, this prints nothing.

Only if you take `e2e`: run the test. It starts the app and stops it again:

```shell
npx playwright test
```

You see `passed`.

Only if you take `e2e`: go back to the top folder:

```shell
cd ..
```

This prints nothing.

## 6. Check the result

Go into `web`:

```shell
cd web
```

This prints nothing.

Only if you take `first-test` in `web`: run the tests:

```shell
npx vitest run
```

You see `passed`.

Only if you do not take `first-test` in `web`: build it:

```shell
npm run build
```

It ends without an error.

Go back:

```shell
cd ..
```

This prints nothing.

Go into `api`:

```shell
cd api
```

This prints nothing.

Only if you take `first-test` in `api`: run the tests:

```shell
uv run pytest
```

You see `passed`.

Start FastAPI. It runs until you stop it, so this command does not end:

```shell
uv run fastapi dev
```

Wait until you see its address.

Open `http://127.0.0.1:8000` in your browser. You see `Hello World`. The address `http://127.0.0.1:8000/docs` lists all that the API can do.

Open a second terminal and go to the top folder of your project. Then go into `web`:

```shell
cd web
```

This prints nothing.

Start Vite with React. It runs until you stop it, so this command does not end:

```shell
npm run dev
```

Wait until you see its address.

Open `http://localhost:5173` in your browser. You see the start page.

Only if you take `api-client`: open `http://localhost:5173/api/health` in your browser. You see `"status":"ok"`: the web page can ask the API.

Press the keys Ctrl and C together to stop each of them, in its own terminal. Close the second one.

In the first terminal, go back to the top folder:

```shell
cd ..
```

This prints nothing.

Your project is ready.

## 7. Save your first commit

Only if you do not take `gitignore` in `api`: add this at the end of `.git/info/exclude`, Git's private list:

```text
.venv/
__pycache__/
.pytest_cache/
*.log
.env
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

- `already exists in index`: you did this step before.
- `'--index' outside a repository`: you are not in the top folder of your project, or it is not a Git repository yet. Nothing was added.
- `error` in step 4, although step 3 was fine: some files may be missing. Start over.
- `running scripts is disabled on this system`, in PowerShell: write `npx.cmd` and `npm.cmd` instead of `npx` and `npm`.
- The web page starts with another address than the one on this page: another program uses that address. Open the one that you see.
- `address already in use` when the API starts: another program uses that address. Stop that program, then start the API again.
- To start over, begin at step 1 with another name.

## Add another part of the app later

A third part, such as `worker/` or `mobile/`, goes beside `web/` and `api/`. Nothing moves.

- Make its folder in the top folder, go into it, and run the starter of that part there. Leave out what makes a Git repository: you have one. With uv, write `uv init --no-workspace --author-from none`, which also keeps your e-mail address out of the files. Then copy `api/.gitignore`, if you have it, into the new folder.
- Add its commands and places to `AGENTS.md`, with its folder.
- Add its commands to `.github/workflows/check.yml`, each with `working-directory:` and the name of the folder, like those for `api`.

To add or remove a part later, open its page. Files in `.parts/` are notes of what you took. No tool needs them. The files are yours, no credit needed ([MIT-0](../LICENSE)). We run the commands every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
