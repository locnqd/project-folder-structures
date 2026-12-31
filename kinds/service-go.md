<!-- Written by tools/build.py. Change kinds/service.toml or ecosystems/, not this page. -->
# Start a new Go service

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
    cmd/my-project/main.go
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
        user/README.md             [x] docs-user
    internal/README.md             [x] code-folders
    queries/README.md              [ ] queries
    .env.example                   [x] env-example
    .gitignore                     [x] gitignore
    AGENTS.md                      [x] agents-file
    CHANGELOG.md                   [ ] changelog
    CONTRIBUTING.md                [ ] contributing
    go.mod
    SECURITY.md                    [ ] security-policy
```

The parts with a tick are in the commands below. No part is required. If you take none, skip steps 2 to 5.

- [x] [`agents-file`](../parts/agents-file/go.md): One page that tells coding agents and new people your commands and where new things go.
- [x] [`code-folders`](../parts/code-folders/go.md): Folders for your code, each with a short `README.md` that says what belongs there.
- [x] [`ci`](../parts/ci/go.md): GitHub tests every pull request, a change that somebody proposes, and every push to your main branch.
- [x] [`env-example`](../parts/env-example/README.md): `.env.example` lists the settings of your project without their secret values, and Git ignores your own `.env`.
- [x] [`gitignore`](../parts/gitignore/go.md): Keeps files such as build results and settings with passwords out of Git, also for everybody who gets a copy of your project.
- [x] [`operations`](../parts/operations/README.md): One page for the person who runs your app: start, stop, read the logs, go back and ask for help.
- [x] [`docs-user`](../parts/docs-user/README.md): A folder for pages that help people use your project.
- [x] [`docs-dev`](../parts/docs-dev/README.md): A folder for pages that help people and agents change your project.
- [ ] [`decisions`](../parts/decisions/README.md): One short page per decision that somebody will question later.
- [ ] [`operations-pages`](../parts/operations-pages/README.md): Two folders for an app that several people keep running: the steps for each job or failure, and a report on each outage.
- [ ] [`deploy`](../parts/deploy/README.md): A folder for the files that put your program online.
- [ ] [`queries`](../parts/queries/README.md): A folder for the SQL files of your program, one query in each.

After step 7 you can add these, or others from the [list](../README.md#parts), each from its own page:

- [ ] [`docs-product`](../parts/docs-product/README.md): What the project is for
- [ ] [`agent-limits`](../parts/agent-limits/README.md): Limits for coding agents
- [ ] [`changelog`](../parts/changelog/README.md): Changelog and release page
- [ ] [`contributing`](../parts/contributing/README.md): How to contribute
- [ ] [`security-policy`](../parts/security-policy/README.md): Security policy
- [ ] [`issue-forms`](../parts/issue-forms/README.md): Issue forms

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `go version` shows a version number. Missing? [Install Go](https://go.dev/doc/install).

## 1. Create the project

Open a terminal, the window where you type commands. Go to the folder with your projects. It must not be inside another project or a Git repository, a folder with a history:

```shell
git rev-parse --show-toplevel
```

Go on if you see `fatal: not a git repository`. Stop if you see the name of a folder, and go to another one.

Make a new folder, with the name of your project instead of `my-project`. Use only small letters, digits and `-`, and begin with a letter. Not `v` with a number, such as `v1`: Go reads that as a version.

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

Go writes no code for you. With a text editor, make the folder `cmd`, in it the folder `my-project`, and in that the file `main.go`. `my-project` may be the name of your program: then write that name in the commands too. Put this into the file. It is a loop that does something once a minute, until you stop it:

```text
package main

import (
	"context"
	"log"
	"os"
	"os/signal"
	"syscall"
	"time"
)

func main() {
	// ctx is done when Ctrl and C, or a server with SIGTERM, tells the program to stop.
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	every := time.NewTicker(time.Minute)
	defer every.Stop()
	log.Println("Running")
	for {
		select {
		case <-ctx.Done():
			log.Println("Stopped")
			return
		case <-every.C:
			log.Println("Still running") // your work goes here
		}
	}
}
```

- A server stops a program with the signal SIGTERM. This program then ends as it does with Ctrl and C.
- Go reads no `.env` file by itself. Your program gets its settings from the environment, with `os.Getenv`.
- A test stands beside its code, in a file whose name ends in `_test.go`.
- In `docs/operations/run.md`, if you have it, write how somebody sees that the program still runs, such as the message `Still running`, and where its messages go.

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
git -c alias.part='!sh ../project-folder-structures/part.sh' part look go/agents-file go/code-folders go/ci env-example go/gitignore operations docs-user docs-dev
```

