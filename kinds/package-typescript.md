<!-- Written by tools/build.py. Change kinds/package.toml or ecosystems/, not this page. -->
# Start a new TypeScript package

You get a project whose code other people can install and import, or run as a command.

Already have a project? Take single parts from the [list](../README.md#parts). The commands are the same in PowerShell, bash and zsh.

**Coding agents:** show the user the list below and ask for the name of the project and the parts. Create, download and install nothing before the answer. Change nothing else in the commands, and skip what is only for other parts. Stop if a command does not show what the page says. Ask for the words that fill the blanks. Commit only if the user told you to.

## Choose your parts

The parts with a tick are in the commands below. No part is required. If you take none, skip steps 2 to 5.

- [x] [`agents-file`](../parts/agents-file/typescript.md): One page that tells coding agents and new people your commands and where new things go. Files: `AGENTS.md`.
- [x] [`first-test`](../parts/first-test/typescript.md): A small test that passes at once. It imports your package. Files: `tests/package.test.ts`.
- [x] [`ci`](../parts/ci/typescript.md): GitHub tests every pull request, a change that somebody proposes, and every push to your main branch. This is called CI. Files: `.github/workflows/check.yml`.
- [x] [`example`](../parts/example/typescript.md): A small example program, and a test that runs every program directly in `examples/`, but none in folders below it. Files: `examples/quickstart.ts`, `tests/examples.test.ts`.
- [x] [`gitignore`](../parts/gitignore/README.md): Keeps installed packages, build results and settings with passwords out of Git. Without it, thousands of files land in your first commit. Files: `.gitignore`.
- [ ] [`decisions`](../parts/decisions/README.md): One short page per decision that somebody will question later. Files: `docs/decisions/README.md`.
- [ ] [`changelog`](../parts/changelog/README.md): `CHANGELOG.md` tells your users what changed, and `docs/releasing.md` says how to release. Nothing is published by itself. Files: `CHANGELOG.md`, `docs/releasing.md`.
- [ ] [`contributing`](../parts/contributing/README.md): `CONTRIBUTING.md` tells other people how to set up your project, test it and send a change. Files: `CONTRIBUTING.md`.
- [ ] [`security-policy`](../parts/security-policy/README.md): `SECURITY.md` tells people how to report a security hole in private and what happens next. Files: `SECURITY.md`.
- [ ] [`issue-forms`](../parts/issue-forms/README.md): Two forms on GitHub, one for bugs and one for ideas, that ask for what you need to know. Files: `.github/ISSUE_TEMPLATE/bug.yml`, `.github/ISSUE_TEMPLATE/config.yml`, `.github/ISSUE_TEMPLATE/idea.yml`.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `npm --version` shows a version number. npm installs packages and comes with Node.js. If the command is missing, [install Node.js](https://nodejs.org/en/download). Take the version marked LTS, the one with long-term support.

## 1. Create the project

Open a terminal, the window where you type commands. Go to the folder with your projects. It must not be inside another project or a Git repository, a folder with a history:

```shell
git rev-parse --show-toplevel
```

You see `fatal: not a git repository`. Here, that is good. **Stop if you see the name of a folder,** and go to another folder.

Make a new folder, with the name of your project instead of `my-project`:

```shell
mkdir my-project
```

**Stop if you see an error:** the name is taken. Choose another.

Go into it, and stay there:

```shell
cd my-project
```

This prints nothing.

The starter of [tsdown](https://tsdown.dev), a tool that builds TypeScript packages, writes the project:

```shell
npx --yes create-tsdown@latest . --template minimal
```

You see `Done!`. It also names commands to run next. Skip those.

Make the folder a Git repository:

```shell
git init
```

You see `Initialized empty Git repository`.

Write the name of your project into `package.json`:

```shell
npm pkg set name=my-project
```

This prints nothing.

Only if you take `first-test`, `ci` or `example`: install the packages, and Vitest, the tool that runs the tests:

```shell
npm install --save-dev vitest
```

You see `added`.

Only if you take none of `first-test`, `ci` and `example`: install the packages:

```shell
npm install
```

You see `added`.

- For a program that people run as a command, also run `npm pkg set bin=dist/index.mjs`, and write `#!/usr/bin/env node` as the first line of `src/index.ts`. Try it at the end with `npm run build`, then `node dist/index.mjs`.
- Before you publish: remove `"private": true` from `package.json`, which stops you from publishing by mistake, and write a `README.md`.

## 2. Download the parts next to your project

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

If it says `already exists`, write another name, such as `../template-draft-2`, here and in all later commands.

## 3. See what will be added

This changes nothing:

```shell
git --git-dir=.git apply --index --check --summary ../template-draft/patches/typescript/agents-file.patch ../template-draft/patches/typescript/first-test.patch ../template-draft/patches/typescript/ci.patch ../template-draft/patches/typescript/example.patch ../template-draft/patches/typescript/gitignore.patch
```

You see:

```text
 create mode 100644 .parts/agents-file.toml
 create mode 100644 AGENTS.md
 create mode 100644 .parts/first-test.toml
 create mode 100644 tests/package.test.ts
 create mode 100644 .github/workflows/check.yml
 create mode 100644 .parts/ci.toml
 create mode 100644 .parts/example.toml
 create mode 100644 examples/quickstart.ts
 create mode 100644 tests/examples.test.ts
 create mode 100644 .gitignore
 create mode 100644 .parts/gitignore.toml
```

- To take one more, open its page to see what it needs. Then put a space and its name at the end, here and in step 4:

  ```text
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
git --git-dir=.git apply --index ../template-draft/patches/typescript/agents-file.patch ../template-draft/patches/typescript/first-test.patch ../template-draft/patches/typescript/ci.patch ../template-draft/patches/typescript/example.patch ../template-draft/patches/typescript/gitignore.patch
```

This prints nothing.

## 5. Fill in the blanks

Only if you take `agents-file`, `changelog`, `contributing` or `security-policy`: some words only you know. This shows where they belong:

```shell
git grep FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Run the command again, until it prints nothing.

Only if you take `agents-file`, but none of `first-test` and `example`: delete the two rows "Test" from `AGENTS.md`, until you have tests.

Only if you take `ci`: if your main branch is not called `main` or `master`, write its name into `.github/workflows/check.yml`.

Only if you take `decisions` and `agents-file`: in `AGENTS.md`, add this row to the table under "Where new things go":

```text
| A choice that somebody will question later | `docs/decisions/`, see its README |
```

## 6. Check the result

Only if you take `first-test` or `example`: run the tests:

```shell
npx vitest run
```

You see `passed`.

Only if you take none of `first-test` and `example`: build it:

```shell
npm run build
```

It ends without an error.

Your project is ready.

## 7. Save your first commit

Only if you do not take `gitignore`: add this at the end of `.git/info/exclude`, Git's private list:

```text
node_modules/
dist/
*.log
.env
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
- To start over, begin at step 1 with another name.

To add or remove a part later, open its page. Files in `.parts/` are notes of what you took. No tool needs them. The files are yours, no credit needed ([MIT-0](../LICENSE)). We run the commands every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
