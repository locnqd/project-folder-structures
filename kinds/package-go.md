<!-- Written by tools/build.py. Change kinds/package.toml or ecosystems/, not this page. -->
# Start a new Go package

You get a project whose code other people can install and import, or run as a command.

Already have a project? Take single parts from the [list](../README.md#parts). The commands work in PowerShell, bash and zsh.

**Coding agents:** show the user the tree and the list below and ask for the names of the project and the parts. Create, download and install nothing before the answer. Change only these names in the commands. Skip what is only for other parts. Stop if a command does not show what the page says. Ask for the words that fill the blanks. Commit only if the user told you to.

## Choose your parts

This comes out. `[x]`: a part that you get if you change nothing. `[ ]`: a part that you can add. No box: step 1 makes it.

```text
my-project/
    .github/
        ISSUE_TEMPLATE/
            bug.yml          [ ] issue-forms
            config.yml       [ ] issue-forms
            idea.yml         [ ] issue-forms
        workflows/check.yml  [x] ci
    .parts/                  notes on the parts you took
    docs/
        decisions/README.md  [ ] decisions
        dev/
            README.md        [ ] docs-dev
            releasing.md     [ ] changelog
        product/README.md    [ ] docs-product
        user/README.md       [ ] docs-user
    scripts/README.md        [ ] scripts-folder
    work/
        archive/README.md    [ ] work-tracker
        items/README.md      [ ] work-tracker
        README.md            [ ] work-tracker
    .gitignore               [x] gitignore
    AGENTS.md                [x] agents-file
    CHANGELOG.md             [ ] changelog
    CONTRIBUTING.md          [ ] contributing
    example_test.go          [x] example
    first_test.go            [x] first-test
    go.mod
    main.go
    SECURITY.md              [ ] security-policy
```

The parts with a tick are in the commands below. No part is required. If you take none, skip steps 2 to 5.

- [x] [`agents-file`](../parts/agents-file/go.md): One page that tells coding agents and new people your commands and where new things go.
- [x] [`first-test`](../parts/first-test/go.md): A small test that passes at once. It loads your code.
- [x] [`ci`](../parts/ci/go.md): GitHub tests every pull request, a change that somebody proposes, and every push to your main branch. This is called CI.
- [x] [`example`](../parts/example/go.md): A small example for the people who use your code. Your tests run it, so you see when it no longer works.
- [x] [`gitignore`](../parts/gitignore/go.md): Keeps installed packages, build results and settings with passwords out of Git, also for everybody who gets a copy of your project.
- [ ] [`docs-user`](../parts/docs-user/README.md): A folder for pages that help people use your project. Its `README.md` says where each kind of page goes and how to name it.
- [ ] [`docs-dev`](../parts/docs-dev/README.md): A folder for pages that help people and agents change your project. Its `README.md` says where each kind of page goes and how to name it.
- [ ] [`docs-product`](../parts/docs-product/README.md): One page that says who your project is for, which problem it solves and what it will not do. An agent can check a wish against it before it builds.
- [ ] [`decisions`](../parts/decisions/README.md): One short page per decision that somebody will question later.
- [ ] [`work-tracker`](../parts/work-tracker/README.md): `work/` has one file for each piece of work: its goal, who has it and the next step. People and agents see what is going on without another service.
- [ ] [`scripts-folder`](../parts/scripts-folder/README.md): `scripts/` keeps your helper scripts in one place, with a table that says what each one does and how to run it.
- [ ] [`changelog`](../parts/changelog/README.md): `CHANGELOG.md` tells your users what changed, and `docs/dev/releasing.md` says how to release. Nothing is published by itself.
- [ ] [`contributing`](../parts/contributing/README.md): `CONTRIBUTING.md` tells other people how to set up your project, test it and send a change.
- [ ] [`security-policy`](../parts/security-policy/README.md): `SECURITY.md` tells people how to report a security hole in private and what happens next.
- [ ] [`issue-forms`](../parts/issue-forms/README.md): Two forms on GitHub, one for bugs and one for ideas, that ask for what you need to know.

After step 7 you can add these, each from its own page:

- [ ] [`agent-limits`](../parts/agent-limits/README.md): Limits for coding agents

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `go version` shows a version number. Missing? [Install Go](https://go.dev/doc/install).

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

Make the folder a Git repository:

```shell
git init
```

You see `Initialized empty Git repository`.

Give your code its module path, the name under which Go finds it. If it will be on GitHub, write `github.com/YOUR_NAME/my-project`. Not sure yet? Keep `example.com`:

```shell
go mod init example.com/my-project
```

You see `creating new go.mod`.

Go writes no code for you. Make the file `main.go` with a text editor, and put this into it:

```text
package main

import "fmt"

func main() {
	fmt.Println("It works")
}
```

- This makes a program. Start it with `go run .`.
- For a library, code that other people import, make the file `myproject.go` instead, with only the line `package myproject`. Choose your own name: small letters, no `-`.
- To change the module path later, run `go mod edit -module github.com/YOUR_NAME/my-project`, and change the `import` lines in your code that begin with the old path.
- `go build` puts the finished program into the folder of your project. Add its name to `.gitignore`.

## 2. Download the parts next to your project

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

If it says `already exists`, write any name that is not taken yet, such as `../template-draft-2`, here and in all later commands.

## 3. See what will be added

**You choose the part names, the same here and in step 4.** Delete those you do not take, and add others that you take.

This looks whether the files fit, and changes nothing:

```shell
git --git-dir=.git apply --index --check ../template-draft/patches/go/agents-file.patch ../template-draft/patches/go/first-test.patch ../template-draft/patches/go/ci.patch ../template-draft/patches/go/example.patch ../template-draft/patches/go/gitignore.patch
```

This prints nothing.

This shows them, and changes nothing:

```shell
git --git-dir=.git apply --check --summary ../template-draft/patches/go/agents-file.patch ../template-draft/patches/go/first-test.patch ../template-draft/patches/go/ci.patch ../template-draft/patches/go/example.patch ../template-draft/patches/go/gitignore.patch
```

You see:

```text
 create mode 100644 .parts/agents-file.toml
 create mode 100644 AGENTS.md
 create mode 100644 .parts/first-test.toml
 create mode 100644 first_test.go
 create mode 100644 .github/workflows/check.yml
 create mode 100644 .parts/ci.toml
 create mode 100644 .parts/example.toml
 create mode 100644 example_test.go
 create mode 100644 .gitignore
 create mode 100644 .parts/gitignore.toml
```

- To add one, open its page to see what it needs. Then put a space and its name at the end of both commands:

  ```text
  ../template-draft/patches/docs-user.patch
  ../template-draft/patches/docs-dev.patch
  ../template-draft/patches/docs-product.patch
  ../template-draft/patches/decisions.patch
  ../template-draft/patches/work-tracker.patch
  ../template-draft/patches/scripts-folder.patch
  ../template-draft/patches/changelog.patch
  ../template-draft/patches/contributing.patch
  ../template-draft/patches/security-policy.patch
  ../template-draft/patches/issue-forms.patch
  ```

**Stop if you see `error`, or no list.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/go/agents-file.patch ../template-draft/patches/go/first-test.patch ../template-draft/patches/go/ci.patch ../template-draft/patches/go/example.patch ../template-draft/patches/go/gitignore.patch
```

This prints nothing.

## 5. Fill in the blanks

Only with `agents-file`, `docs-product`, `changelog`, `contributing` or `security-policy`: some words only you know. This shows where they belong:

```shell
git grep FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Only with `agents-file`, but without `first-test` and `example`: delete the two rows "Test" from `AGENTS.md`.

Only with `first-test`: in `first_test.go`, replace `package main` with the `package` line of your Go files. A program has it already.

Only with `ci`: if your main branch is not called `main` or `master`, write its name into `.github/workflows/check.yml`.

Only with `example`: in `example_test.go`, replace `package main` with the `package` line of your Go files. A program has it already.

Only with `agents-file`, and with `docs-user`, `docs-dev`, `docs-product`, `decisions`, `work-tracker` or `scripts-folder`: in `AGENTS.md`, add the rows for the parts that you took at the end of the table under "Where new things go":

```text
| A page for people who use the project | `docs/user/`, see its README |
| A page for people who change the project | `docs/dev/`, see its README |
| What the project is for, what it will not do, and what comes next | `docs/product/`. Check a wish against it before you build |
| A choice that somebody will question later | `docs/decisions/`, see its README |
| A piece of work, or an idea for later | `work/items/`, finished work in `work/archive/`, see `work/README.md`. No name under "Who", no start |
| A script that somebody starts by hand | `scripts/`, with a row in its README |
```

## 6. Check the result

Only with `first-test` or `example`: run the tests:

```shell
go test ./...
```

You see `ok`.

Only without `first-test` and `example`: check it:

```shell
go vet ./...
```

It ends without an error.

Your project is ready.

## 7. Save your first commit

Only without `gitignore`: add this at the end of `.git/info/exclude`, Git's private list. It stays on this computer, and copies of your project do not get it:

```text
*.exe
*.test
*.out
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
- A message names `go.work`: a folder above yours joins several Go projects with that file. Go to a folder outside it, and start over.
- To start over, begin at step 1 with another name.

To add or remove a part later, open its page. Files in `.parts/` are only notes of what you took. No credit needed ([MIT-0](../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
