<!-- Written by tools/build.py. Change the file in sets/ that ends in .toml, not this page. -->
# Add the pages that an open source project needs

Other people learn how to help, how to report a security hole in private, and what to write in a bug report.

It adds these parts:

- [`contributing`](../parts/contributing/README.md): `CONTRIBUTING.md`
- [`security-policy`](../parts/security-policy/README.md): `SECURITY.md`
- [`issue-forms`](../parts/issue-forms/README.md): `.github/ISSUE_TEMPLATE/bug.yml`, `.github/ISSUE_TEMPLATE/config.yml` and `.github/ISSUE_TEMPLATE/idea.yml`

No project yet? [Start a new one](../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. Stop if one does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, but never `.env`.
- For `contributing`: Your project takes changes through pull or merge requests.
- For `security-policy`: You have a private way to receive reports, such as an e-mail address. A public repository on GitHub can offer one: Settings, then Advanced Security, then Enable next to "Private vulnerability reporting". If you choose it, also watch the repository for All Activity or Security alerts, and keep notifications on.
- For `issue-forms`: Your project is on GitHub with Issues turned on. GitHub shows the forms after they are on your default branch. The forms add the labels `bug` and `enhancement` only if your repository has them.

## 1. Go to the top folder of your project

Open a terminal, the window where you type commands. Go to your project and run:

```shell
git rev-parse --show-prefix
```

You see an empty line. If not, go to the folder above and repeat.

## 2. Download the parts next to your project

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

If it says `already exists`, write any name that is not taken yet, such as `../template-draft-2`, here and in all later commands.

## 3. See what will be added

This looks whether the files fit, and changes nothing:

```shell
git --git-dir=.git apply --index --check ../template-draft/patches/contributing.patch ../template-draft/patches/security-policy.patch ../template-draft/patches/issue-forms.patch
```

This prints nothing.

This shows them, and changes nothing:

```shell
git --git-dir=.git apply --check --summary ../template-draft/patches/contributing.patch ../template-draft/patches/security-policy.patch ../template-draft/patches/issue-forms.patch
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

No part is required. To leave one out, delete its name in both commands and in step 4, and skip what is for it below. Skip a command that then has nothing left to do: `git apply` without a name, or `git add` of a file that you do not have.

**Stop if you see `error`, or no list.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/contributing.patch ../template-draft/patches/security-policy.patch ../template-draft/patches/issue-forms.patch
```

This prints nothing.

## 5. Fill in the blanks

This shows where your own words belong:

```shell
git grep FILL_ME_IN -- CONTRIBUTING.md SECURITY.md
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Then choose your changes, without a file that you left out:

```shell
git add CONTRIBUTING.md SECURITY.md
```

## 6. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file from step 3.

Commit only these files.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. Leave out the part that brings it: delete its name in steps 3 and 4, and its file in step 5, and begin again at step 3. Then open its page from the list above.
- `is beyond a symbolic link`: a folder of yours is a link to another place, and Git could overwrite files there. Do not go on. This needs a real folder with that name.
- `'--index' outside a repository`: this is not the top folder of a Git repository.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and begin again at step 3.

## Remove it again

Remove one part at a time. The page of each part, in the list above, says how.

No credit needed ([MIT-0](../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
