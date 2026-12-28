<!-- Written by tools/build.py. Change kinds/package.toml or ecosystems/, not this page. -->
# Start a new Go package

You get a project whose code other people can install and import, or run as a command.

Already have a project? Take single parts from the [list](../README.md#parts). The commands work in PowerShell, bash and zsh.

**Coding agents:** show the user the tree and the list below and ask for the names of the project and the parts. Create, download and install nothing before the answer. Change only these names in the commands. Skip what is only for other parts. Stop if a command does not show what the page says. Ask for the words that fill the blanks. Commit only if the user told you to.

## Choose your parts

This comes out. `[x]`: a part that you get if you change nothing. `[ ]`: a part that you can add. After a folder, the box counts for all in it. No box: step 1 makes it.

```text
my-project/
    .github/
        ISSUE_TEMPLATE/      [ ] issue-forms
        workflows/check.yml  [x] ci
    .parts/                  notes on the parts you took
    docs/
        decisions/README.md  [ ] decisions
        dev/
            README.md        [ ] docs-dev
            releasing.md     [ ] changelog
        product/README.md    [ ] docs-product
        user/README.md       [ ] docs-user
    .gitignore               [x] gitignore
    AGENTS.md                [x] agents-file
    CHANGELOG.md             [ ] changelog
    CONTRIBUTING.md          [ ] contributing
    example_test.go          [x] example
    first_test.go            [x] first-test
    go.mod
    main.go                  in a program
    myproject.go             in a library
    SECURITY.md              [ ] security-policy
```

The parts with a tick are in the commands below. No part is required. If you take none, skip steps 2 to 5.

- [x] [`agents-file`](../parts/agents-file/go.md): One page that tells coding agents and new people your commands and where new things go.
- [x] [`first-test`](../parts/first-test/go.md): A small test that passes at once.
- [x] [`ci`](../parts/ci/go.md): GitHub tests every pull request, a change that somebody proposes, and every push to your main branch.
- [x] [`example`](../parts/example/go.md): A small example for the people who use your code.
- [x] [`gitignore`](../parts/gitignore/go.md): Keeps files such as build results and settings with passwords out of Git, also for everybody who gets a copy of your project.
- [ ] [`docs-user`](../parts/docs-user/README.md): A folder for pages that help people use your project.
- [ ] [`docs-dev`](../parts/docs-dev/README.md): A folder for pages that help people and agents change your project.
- [ ] [`docs-product`](../parts/docs-product/README.md): One page that says who your project is for, which problem it solves and what it will not do.
- [ ] [`decisions`](../parts/decisions/README.md): One short page per decision that somebody will question later.
- [ ] [`changelog`](../parts/changelog/README.md): `CHANGELOG.md` tells your users what changed, and `docs/dev/releasing.md` says how to release.
- [ ] [`contributing`](../parts/contributing/README.md): `CONTRIBUTING.md` tells other people how to set up your project, test it and send a change.
- [ ] [`security-policy`](../parts/security-policy/README.md): `SECURITY.md` tells people how to report a security hole in private and what happens next.
- [ ] [`issue-forms`](../parts/issue-forms/README.md): Two forms on GitHub, one for bugs and one for ideas, that ask for what you need to know.

After step 7 you can add these, or others from the [list](../README.md#parts), each from its own page:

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

## 2. Download the parts next to your project

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

If it says `already exists`, write any name that is not taken yet, such as `../template-draft-2`, here and in all later commands.

The commands below run the script [`part.sh`](../part.sh) from that folder. It uses Git and the tools that come with Git. You can read it first. On Windows, one of them can take half a minute.

## 3. See what will be added

**You choose the part names, the same here and in step 4.** Delete those you do not take, and add others that you take.

This changes nothing:

```shell
git -c alias.part='!sh ../template-draft/part.sh' part look go/agents-file go/first-test go/ci go/example go/gitignore
```

You see:

```text
go/agents-file at the top folder
  add AGENTS.md
go/first-test at the top folder
  add first_test.go
go/ci at the top folder
  add .github/workflows/check.yml
go/example at the top folder
  add example_test.go
go/gitignore at the top folder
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

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 4. Add the files

```shell
git -c alias.part='!sh ../template-draft/part.sh' part add go/agents-file go/first-test go/ci go/example go/gitignore
```

It names each file again, and asks you to commit. Wait with that: step 7 does it.

**Did `add` name a file with `keep`?** It is yours. In the steps below, leave it as it is and take its name out of the commands, unless it is saved in Git, is no link, and you want in it what a step says.

Step 7 chooses all files of the folder: first move one that must stay private out of it.

- A later step may ask you to change a file by hand. Look first with `git ls-files -s NAME`, with the name of that file for `NAME`. It prints nothing for a file that is not saved in Git, and a line that begins with `120000` for a link to another place. Do not change such a file through this page.

## 5. Fill in the blanks

Only with `agents-file`, `docs-product`, `changelog`, `contributing` or `security-policy`: some words only you know. This shows where they belong:

```shell
git grep FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Only with `agents-file`, but without `first-test` and `example`: delete the row "Test" from `AGENTS.md`.

Only with `first-test`: in `first_test.go`, replace `package main` with the `package` line of your Go files. A program has it already.

Only with `ci`: if your main branch is not called `main` or `master`, write its name into `.github/workflows/check.yml`.

Only with `example`: in `example_test.go`, replace `package main` with the `package` line of your Go files. A program has it already.

Only with `agents-file`, and with `docs-user`, `docs-dev`, `docs-product` or `decisions`: in `AGENTS.md`, add the rows for the parts that you took at the end of the table under "Where new things go":

```text
| A page for people who use the project | `docs/user/`, see its README |
| A page for people who change the project | `docs/dev/`, see its README |
| What the project is for, what it will not do, and what comes next | `docs/product/`. Check a wish against it before you build |
| A choice that somebody will question later | `docs/decisions/`, see its README if there is one |
```

Only with `decisions`: `add` prints the row for `decisions` too: put it into the table only once.

## 6. Check the result

Only with `first-test` or `example`: run the tests:

```shell
go test ./...
```

You see `ok` without `FAIL`.

Only without `first-test` and `example`: check it:

```shell
go vet ./...
```

It ends without an error.

Did you make a program? `go build` puts the finished program into this folder, and Git must not keep it. Add its name to `.gitignore`, or if you have no such file, to `.git/info/exclude`, Git's private list. Write `/` before the name, as in `/my-project` (on Windows `/my-project.exe`): without it, Git would also leave out each folder and file with that name.

Your project is ready.

## 7. Save your first commit

Only without `gitignore`: add this at the end of `.git/info/exclude`, Git's private list. It stays on this computer, and copies of your project do not get it:

```text
*.exe
*.test
*.out

# Programs built with `go build -o bin/`
/bin/
.env
.env.*
!.env.example

# Private keys. Is one of these a public certificate that Git should keep?
# Then add a line below, such as: !ca.pem
*.pem
*.key
!/go.sum
```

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
- An error that names `part.sh`, without `stop:`: the folder from step 2 is not at `../template-draft`. Write its real place in the command.
- `error` only in step 4: some files may be missing. Start over.
- A message names `go.work`: a folder above yours joins several Go projects with that file. Go to a folder outside it, and start over.
- To start over, begin at step 1 with another name.

To add or remove a part later, open its page. Files in `.parts/` are only notes of what you took. No credit needed ([MIT-0](../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
