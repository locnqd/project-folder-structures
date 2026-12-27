<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `issue-forms` to your project

Two forms on GitHub, one for bugs and one for ideas, that ask for what you need to know.

It adds `.github/ISSUE_TEMPLATE/bug.yml`, `.github/ISSUE_TEMPLATE/config.yml` and `.github/ISSUE_TEMPLATE/idea.yml`. [Read the files first](../../patches/issue-forms.patch): lines with `+` land in your project.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell, bash and zsh.

**Coding agents:** run these commands as they are. If step 3 fails, leave out only this part. Stop if any other step does not show what the page says. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, but never `.env`.
- Your project is on GitHub with Issues turned on. GitHub shows the forms after they are on your default branch. The forms add the labels `bug` and `enhancement` only if your repository has them.

## 1. Go to the top folder of your project

Open a terminal, the window where you type commands. Go to your project and run:

```shell
git rev-parse --show-prefix
```

You see an empty line. If not, go to the folder above and repeat.

## 2. Download the parts next to your project

Do you want only this part? Skip this step, and [download one file](#only-this-part).

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

If it says `already exists`, write any name that is not taken yet, such as `../template-draft-2`, here and in all later commands.

## Only this part?

Skip step 2. Make a new folder:

```shell
mkdir ../template-draft-issue-forms
```

**Stop if you see an error:** the name is taken. Write another one, here and in all later commands.

Download one file into it. On Windows, write `curl.exe` instead of `curl`:

```shell
curl -fsSL -o ../template-draft-issue-forms/issue-forms.patch https://raw.githubusercontent.com/nguyenquocduyloc/template-draft/main/patches/issue-forms.patch
```

This prints nothing. **Stop if you see an error:** the file may be cut off. Delete that new folder and begin this section again.

In all later commands, write `../template-draft-issue-forms/issue-forms.patch` instead of `../template-draft/patches/issue-forms.patch`. Keep the file: you need it to remove this part.

## 3. See what will be added

This looks whether the files fit, and changes nothing:

```shell
git --git-dir=.git apply --index --check ../template-draft/patches/issue-forms.patch
```

This prints nothing.

This shows them, and changes nothing:

```shell
git --git-dir=.git apply --check --summary ../template-draft/patches/issue-forms.patch
```

You see:

```text
 create mode 100644 .github/ISSUE_TEMPLATE/bug.yml
 create mode 100644 .github/ISSUE_TEMPLATE/config.yml
 create mode 100644 .github/ISSUE_TEMPLATE/idea.yml
 create mode 100644 .parts/issue-forms.toml
```

**Stop if you see `error`, or no list.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/issue-forms.patch
```

This prints nothing.

## 5. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file from step 3.

Commit only these files.

## If something goes wrong

- `already exists in working directory` or `already exists in index`: your file with that name stays as it is. Compare it with [the new one](../../patches/issue-forms.patch) and copy what you miss.

  To take the other files of this part, leave out that file and the note in `.parts/`. First look again, for example:

  ```shell
  git --git-dir=.git apply --index --check --exclude=.github/ISSUE_TEMPLATE/bug.yml --exclude=.parts/issue-forms.toml ../template-draft/patches/issue-forms.patch
  ```

  This prints nothing. Then:

  ```shell
  git --git-dir=.git apply --check --summary --exclude=.github/ISSUE_TEMPLATE/bug.yml --exclude=.parts/issue-forms.toml ../template-draft/patches/issue-forms.patch
  ```

  You see only the other files. Stop if you see `error`. Then add them:

  ```shell
  git --git-dir=.git apply --index --exclude=.github/ISSUE_TEMPLATE/bug.yml --exclude=.parts/issue-forms.toml ../template-draft/patches/issue-forms.patch
  ```
- `No valid patches in input`: the downloaded file is not a part. Delete its new folder and [download it again](#only-this-part).
- `is beyond a symbolic link`: a folder of yours is a link to another place, and Git could overwrite files there. Do not go on. This needs a real folder with that name.
- `'--index' outside a repository`: this is not the top folder of a Git repository.
- `error` only in step 4: files from step 3 may be there already. Remove the cause, move those files out of your project and begin again at step 3.

## Remove it again

In the top folder of your project, [check for saved work](#before-you-start). You need the unchanged folder from step 2, or the `.patch` file that you kept.

```shell
git --git-dir=.git apply --index --reverse ../template-draft/patches/issue-forms.patch
```

This prints nothing. If you left out a file, write the same `--exclude` words after `--index`.

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file. Then commit.

**If you see `error`, nothing was removed:** you have changed a file of this part. Keep each file that holds words of your own. Delete by hand the others that the next command names. Then run it, without a file that you left out, and go on after the first command:

```shell
git add .github/ISSUE_TEMPLATE/bug.yml .github/ISSUE_TEMPLATE/config.yml .github/ISSUE_TEMPLATE/idea.yml .parts/issue-forms.toml
```

Several projects in one repository? Add this part once, at the top. `.parts/issue-forms.toml` is a note of what you took. No credit needed ([MIT-0](../../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