You see:

```text
go/agents-file at the top folder
  add AGENTS.md
go/code-folders at the top folder
  add internal/README.md
go/ci at the top folder
  add .github/workflows/check.yml
env-example at the top folder
  add .env.example
go/gitignore at the top folder
  add .gitignore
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
  decisions
  operations-pages
  deploy
  queries
  ```

**Does a line say `keep`?** Step 1 writes none of these files, so your folder was not empty. Stop, and look at that file before you go on.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 4. Add the files

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add go/agents-file go/code-folders go/ci env-example go/gitignore operations docs-user docs-dev
```

It names each file again, and asks you to commit. Wait with that: step 7 does it.

## 5. Fill in the blanks

Only with `agents-file` or `operations`: some words only you know. This shows where they belong:

```shell
git grep FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Only with `ci`: if your main branch is not called `main` or `master`, write its name into `.github/workflows/check.yml`.

Only with `env-example`, but without `gitignore`: add this at the end of `.gitignore`, or create the file:

```text
.env
.env.*
!.env.example
# Private keys. Is one of these a public certificate that Git should keep?
# Then add its own path below: !/ca.pem for one beside this file, !/certs/ca.pem for one in certs/
*.pem
*.key
```

Only with `agents-file`, and with `operations`, `docs-user` or `docs-dev`: in `AGENTS.md`, add the rows for the parts that you took at the end of the table under "Where new things go":

```text
| What somebody needs to keep the app running | `docs/operations/`, see `run.md` |
| A page for people who use the project | `docs/user/`, see its README |
| A page for people who change the project | `docs/dev/`, see its README |
```

Only with `agents-file`: in `AGENTS.md`, put these rows in the place of the row "Install" in the table under "Commands":

```text
| Install | `go mod download` |
| Start | `go run ./cmd/my-project` |
```

Only with `agents-file`: in `AGENTS.md`, put this row in the place of the row "Code" in the table under "Where new things go":

```text
| Code | `cmd/my-project/` for the program, `internal/NAME/` for the packages that it uses |
```

Only with `agents-file`, and with `decisions`, `operations-pages`, `deploy` or `queries`: did `add` print `Put this row` or `Put these rows`? This step does not list them. Copy each row below such a line to the end of the table under "Where new things go" in `AGENTS.md`, once.

## 6. Check the result

Check it:

```shell
go vet ./...
```

It ends without an error.

Start the program. It runs until you stop it:

```shell
go run ./cmd/my-project
```

You see `Running`. Then press the keys Ctrl and C together: you see `Stopped`.

`go run` is for your own computer. On a server, do not start the program with it: SIGTERM, the signal that asks a program to stop, ends `go run` and leaves your program running. Build the program there and start the built one. `go build -o bin/ ./cmd/my-project` puts it into the folder `bin/`, as `bin/my-project` (on Windows `bin/my-project.exe`). Git must not keep that folder. The line `/bin/` leaves it out: is it in neither `.gitignore` nor `.git/info/exclude`? Then add it to one of them. In `docs/operations/run.md`, if you have it, the start command is that built program, such as `bin/my-project`, not `go run`; how to stop it and to read its logs depends on what runs it on your server.

The skeleton is ready. What you make in it is yours.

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
# Then add its own path below: !/ca.pem for one in the project's top folder, !/certs/ca.pem for one in certs/
*.pem
*.key
!/go.sum
```

The next command asks about secrets or installed packages. `private.pem` and `private.key` stand for any private key: you need no such file. It shows each name that Git leaves out:

```shell
git check-ignore .env private.pem private.key
```

You see:

```text
.env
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
- A message names `go.work`: a folder above yours joins several Go projects with that file. Go to a folder outside it, and start over.
- To start over, begin at step 1 with another name.

To add or remove a part later, open its page. Files in `.parts/` are only notes of what you took. No credit needed ([MIT-0](../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
