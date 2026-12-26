<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `security-policy` to your project

`SECURITY.md` tells people how to report a security hole in private and what happens next.

It adds `SECURITY.md`. [Read the files first](../../patches/security-policy.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave this part out and go on with the others. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, but never `.env`.
- You have a private way to receive reports, such as an e-mail address. A public repository on GitHub can offer one: Settings, then Advanced Security, then Enable next to "Private vulnerability reporting". If you choose it, also watch the repository for All Activity or Security alerts, and keep notifications on.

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

If it says `already exists`, write another name, such as `../template-draft-2`, here and later.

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

**Stop if you see `error`, or no lines.** See [If something goes wrong](#if-something-goes-wrong). If a folder of yours is a link, the files land where it leads.

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/security-policy.patch
```

This prints nothing.

## 5. Fill in the blanks

This shows where your own words belong:

```shell
git grep FILL_ME_IN -- SECURITY.md
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Then choose your changes for the next commit:

```shell
git add SECURITY.md
```

## 6. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file from step 3.

Next: commit only these files.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. Compare it with [the new one](../../patches/security-policy.patch) and copy what you miss.
- `'--index' outside a repository`: this is not the top folder of your project, or not a Git repository yet.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and repeat.

## Remove it again

Go to the top folder of your project and [check for saved work](#before-you-start). You need the unchanged folder from step 2.

```shell
git --git-dir=.git apply --index --reverse --exclude=SECURITY.md ../template-draft/patches/security-policy.patch
```

This prints nothing.

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each other file. `SECURITY.md` may hold your own words, so it stays. To take it out too, run `git rm SECURITY.md`. Then commit.

**If you see `error`, nothing was removed:** a file has changed. Remove by hand what you no longer want.

Several projects in one repository? Add this part once, at the top. `.parts/security-policy.toml` is a note of what you took. You can delete it. The files are yours, no credit needed ([MIT-0](../../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
