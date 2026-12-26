<!-- Written by tools/build.py. Change kinds/app.toml or ecosystems/, not this page. -->
# Start a new Next.js app

You get an app that keeps running and that you put online as one part: the web page and what it needs from a server are one program.

Already have a project? Take single parts from the [list](../README.md#parts). The commands are the same in PowerShell, bash and zsh.

**Coding agents:** show the user the list below and ask for the name of the project and the parts. Create, download and install nothing before the answer. Change nothing else in the commands, and skip what is only for other parts. Stop if a command does not show what the page says. Ask for the words that fill the blanks. Commit only if the user told you to.

## Choose your parts

The parts with a tick are in the commands below. No part is required. If you take none, skip steps 2 to 5.

- [x] [`agents-file`](../parts/agents-file/nextjs.md): One page that tells coding agents and new people your commands and where new things go. Files: `AGENTS.md`.
- [x] [`first-test`](../parts/first-test/nextjs.md): A small test that passes at once. It loads your code. Files: `tests/page.test.tsx`, `vitest.config.mts`.
- [x] [`ci`](../parts/ci/nextjs.md): GitHub tests every pull request, a change that somebody proposes, and every push to your main branch. This is called CI. Files: `.github/workflows/check.yml`.
- [x] [`env-example`](../parts/env-example/README.md): `.env.example` lists the settings of your project without their secret values, and Git ignores your own `.env`. Files: `.env.example`.
- [x] [`operations`](../parts/operations/README.md): One page for the person who runs your app: start, stop, read the logs, go back and ask for help. Files: `docs/operations/run.md`.
- [ ] [`e2e`](../parts/e2e/nextjs.md): A test that starts the whole app, opens it in a real browser and looks for errors. This is called an end-to-end test, or e2e. Files: `e2e/start.e2e.ts`, `playwright.config.ts`.
- [ ] [`decisions`](../parts/decisions/README.md): One short page per decision that somebody will question later. Files: `docs/decisions/README.md`.
- [ ] [`changelog`](../parts/changelog/README.md): `CHANGELOG.md` tells your users what changed, and `docs/releasing.md` says how to release. Nothing is published by itself. Files: `CHANGELOG.md`, `docs/releasing.md`.
- [ ] [`contributing`](../parts/contributing/README.md): `CONTRIBUTING.md` tells other people how to set up your project, test it and send a change. Files: `CONTRIBUTING.md`.
- [ ] [`security-policy`](../parts/security-policy/README.md): `SECURITY.md` tells people how to report a security hole in private and what happens next. Files: `SECURITY.md`.
- [ ] [`issue-forms`](../parts/issue-forms/README.md): Two forms on GitHub, one for bugs and one for ideas, that ask for what you need to know. Files: `.github/ISSUE_TEMPLATE/bug.yml`, `.github/ISSUE_TEMPLATE/config.yml`, `.github/ISSUE_TEMPLATE/idea.yml`.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `npm --version` shows a version number. npm installs packages and comes with Node.js. If the command is missing, [install Node.js](https://nodejs.org/en/download). Take the version marked LTS, the one with long-term support.

## 1. Create the project

Open a terminal, the window where you type commands. Go to the folder where you keep your projects. It must not be inside another project or a Git repository, a folder with a history:

```shell
git rev-parse --show-toplevel
```

You see `fatal: not a git repository`. Here, that is good. **Stop if you see the name of a folder,** and go to another folder.

Make a new folder, with the name of your project instead of `my-project`. Use only small letters, digits and `-`.

```shell
mkdir my-project
```

**Stop if you see an error:** the name is taken. Choose another.

Go into it, and stay there:

```shell
cd my-project
```

This prints nothing.

The [official starter](https://nextjs.org/docs/app/api-reference/cli/create-next-app) of Next.js writes the project and installs its packages:

```shell
npx --yes create-next-app@latest . --yes --ts --app --no-src-dir --eslint --tailwind --use-npm --no-agents-md --disable-git
```

You see `Success!`. It also names commands to run next. Do not run those. Go on here.

Make the folder a Git repository:

```shell
git init
```

You see `Initialized empty Git repository`.

Only if you take `first-test` or `ci`: install Vitest, the tool that runs the tests:

```shell
npm install --save-dev vitest @types/node@latest
```

You see `added`.

## 2. Download the parts next to your project

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

If it says `already exists`, write another name, such as `../template-draft-2`, here and in all later commands.

## 3. See what will be added

This changes nothing:

```shell
git --git-dir=.git apply --index --check --summary ../template-draft/patches/nextjs/agents-file.patch ../template-draft/patches/nextjs/first-test.patch ../template-draft/patches/nextjs/ci.patch ../template-draft/patches/env-example.patch ../template-draft/patches/operations.patch
```

You see:

```text
 create mode 100644 .parts/agents-file.toml
 create mode 100644 AGENTS.md
 create mode 100644 .parts/first-test.toml
 create mode 100644 tests/page.test.tsx
 create mode 100644 vitest.config.mts
 create mode 100644 .github/workflows/check.yml
 create mode 100644 .parts/ci.toml
 create mode 100644 .env.example
 create mode 100644 .parts/env-example.toml
 create mode 100644 .parts/operations.toml
 create mode 100644 docs/operations/run.md
```

- To take one more, open its page to see what it needs. Then put a space and its name at the end, here and in step 4:

  ```text
  ../template-draft/patches/nextjs/e2e.patch
  ../template-draft/patches/decisions.patch
  ../template-draft/patches/changelog.patch
  ../template-draft/patches/contributing.patch
  ../template-draft/patches/security-policy.patch
  ../template-draft/patches/issue-forms.patch
  ```
- To leave a part out, delete its name, here and in step 4.

**Stop if you see `error`, or no lines at all.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/nextjs/agents-file.patch ../template-draft/patches/nextjs/first-test.patch ../template-draft/patches/nextjs/ci.patch ../template-draft/patches/env-example.patch ../template-draft/patches/operations.patch
```

This prints nothing.

## 5. Finish the parts

Only if you take `agents-file`, `env-example`, `operations`, `changelog`, `contributing` or `security-policy`: some words only you know. This shows where they belong:

```shell
git grep FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Run the command again, until it prints nothing.

Only if you take `agents-file`, but not `first-test`: delete the two rows "Test" from `AGENTS.md`, until you have tests.

Only if you take `ci`: if your main branch is not called `main` or `master`, write its name into `.github/workflows/check.yml`.

Only if you take `env-example`: add this at the end of `.gitignore`:

```text
.env
!.env.example
```

Only if you take `e2e` and `agents-file`: in `AGENTS.md`, add this row to the table under "Commands":

```text
| Test in a browser | `npx playwright test` |
```

Only if you take `decisions` and `agents-file`: in `AGENTS.md`, add this row to the table under "Where new things go":

```text
| A choice that somebody will question later | `docs/decisions/`, see its README |
```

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

## 6. Check the result

Only if you take `first-test`: run the tests:

```shell
npx vitest run
```

You see `passed`.

Only if you do not take `first-test`: build it:

```shell
npm run build
```

It ends without an error.

Start the app. It runs until you stop it, so this command does not end:

```shell
npm run dev
```

Wait until you see its address.

Open `http://localhost:3000` in your browser. You see the start page.

Press the keys Ctrl and C together to stop the app.

Next.js also writes a block for coding agents into `AGENTS.md`, or makes that file. Keep the block: it comes back at each start. To stop that, write `agentRules: false,` below `/* config options here */` in `next.config.ts`.

Your project is ready.

## 7. Save your first commit

A commit is a state that you can go back to. This lists the files that it will hold:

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
- The app starts with another address than the one on this page: another program uses that address. Open the one that you see.
- To start over, begin at step 1 with another name.

To add or remove a part later, open its page. Files in `.parts/` are notes of what you took. No tool needs them. The files are yours, no credit needed ([MIT-0](../LICENSE)). We run the commands every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
