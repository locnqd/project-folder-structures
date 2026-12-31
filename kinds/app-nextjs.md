<!-- Written by tools/build.py. Change kinds/app.toml or ecosystems/, not this page. -->
# Start a new Next.js app

You get the skeleton for an app that keeps running and that you put online as one part: the web page and what it needs from a server are one program.

Already have a project? Take single parts from the [list](../README.md#parts). The commands work in PowerShell, bash and zsh.

**Coding agents:** show the user the tree and the list below and ask for the names of the project and the parts. Create, download and install nothing before the answer. Change only these names in the commands. Skip what is only for other parts. Stop if a command does not show what the page says. Ask for the words that fill the blanks. Commit only if the user told you to.

## Choose your parts

This comes out. `[x]`: a part that you get if you change nothing. `[ ]`: a part that you can add. After a folder, the box counts for all in it. No box: step 1 makes it. `...`: more files.

```text
my-project/
    .github/
        ISSUE_TEMPLATE/        [ ] issue-forms
        workflows/check.yml    [x] ci
    .parts/                    notes on the parts you took
    app/
        api/README.md          [ ] code-folders
        layout.tsx
        page.tsx
        ...
    components/README.md       [ ] code-folders
    docs/
        decisions/README.md    [ ] decisions
        dev/
            README.md          [x] docs-dev
            releasing.md       [ ] changelog
        operations/run.md      [x] operations
        product/README.md      [ ] docs-product
        user/README.md         [x] docs-user
    e2e/start.e2e.ts           [ ] e2e
    lib/README.md              [ ] code-folders
    public/
    tests/
        integration/README.md  [ ] tests-by-kind
        unit/README.md         [ ] tests-by-kind
        page.test.tsx          [x] first-test
    .env.example               [x] env-example
    .gitignore                 changed by [x] env-example
    AGENTS.md                  [x] agents-file
    CHANGELOG.md               [ ] changelog
    CONTRIBUTING.md            [ ] contributing
    package.json
    playwright.config.ts       [ ] e2e
    SECURITY.md                [ ] security-policy
    vitest.config.mts          [x] first-test
    ...
```

The parts with a tick are in the commands below. No part is required. If you take none, skip steps 2 to 5.

- [x] [`agents-file`](../parts/agents-file/nextjs.md): One page that tells coding agents and new people your commands and where new things go.
- [x] [`first-test`](../parts/first-test/nextjs.md): A small test that passes at once.
- [x] [`ci`](../parts/ci/nextjs.md): GitHub tests every pull request, a change that somebody proposes, and every push to your main branch.
- [x] [`env-example`](../parts/env-example/README.md): `.env.example` lists the settings of your project without their secret values, and Git ignores your own `.env`.
- [x] [`operations`](../parts/operations/README.md): One page for the person who runs your app: start, stop, read the logs, go back and ask for help.
- [x] [`docs-user`](../parts/docs-user/README.md): A folder for pages that help people use your project.
- [x] [`docs-dev`](../parts/docs-dev/README.md): A folder for pages that help people and agents change your project.

**Ways to arrange your code. Take one of them, or none:** each adds folders with a short `README.md`, and no code. The tree shows `code-folders`. The other comes in its place.

- [ ] [`code-folders`](../parts/code-folders/nextjs.md): for a small app, or one that follows the examples of its framework.
- [ ] [`code-by-feature`](../parts/code-by-feature/nextjs.md): for an app where most changes stay inside one feature, such as billing or login.

After step 7 you can add these, or others from the [list](../README.md#parts), each from its own page:

- [ ] [`tests-by-kind`](../parts/tests-by-kind/nextjs.md): Folders for your tests
- [ ] [`e2e`](../parts/e2e/nextjs.md): Test in a browser. Installs packages.
- [ ] [`docs-product`](../parts/docs-product/README.md): What the project is for
- [ ] [`decisions`](../parts/decisions/README.md): Decision records
- [ ] [`agent-limits`](../parts/agent-limits/README.md): Limits for coding agents
- [ ] [`changelog`](../parts/changelog/README.md): Changelog and release page
- [ ] [`contributing`](../parts/contributing/README.md): How to contribute
- [ ] [`security-policy`](../parts/security-policy/README.md): Security policy
- [ ] [`issue-forms`](../parts/issue-forms/README.md): Issue forms

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `npm --version` shows a version number. npm installs packages and comes with Node.js. Missing? [Install Node.js](https://nodejs.org/en/download), the version marked LTS, for long-term support.

## 1. Create the project

Open a terminal, the window where you type commands. Go to the folder with your projects. It must not be inside another project or a Git repository, a folder with a history:

```shell
git rev-parse --show-toplevel
```

Go on if you see `fatal: not a git repository`. Stop if you see the name of a folder, and go to another one.

Make a new folder, with the name of your project instead of `my-project`. Use only small letters, digits and `-`.

```shell
mkdir my-project
```

**Stop if you see an error:** the name is taken. Choose another.

Go into it, and stay there:

```shell
cd my-project
```

The [official starter](https://nextjs.org/docs/app/api-reference/cli/create-next-app) of Next.js writes the project and installs its packages:

```shell
npx --yes create-next-app@latest . --yes --ts --app --no-src-dir --eslint --tailwind --use-npm --no-agents-md --disable-git
```

You see `Success!`. Do not run the commands that it names.

Make the folder a Git repository:

```shell
git init
```

You see `Initialized empty Git repository`.

Only with `first-test` or `ci`: install Vitest, the tool that runs the tests:

```shell
npm install --save-dev vitest @types/node@latest
```

You see `added`.

## 2. Download the parts next to your project

```shell
git clone https://github.com/locnqd/project-folder-structures ../project-folder-structures
```

If it says `already exists`, write any name that is not taken yet, such as `../project-folder-structures-2`, here and in all later commands.

The commands below run the script [`part.sh`](../part.sh) from that folder. It uses Git and the tools that come with Git. You can read it first. On Windows, one of them can take half a minute.

## 3. See what will be added

**You choose the part names, the same here and in step 4.** Delete those you do not take, and add others that you take.

This changes nothing:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look nextjs/agents-file nextjs/first-test nextjs/ci env-example operations docs-user docs-dev
```

You see:

```text
nextjs/agents-file at the top folder
  add AGENTS.md
nextjs/first-test at the top folder
  add tests/page.test.tsx
  add vitest.config.mts
nextjs/ci at the top folder
  add .github/workflows/check.yml
env-example at the top folder
  add .env.example
  your .gitignore ignores .env.example: Git holds it all the same, but would not take up a new file like it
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
  nextjs/code-folders
  nextjs/code-by-feature
  ```

**Does a line say `keep`?** Step 1 writes none of these files, so your folder was not empty. Stop, and look at that file before you go on.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 4. Add the files

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add nextjs/agents-file nextjs/first-test nextjs/ci env-example operations docs-user docs-dev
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

Only with `env-example`: add this at the end of `.gitignore`:

```text
!.env.example
```

Only with `agents-file`, and with `operations`, `docs-user` or `docs-dev`: in `AGENTS.md`, add the rows for the parts that you took at the end of the table under "Where new things go":

```text
| What somebody needs to keep the app running | `docs/operations/`, see `run.md` |
| A page for people who use the project | `docs/user/`, see its README |
| A page for people who change the project | `docs/dev/`, see its README |
```

Only with `code-folders` and `agents-file`: in `AGENTS.md`, put these rows in the place of the row "Code" in the table under "Where new things go":

```text
| Page | `app/FOLDER_NAME/page.tsx` |
| API route | `app/api/FOLDER_NAME/route.ts` |
| Component, a piece of a page | `components/` |
| Other code | `lib/` |
```

Only with `code-by-feature` and `agents-file`: in `AGENTS.md`, put these rows in the place of the row "Code" in the table under "Where new things go":

```text
| Address of a page | `app/FOLDER_NAME/page.tsx`, which shows a component of a feature |
| Address that answers with data | `app/api/FOLDER_NAME/route.ts`, which calls code of a feature |
| Component, other code or test of one feature | `features/FEATURE_NAME/` |
| Code for several features | `shared/`, once a second feature needs it |
```

## 6. Check the result

Only with `first-test`: run the tests:

```shell
npx vitest run
```

You see `passed` at the end, without `failed` or `error`.

Only without `first-test`: build it:

```shell
npm run build
```

It ends without an error.

Start the app. It runs until you stop it:

```shell
npm run dev
```

Wait until you see its address.

Open `http://localhost:3000` in your browser. You see the start page.

Press the keys Ctrl and C together to stop the app.

Next.js also writes a block for coding agents into `AGENTS.md`, or makes that file. Keep the block: it comes back at each start. Its documentation says [how to turn that off](https://nextjs.org/docs/app/guides/ai-agents).

The skeleton is ready. What you make in it is yours.

## 7. Save your first commit

Add this at the end of `.gitignore`:

```text
# Private keys. Is one of these a public certificate that Git should keep?
# Then add its own path below: !/ca.pem for one beside this file, !/certs/ca.pem for one in certs/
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
- The app starts with another address: the usual one is taken. Open the one that you see.
- To start over, begin at step 1 with another name.

To add or remove a part later, open its page. Files in `.parts/` are only notes of what you took. No credit needed ([MIT-0](../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
