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
- A later step may ask you to change a file by hand. Look first with `git ls-files -s NAME`, with the name of that file for `NAME`. It prints nothing for a file that is not saved in Git, and a line that begins with `120000` for a link to another place. Do not change such a file through this page.
- A later step adds files. Does `add` name one with `keep`? It is yours: leave it as it is, and take its name out of the `git` commands of the later steps, unless it is saved in Git, is no link, and you want in it what a step says. A command with no name left? Skip it.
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
git clone https://github.com/locnqd/project-folder-structures ../project-folder-structures
```

If it says `already exists`, write any name that is not taken yet, such as `../project-folder-structures-2`, here and in all later commands.

The commands below run the script [`part.sh`](../part.sh) from that folder. It uses Git and the tools that come with Git. You can read it first. On Windows, one of them can take half a minute.

## 3. See what will be added

No part is required. To leave one out, delete its name here and in step 4, and skip what is for it below.

This changes nothing:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look contributing security-policy issue-forms
```

You see:

```text
contributing at the top folder
  add CONTRIBUTING.md
security-policy at the top folder
  add SECURITY.md
issue-forms at the top folder
  add .github/ISSUE_TEMPLATE/bug.yml
  add .github/ISSUE_TEMPLATE/config.yml
  add .github/ISSUE_TEMPLATE/idea.yml
Nothing was changed.
```

- `keep`: you have a file of that name, and it stays as it is. The page of its part says what to copy from ours.

**Does it end with `Nothing to add.`?** Then you have these files, or a line says why one is left out. No note is written: skip step 4, and what later steps say about new files.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 4. Add the files

Do not commit yet: step 6 comes first.

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add contributing security-policy issue-forms
```

You see:

```text
contributing at the top folder
  add CONTRIBUTING.md
Added. The note is .parts/contributing.top.toml.
security-policy at the top folder
  add SECURITY.md
Added. The note is .parts/security-policy.top.toml.
issue-forms at the top folder
  add .github/ISSUE_TEMPLATE/bug.yml
  add .github/ISSUE_TEMPLATE/config.yml
  add .github/ISSUE_TEMPLATE/idea.yml
Added. The note is .parts/issue-forms.top.toml.
Now run `git commit`.
```

## 5. Fill in the blanks

This shows where your own words belong. No name left in the command? Then skip it:

```shell
git grep FILL_ME_IN -- CONTRIBUTING.md SECURITY.md
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Then choose your changes, without a file that you left out. No name left? Then skip the command:

```shell
git add CONTRIBUTING.md SECURITY.md
```

## 6. Check the result

```shell
git status --short --untracked-files=no
```

You see a single `A`, for added, before each file on a line that begins with `add` and before the notes.

Save them in Git:

```shell
git commit -m "Add the parts"
```

## If something goes wrong

- A line that begins with `stop:` says what to do.
- An error that names `part.sh`, without `stop:`: the folder from step 2 is not at `../project-folder-structures`. Write its real place in the command.
- `ignored by one of your .gitignore files`: Git leaves this file out on purpose. Drop it from the command.
- Did you or your computer stop `add` in the middle? Files may be there with no note. This shows them, with `A` or `??`:

  ```shell
  git status --short --untracked-files=all
  ```

  Choose them and take them out. Write only the names that `add` printed with `add` and that `git status` shows: `add` prints this list before it writes. Is the list gone from your screen, or are you not sure whether you wrote in a file? Then leave that file alone. Any other file is yours. If it shows one of the notes, `.parts/contributing.top.toml`, `.parts/security-policy.top.toml` or `.parts/issue-forms.top.toml` (with another path, its name holds your path), add that name to both commands too. Then begin again at step 3.

  ```shell
  git add CONTRIBUTING.md SECURITY.md .github/ISSUE_TEMPLATE/bug.yml .github/ISSUE_TEMPLATE/config.yml .github/ISSUE_TEMPLATE/idea.yml
  ```

  ```shell
  git rm -f CONTRIBUTING.md SECURITY.md .github/ISSUE_TEMPLATE/bug.yml .github/ISSUE_TEMPLATE/config.yml .github/ISSUE_TEMPLATE/idea.yml
  ```

## Remove it again

Remove one part at a time. The page of each part, in the list above, says how.

No credit needed ([MIT-0](../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
