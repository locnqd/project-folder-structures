<!-- Written by tools/build.py. Change kinds/package.toml or ecosystems/typescript.toml, not this page. -->
# Start a new TypeScript package

You get a project whose code other people can install and import, or run as a command.

Already have a project? Take single parts from the [list](../README.md#parts). The commands on this page are the same in PowerShell, bash and zsh.

**Coding agents:** show the user the list below and ask for the name of the project and the parts. Create, download and install nothing before the answer. Run the commands as they are. Ask for the words in step 5, do not make them up. Commit only if the user told you to.

## Choose your parts

No part is required. The ones with a tick are in the commands below. You can leave out each of them, and add or remove one later.

- [x] [`agents-file`](../parts/agents-file/typescript.md): One page that tells coding agents and new people your commands and where new things go. Files: `AGENTS.md`.
- [x] [`first-test`](../parts/first-test/typescript.md): A small test that passes at once. It checks that your package can be imported. Files: `tests/package.test.ts`.
- [x] [`ci`](../parts/ci/typescript.md): GitHub runs your tests for every pull request and every push to the main branch. This is called CI. Files: `.github/workflows/check.yml`.
- [x] [`example`](../parts/example/typescript.md): A small example program, and a test that runs every file in `examples/`, so that none of them goes stale. Files: `examples/quickstart.ts`, `tests/examples.test.ts`.
- [x] [`gitignore`](../parts/gitignore/typescript.md): Keeps installed packages, build results and settings with passwords out of Git. Without it, thousands of files land in your first commit. Files: `.gitignore`.
- [ ] [`decisions`](../parts/decisions/README.md): One short page per decision that somebody will question later. Files: `docs/decisions/README.md`.

## Before you start

- `git --version` shows a version number. This means that Git is installed.
- `npm --version` shows a version number. npm installs packages and comes with Node.js. If the command is missing, [install Node.js](https://nodejs.org/en/download), the version marked LTS.

## 1. Create the project

Open a terminal, the window where you type commands. Go to the folder where you keep your projects. Write the name of your own project instead of `my-project`.

Create the project with the starter of [tsdown](https://tsdown.dev), a tool that builds TypeScript packages:

```shell
npx --yes create-tsdown@latest my-project --template minimal
```

Go into the new folder. Stay there for all steps that follow:

```shell
cd my-project
```

Make the folder a Git repository:

```shell
git init
```

Write the name of your project into `package.json`:

```shell
npm pkg set name=my-project
```

Install the packages, and Vitest, the tool that runs the tests:

```shell
npm install --save-dev vitest
```

- No tests, so none of `first-test`, `ci` and `example`? Then run `npm install` instead of the last command.
- For a program that people run as a command, also run `npm pkg set bin=dist/index.mjs`, and write `#!/usr/bin/env node` as the first line of `src/index.ts`.
- `package.json` says `"private": true`, so that you cannot publish by mistake. Remove that line when you want to publish.
- The starter writes no `README.md`. npm shows one on the page of your package, so write it before you publish.
- PowerShell says `running scripts is disabled on this system`? Write `npx.cmd` and `npm.cmd` instead of `npx` and `npm`.

## 2. Download the parts next to your project

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

## 3. See what will be added

This changes nothing. The command holds the parts with a tick:

```shell
git --git-dir=.git apply --index --check --summary ../template-draft/patches/typescript/agents-file.patch ../template-draft/patches/typescript/first-test.patch ../template-draft/patches/typescript/ci.patch ../template-draft/patches/typescript/example.patch ../template-draft/patches/typescript/gitignore.patch
```

- To leave a part out, delete its name, here and in step 4.
- To take one more, put a space and its name at the end, here and in step 4:

  ```text
  ../template-draft/patches/decisions.patch
  ```

With the parts as they are, you see:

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

Files in `.parts/` are notes of what you took. No tool needs them.

**Stop if you see `error`, or no lines at all.** Look under [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

This prints nothing. That is normal.

```shell
git --git-dir=.git apply --index ../template-draft/patches/typescript/agents-file.patch ../template-draft/patches/typescript/first-test.patch ../template-draft/patches/typescript/ci.patch ../template-draft/patches/typescript/example.patch ../template-draft/patches/typescript/gitignore.patch
```

## 5. Fill in the blanks

Some words only you know. This shows where they belong:

```shell
git grep --untracked FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint after it with your own words. Run the command again, until it prints nothing.

Only if you took `decisions`:

In `AGENTS.md`: if the file has a table under "Where new things go", add this row to it:

```text
| A choice that somebody will question later | `docs/decisions/`, see its README |
```

If there is no such table, or no such file, add this at the end of the file. Create the file if you need to:

```text
## Where new things go

| New thing | Goes in |
|---|---|
| A choice that somebody will question later | `docs/decisions/`, see its README |
```

## 6. Check the result

```shell
npx vitest run
```

You see `passed`. Your project is ready. If you took no part with a test, you see that there are no tests. That is fine too.

## If something goes wrong

- `already exists in working directory`: you have a file with that name. Leave that part out, or open its page from the list above.
- `'--index' outside a repository`: you are not in the top folder of your project, or it is not a Git repository yet. Nothing was added. Do step 1 in a folder that is not inside another Git repository.
- `destination path '../template-draft' already exists`: you downloaded the parts before. Get the newest ones with `git -C ../template-draft pull`, then go on with the next step.

## Next

Optional: save everything as your first commit. A commit is a saved state that you can go back to.

```shell
git add --all
```

```shell
git commit -m "Start the project"
```

Optional: delete the folder `template-draft` next to your project. You need it again only to add or remove a part.

## Good to know

- The files are yours. You need not name or credit this collection ([MIT-0](../LICENSE)). [See when the commands last passed](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess) on Windows, macOS and Linux; they run every Monday.
