<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `skills-folder` to your project

A folder for skills, with a page that says where a skill lies, what it consists of and how to name it, after the rules of [Agent Skills](https://agentskills.io/specification).

At the usual path you get this. [Read the files first](../../patches/skills-folder.patch): lines with `+` land in your project.

```text
my-project/
    .agents/skills/README.md
```

You choose the path, and you add only what you do not have: a file of yours is never overwritten.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell and bash.

**Coding agents:** run these commands as they are, with the path that the user chose. Stop at a line that begins with `stop:` or `error`. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- A later step may ask you to change a file by hand. Look first with `git ls-files -s NAME`, with the name of that file for `NAME`. It prints nothing for a file that is not saved in Git, and a line that begins with `120000` for a link to another place. Do not change such a file through this page.
- A later step adds files. Does `add` name one with `keep`? It is yours: leave it as it is, and take its name out of the `git` commands of the later steps, unless it is saved in Git, is no link, and you want in it what a step says. A command with no name left? Skip it.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, but never `.env`.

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

The commands below run the script [`part.sh`](../../part.sh) from that folder. It uses Git and the tools that come with Git. You can read it first. On Windows, one of them can take half a minute.

## 3. Choose the path

**Do you have a folder for this already? Then use its path below, in each command.** If not, take `.agents/skills`. Other paths:

- `.claude/skills`: you work with Claude Code.
- `skills`: you write skills to share them with other people, and no agent has to load them in this project.

A path begins at the top folder of your project. It has only the letters a to z, digits and `. _ - /`.

**Which path fits your agent?** An agent finds a skill by itself only in folders that its maker names (looked up in December 2026):

- `.agents/skills`: named by [Codex](https://developers.openai.com/codex/skills), [OpenCode](https://opencode.ai/docs/skills/), [Cursor](https://cursor.com/docs/skills), [Gemini CLI](https://geminicli.com/docs/cli/skills/) and [GitHub Copilot](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills).
- `.claude/skills`: named by [Claude Code](https://code.claude.com/docs/en/skills), OpenCode and GitHub Copilot. Claude Code's page does not name `.agents/skills`.
- `skills`: none of these pages names it as a folder of a project.

## 4. See what will be added

This changes nothing:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look skills-folder=.agents/skills
```

You see:

```text
skills-folder at .agents/skills
  add .agents/skills/README.md
Nothing was changed.
```

Do you have files there already? Then some lines differ, and all your files stay as they are:

- `keep`: you have a file of that name.
- `leave out`: our `README.md`, because the folder holds other files already.
- `You have ... already`: you may keep these files in another folder. Then write that path instead.

**Does it end with `Nothing to add.`?** Then no note is written. You are done: skip all other steps.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 5. Add the files

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add skills-folder=.agents/skills
```

You see:

```text
skills-folder at .agents/skills
  add .agents/skills/README.md
Added. The note is .parts/skills-folder..agents.skills.toml.
Now run `git commit`.
```

## 6. Check and save

```shell
git status --short --untracked-files=no
```

You see `A`, for added, before each file on a line that begins with `add` and before the note.

Save them in Git:

```shell
git commit -m "Add the files of skills-folder"
```

## Take the README file out again

You may not want it. Do this only once a folder holds a file of yours that is saved in Git (committed): Git keeps no empty folder, so without one, other people would not get it.

First look whether anybody changed one of them. This only reads:

```shell
git --no-pager log --oneline --name-only -- .agents/skills/README.md
```

In the usual case you see one line that begins with letters and digits, for the commit (a saved step) that added the folders, and below it each name once. A name that you see more than once was changed by somebody. A name that you do not see is not saved, or not there. Leave both out of the next command. No name left? Then skip the next two commands.

Take out of the command each name that `look` did not show with `add`, and each `README.md` in which you or anybody else wrote: Git would delete that file.

```shell
git rm .agents/skills/README.md
```

Then:

```shell
git commit -m "Take out the README files"
```

Took it out? Then `part remove` finds no file and says `None of its files is at ...`. To remove the note too, run `git rm .parts/skills-folder..agents.skills.toml` and commit. With another path, take the name of the note that `add` printed.

## If something goes wrong

- A line that begins with `stop:` says what to do.
- An error that names `part.sh`, without `stop:`: the folder from step 2 is not at `../project-folder-structures`. Write its real place in the command.
- Did you or your computer stop `add` in the middle? Files may be there with no note. This shows them, with `A` or `??`:

  ```shell
  git status --short --untracked-files=all
  ```

  Choose them and take them out. Write only the names that `add` printed with `add` and that `git status` shows: `add` prints this list before it writes. Is the list gone from your screen, or are you not sure whether you wrote in a file? Then leave that file alone. Any other file is yours. If it shows the note, `.parts/skills-folder..agents.skills.toml` (with another path, its name holds your path), add that name to both commands too. Then begin again at step 4.

  ```shell
  git add .agents/skills/README.md
  ```

  ```shell
  git rm -f .agents/skills/README.md
  ```

## Remove it again

[Check for saved work](#before-you-start). You need the folder from step 2. Has it gone? Do that step again. Is your note `.parts/skills-folder.toml`, without a path, or is there no note at all? Then see [Added it without a path?](#added-it-without-a-path).

In the top folder of your project:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part remove skills-folder=.agents/skills
```

You see:

```text
removed: .agents/skills/README.md
```

A line with `kept` names a file that you changed. It stays yours. A line with `gone already` names a file that is not there any more.

Did you rename the folder? Then `remove` stops: give the folder its old name back, and run the command again.

Does a page that stays link to one that is gone? Take that link out, and run `git add` with the name of the page that stays.

Check the result:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file that was removed and before the note, and `M` before each file that you changed.

Then:

```shell
git commit -m "Remove the files of skills-folder"
```

## Added it without a path?

Older pages of this collection put the files at one fixed place. Then your note is `.parts/skills-folder.toml`, without a path, and `part remove` does not read it. Take the files out with Git, after you [check for saved work](#before-you-start). Are they inside a folder of your project, such as `packages/ui/`? Then write `packages/ui/` before each name in the commands below.

In the top folder of your project, first look whether anybody changed one of them. This only reads:

```shell
git --no-pager log --oneline --name-only -- skills/README.md
```

A name that you see more than once was changed by somebody. A name that you do not see is not saved, or not there.

Take out of the next command each such name, and each file in which you or anybody else wrote: Git would delete that file. The note stays in the command.

**No `.parts/skills-folder.toml`?** Older pages told some readers to leave it out. Then leave it out of the command, and also each file that you had before you took these: it is yours. No name left? Then skip the command.

```shell
git rm skills/README.md .parts/skills-folder.toml
```

Does a page that stays link to one that is gone? Take that link out, and run `git add` with the name of the page that stays.

Then:

```shell
git commit -m "Remove the files of skills-folder"
```

Files in `.parts/` are notes of what you took. No credit needed ([MIT-0](../../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
