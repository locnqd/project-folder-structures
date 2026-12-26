<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `security-policy` to your project

`SECURITY.md` tells people how to report a security hole in private and what happens next.

It adds `SECURITY.md`. [Read the files first](../../patches/security-policy.patch): each line that starts with `+` lands in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands are the same in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. Ask the user before you change a file that exists. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `git status` shows no changes that are not committed, which means saved in Git.
- You have a private way to receive reports, such as an e-mail address. A public repository on GitHub can offer one: Settings, then Advanced Security, then Enable next to "Private vulnerability reporting". If you choose it, also watch the repository for All Activity or Security alerts, and keep notifications on.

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
git --git-dir=.git apply --index --check --summary ../template-draft/patches/security-policy.patch
```

You see:

```text
 create mode 100644 .parts/security-policy.toml
 create mode 100644 SECURITY.md
```

**Stop if you see `error`, or no lines at all.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

This prints nothing. That is normal.

```shell
git --git-dir=.git apply --index ../template-draft/patches/security-policy.patch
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

- `already exists in working directory` or `already exists in index`: you have a file with that name. Your file stays as it is. Compare it with [the new one](../../patches/security-policy.patch) and copy what you miss.
- `'--index' outside a repository`: you are not in the top folder of your project, or it is not a Git repository yet. Nothing was added.
- `destination path '../template-draft' already exists`: you downloaded the parts before. Get the newest ones with `git -C ../template-draft pull`, then go on with the next step.

## Remove it again

Go to the top folder of your project. The folder `../template-draft` must still be there.

```shell
git --git-dir=.git apply --index --reverse ../template-draft/patches/security-policy.patch
```

This prints nothing. Then commit the change. If you left out a file in step 4, write the same `--exclude` words after `--index`.

**If you see `error`, nothing was removed:** a file has changed, for example because you filled in a blank. Then delete the files from step 3 yourself. Keep a file that was yours before.

## Good to know

- Several projects in one repository? Add it once, at the top.
- `.parts/security-policy.toml` is a note of what you took. No tool needs it, so you can delete it.
- The files are yours, no credit needed ([MIT-0](../../LICENSE)). We run the commands every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
