# Contributing

This page says how to set up this project, test it and send a change.

| You have | Do this |
|---|---|
| A bug | Report it: what you did, what you expected, what happened |
| An idea, or a large change | Report it and talk about it before you write code |
| A small fix | Send a pull request (or merge request) |
| A security hole | **Do not report it in public.** Follow the security policy of this repository. If there is none, ask for a private contact and give no details |

Report bugs and ideas here:

FILL_ME_IN (link to your issue tracker, the list of bugs and ideas)

## Set up

Git and these tools must be installed:

FILL_ME_IN (the tools and their versions, with a link to how to install each)

The `git` commands on this page work in PowerShell, bash and zsh.

If you cannot push (send your changes) to this repository, first make a fork (your own copy) on your Git host.

Open a terminal and go to the folder where you keep your projects. Download the code. Replace `REPOSITORY_ADDRESS` with the clone address of your fork, or of this repository if you made no fork:

```shell
git clone REPOSITORY_ADDRESS
```

You see `Cloning into` and the name of the new folder. Go into it. Replace `REPOSITORY_FOLDER` with that name, and run all further commands there:

```shell
cd REPOSITORY_FOLDER
```

Install what the project needs:

```shell
FILL_ME_IN (command that installs what the project needs)
```

## Test

Run the tests. They must pass before you change anything, and again before you send your change.

```shell
FILL_ME_IN (command that runs the tests)
```

## Send a change

A branch is a separate line of work. Create one. Replace `BRANCH_NAME` with a short name for your change, such as `fix-typo`:

```shell
git switch -c BRANCH_NAME
```

You see `Switched to a new branch`. Make your change and test it. Then look at which files changed:

```shell
git status --short --untracked-files=all
```

You see each file that the next command takes.

**Stop if you see a file that holds a secret,** such as `.env`, or one that is not part of your change. `git --literal-pathspecs add -- 'FILE_PATH'` takes a single file instead. If all is well, choose them all:

```shell
git add --all
```

Save the files as a commit (a saved version). Replace the text between the quotes with what your change does:

```shell
git commit -m "Say what the change does"
```

You see how many files changed. Send your branch to the server:

```shell
git push -u origin HEAD
```

You see lines about the new branch. Then open a pull request (or merge request) from your branch on your Git host. It asks for your change to be taken in. In it, say what you changed, why, and how you tested it.

Keep each one to one small change.

## Remove your branch

Do this after your change is merged. Go back to the main branch. If it is not called `main`, write its name:

```shell
git switch main
```

You see `Switched to branch`. Remove your branch:

```shell
git branch -d BRANCH_NAME
```

You see `Deleted branch`, sometimes with a warning first. If you see `not fully merged`, nothing was removed: Git cannot find your commits in the main branch, which is normal after a squash merge (your commits joined into one). You can keep the branch.
