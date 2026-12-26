# Contributing

This page says how to set up this project, test it and send a change.

| You have | Do this |
|---|---|
| A bug | Open an issue: what you did, what you expected, what happened |
| An idea, or a large change | Open an issue and talk about it before you write code |
| A small fix | Send a pull request |
| A security hole | **Do not open a public issue about it.** Follow the security policy of this repository, or ask in an issue for a private contact and give no details |

## Set up

Git and these tools must be installed:

FILL_ME_IN (the tools and their versions, with a link to how to install each)

If you cannot push to this repository, first make a fork (your own copy) with the **Fork** button on GitHub.

Download the code with `git clone` and the address that the **Code** button shows, then go into the new folder. In that folder, install what the project needs:

```shell
FILL_ME_IN
```

The blank above is the command that installs what the project needs.

## Test

```shell
FILL_ME_IN
```

The blank above is the command that runs the tests. It must pass before you change anything, and again before you send your change.

## Send a change

A branch is a separate line of work. Create one, with a short name for your change instead of `my-change`:

```shell
git switch -c my-change
```

Make your change. Then look at which files changed:

```shell
git status
```

Add all of them. Do this only if the list holds no secret and no file that you did not mean to send:

```shell
git add --all
```

Save them as a commit, and say in the message what the change does:

```shell
git commit -m "Say what the change does"
```

Send your branch to GitHub:

```shell
git push -u origin HEAD
```

Then open the repository on GitHub and start a pull request from your branch. A pull request asks for your change to be taken in. In it, say what you changed, why, and how you tested it.

Keep one pull request to one change. A small one is easier to review.
