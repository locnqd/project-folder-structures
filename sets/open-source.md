<!-- Written by tools/build.py. Change the file with the same name that ends in .toml, not this page. -->
# Add the pages that an open source project needs

Other people learn how to help, how to report a security hole in private, and what to write in a bug report.

It adds these parts:

- [`contributing`](../parts/contributing/README.md): `CONTRIBUTING.md`
- [`security-policy`](../parts/security-policy/README.md): `SECURITY.md`
- [`issue-forms`](../parts/issue-forms/README.md): `.github/ISSUE_TEMPLATE/bug.yml`, `.github/ISSUE_TEMPLATE/config.yml`, `.github/ISSUE_TEMPLATE/idea.yml`

No project yet? [Start a new one](../README.md#start-a-new-project). The commands are the same in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. Ask the user before you change a file that exists. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `git status` shows no changes that are not committed, which means saved in Git.
- For `contributing`: Your project takes changes through pull or merge requests.
- For `security-policy`: You have a private way to receive reports, such as an e-mail address. A public repository on GitHub can offer one: Settings, then Advanced Security, then Enable next to "Private vulnerability reporting". If you choose it, also watch the repository for All Activity or Security alerts, and keep notifications on.
- For `issue-forms`: Your project is on GitHub with Issues turned on. GitHub shows the forms after they are on your default branch. The forms add the labels `bug` and `enhancement` only if your repository has them.

## 1. Go to the top folder of your project

Open a terminal, the window where you type commands. Go to your project and run:

```shell
git rev-parse --show-prefix
```

You see an empty line. If you see the name of a folder, go up until the line is empty.

## 2. Download the parts next to your project

Skip this step if you did it before.

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

## 3. See what will be added

This changes nothing:

```shell
git --git-dir=.git apply --index --check --summary ../template-draft/patches/contributing.patch ../template-draft/patches/security-policy.patch ../template-draft/patches/issue-forms.patch
```

You see:

```text
 create mode 100644 .parts/contributing.toml
 create mode 100644 CONTRIBUTING.md
 create mode 100644 .parts/security-policy.toml
 create mode 100644 SECURITY.md
 create mode 100644 .github/ISSUE_TEMPLATE/bug.yml
 create mode 100644 .github/ISSUE_TEMPLATE/config.yml
 create mode 100644 .github/ISSUE_TEMPLATE/idea.yml
 create mode 100644 .parts/issue-forms.toml
```

**Stop if you see `error`, or no lines at all.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

This prints nothing. That is normal.

```shell
git --git-dir=.git apply --index ../template-draft/patches/contributing.patch ../template-draft/patches/security-policy.patch ../template-draft/patches/issue-forms.patch
```

## 5. Fill in the blanks

Some words only you know. This shows where they belong:

```shell
git grep --untracked FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Run the command again, until it prints nothing.

## 6. Check the result

This lists what is new:

```shell
git status --short
```

You see the files from step 3, each with `A` in front, for added.

Next: commit the new files, the way you always do.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: you have a file with that name. Your file stays as it is. Leave out the part that brings it: delete its name in steps 3 and 4, and open its page from the list above.
- `'--index' outside a repository`: you are not in the top folder of your project, or it is not a Git repository yet. Nothing was added.
- `destination path '../template-draft' already exists`: you downloaded the parts before. Get the newest ones with `git -C ../template-draft pull`, then go on with the next step.

## Remove it again

Remove one part at a time. The page of each part, in the list above, says how.

The files are yours, no credit needed ([MIT-0](../LICENSE)). We run the commands every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
