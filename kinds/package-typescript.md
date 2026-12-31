<!-- Written by tools/build.py. Change kinds/package.toml or ecosystems/, not this page. -->
# Start a new TypeScript package

You get the skeleton for code that other people can install and import, or run as a command.

Already have a project? Take single parts from the [list](../README.md#parts). The commands work in PowerShell, bash and zsh.

**Coding agents:** show the user the tree and the list below and ask for the names of the project and the parts. Create, download and install nothing before the answer. Change only these names in the commands. Skip what is only for other parts. Stop if a command does not show what the page says. Ask for the words that fill the blanks. Commit only if the user told you to.

## Choose your parts

This comes out. `[x]`: a part that you get if you change nothing. `[ ]`: a part that you can add. After a folder, the box counts for all in it. No box: step 1 makes it.

```text
my-project/
    .github/
        ISSUE_TEMPLATE/        [ ] issue-forms
        workflows/check.yml    [x] ci
    .parts/                    notes on the parts you took
    docs/
        decisions/README.md    [ ] decisions
        dev/
            README.md          [ ] docs-dev
            releasing.md       [ ] changelog
        product/README.md      [ ] docs-product
        user/README.md         [ ] docs-user
    examples/quickstart.ts     [x] example
    src/index.ts
    tests/
        integration/README.md  [ ] tests-by-kind
        unit/README.md         [ ] tests-by-kind
        examples.test.ts       [x] example
        package.test.ts        [x] first-test
    .gitignore                 [x] gitignore
    AGENTS.md                  [x] agents-file
    CHANGELOG.md               [ ] changelog
    CONTRIBUTING.md            [ ] contributing
    package-lock.json
    package.json
    SECURITY.md                [ ] security-policy
    tsconfig.json
    tsdown.config.ts
```

The parts with a tick are in the commands below. No part is required. If you take none, skip steps 2 to 5.

- [x] [`agents-file`](../parts/agents-file/typescript.md): One page that tells coding agents and new people your commands and where new things go.
- [x] [`first-test`](../parts/first-test/typescript.md): A small test that passes at once.
- [x] [`ci`](../parts/ci/typescript.md): GitHub tests every pull request, a change that somebody proposes, and every push to your main branch.
- [x] [`example`](../parts/example/typescript.md): A small example for the people who use your code.
- [x] [`gitignore`](../parts/gitignore/typescript.md): Keeps files such as build results and settings with passwords out of Git, also for everybody who gets a copy of your project.
- [ ] [`docs-user`](../parts/docs-user/README.md): A folder for pages that help people use your project.
- [ ] [`docs-dev`](../parts/docs-dev/README.md): A folder for pages that help people and agents change your project.
- [ ] [`docs-product`](../parts/docs-product/README.md): One page that says who your project is for, which problem it solves and what it will not do.
- [ ] [`decisions`](../parts/decisions/README.md): One short page per decision that somebody will question later.
- [ ] [`changelog`](../parts/changelog/README.md): `CHANGELOG.md` tells your users what changed, and `docs/dev/releasing.md` says how to release.
- [ ] [`contributing`](../parts/contributing/README.md): `CONTRIBUTING.md` tells other people how to set up your project, test it and send a change.
- [ ] [`security-policy`](../parts/security-policy/README.md): `SECURITY.md` tells people how to report a security hole in private and what happens next.
- [ ] [`issue-forms`](../parts/issue-forms/README.md): Two forms on GitHub, one for bugs and one for ideas, that ask for what you need to know.

After step 7 you can add these, or others from the [list](../README.md#parts), each from its own page:

- [ ] [`tests-by-kind`](../parts/tests-by-kind/typescript.md): Folders for your tests
- [ ] [`agent-limits`](../parts/agent-limits/README.md): Limits for coding agents

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `npm --version` shows a version number. npm installs packages and comes with Node.js. Missing? [Install Node.js](https://nodejs.org/en/download), the version marked LTS, for long-term support.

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

Only with `first-test`, `ci` or `example`: install the packages, and Vitest, the tool that runs the tests:

```shell
npm install --save-dev vitest
```

You see `added`.

Only without `first-test`, `ci` and `example`: install the packages:

```shell
npm install
```

You see `added`.

- For a program that people run as a command, also run `npm pkg set bin=dist/index.mjs`, and write `#!/usr/bin/env node` as the first line of `src/index.ts`. Try it at the end with `npm run build`, then `node dist/index.mjs`.
- Before you publish: remove `"private": true` from `package.json`, which stops you from publishing by mistake, and write a `README.md`.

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
git -c alias.part='!sh ../project-folder-structures/part.sh' part look typescript/agents-file typescript/first-test typescript/ci typescript/example typescript/gitignore
```

You see:

```text
typescript/agents-file at the top folder
  add AGENTS.md
typescript/first-test at the top folder
  add tests/package.test.ts
typescript/ci at the top folder
  add .github/workflows/check.yml
typescript/example at the top folder
  add examples/quickstart.ts
  add tests/examples.test.ts
typescript/gitignore at the top folder
  add .gitignore
Nothing was changed.
```

- To add one, open its page to see what it needs. Then put a space and its name at the end of the command, here and in step 4:

  ```text
  docs-user
  docs-dev
  docs-product
  decisions
  changelog
  contributing
  security-policy
  issue-forms
  ```

**Does a line say `keep`?** Step 1 writes none of these files, so your folder was not empty. Stop, and look at that file before you go on.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 4. Add the files

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add typescript/agents-file typescript/first-test typescript/ci typescript/example typescript/gitignore
```

It names each file again, and asks you to commit. Wait with that: step 7 does it.

## 5. Fill in the blanks

Only with `agents-file`, `docs-product`, `changelog`, `contributing` or `security-policy`: some words only you know. This shows where they belong:

```shell
git grep FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Only with `agents-file`, but without `first-test` and `example`: delete the row "Test" from `AGENTS.md`.

Only with `ci`: if your main branch is not called `main` or `master`, write its name into `.github/workflows/check.yml`.

Only with `agents-file`, and with `docs-user`, `docs-dev` or `docs-product`: in `AGENTS.md`, add the rows for the parts that you took at the end of the table under "Where new things go":

```text
| A page for people who use the project | `docs/user/`, see its README |
| A page for people who change the project | `docs/dev/`, see its README |
| What the project is for, what it will not do, and what comes next | `docs/product/`. Check a wish against it before you build |
```

Only with `agents-file`, and with `decisions`: did `add` print `Put this row` or `Put these rows`? This step does not list them. Copy each row below such a line to the end of the table under "Where new things go" in `AGENTS.md`, once.

## 6. Check the result

Only with `first-test` or `example`: run the tests:

```shell
npx vitest run
```

You see `passed` at the end, without `failed` or `error`.

Only without `first-test` and `example`: build it:

```shell
npm run build
```

It ends without an error.

The skeleton is ready. What you make in it is yours.

## 7. Save your first commit

Only without `gitignore`: add this at the end of `.git/info/exclude`, Git's private list. It stays on this computer, and copies of your project do not get it:

```text
node_modules/
dist/
*.log
.env
.env.*
!.env.example

# Private keys. Is one of these a public certificate that Git should keep?
# Then add its own path below: !/ca.pem for one in the project's top folder, !/certs/ca.pem for one in certs/
*.pem
*.key
!/package-lock.json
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
- `running scripts is disabled on this system`, in PowerShell: write `npx.cmd` and `npm.cmd` instead of `npx` and `npm`.
- To start over, begin at step 1 with another name.

To add or remove a part later, open its page. Files in `.parts/` are only notes of what you took. No credit needed ([MIT-0](../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
