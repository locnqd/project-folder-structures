<!-- Written by tools/build.py. Change part.toml, not this page. -->
# Add `assets-game` to your project

Folders for the files that your game loads while it runs: pictures, 3D models, sounds, music, fonts and shaders.

At the usual path you get this. [Read the files first](../../patches/assets-game.patch): lines with `+` land in your project.

```text
my-project/
    assets/
        fonts/README.md
        models/README.md
        music/README.md
        shaders/README.md
        sounds/README.md
        textures/README.md
        README.md
```

You choose the path, and you add only what you do not have: a file of yours is never overwritten.

No project yet? [Start a new one](../../README.md#start-a-new-project). The commands work in PowerShell and bash.

**Coding agents:** run these commands as they are, with the path that the user chose. Stop at a line that begins with `stop:` or `error`. Ask the user to commit earlier work, and before you change an existing file. Commit only if the user told you to.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- A later step may ask you to change a file by hand. Look first with `git ls-files -s NAME`, with the name of that file for `NAME`. It prints nothing for a file that is not saved in Git, and a line that begins with `120000` for a link to another place. Do not change such a file through this page.
- A later step adds files. Does `add` name one with `keep`? It is yours: leave it as it is, and take its name out of the `git` commands of the later steps, unless it is saved in Git, is no link, and you want in it what a step says. A command with no name left? Skip it.
- `git status --short --untracked-files=all` prints nothing, or only `??` lines: loose files, which may stay. Commit (save in Git) anything else first, and `AGENTS.md` if it has `??`, but never `.env`.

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

**Do you have a folder for this already? Then use its path below, in each command.** If not, take `assets`. Other paths:

- `Assets/Art`: with Unity, which looks for the files of a project in `Assets/`.
- `data`: your engine or your code calls this folder `data`.
- `game/assets`: your game is in the folder `game/` of your project.

A path begins at the top folder of your project. It has only the letters a to z, digits and `. _ - /`.

**Not in these places, while the `README.md` files are there:**

- `public/` of [Vite](https://vite.dev/guide/assets) and [Next.js](https://nextjs.org/docs/app/api-reference/file-conventions/public-folder): the file gets an address on your website.
- `res/` of [Android](https://developer.android.com/guide/topics/resources/providing-resources): the app does not build. Its `assets/` folder is another thing: [its files go into the app](https://developer.android.com/studio/projects).
- A folder that `pubspec.yaml` of [Flutter](https://docs.flutter.dev/ui/assets/assets-and-images) lists: the files directly in it go into the app.
- [`Resources/`](https://docs.unity3d.com/Manual/LoadingResourcesatRuntime.html) and [`StreamingAssets/`](https://docs.unity3d.com/Manual/StreamingAssets.html) of Unity: their files go into the game.
- Resources of a [Swift package](https://developer.apple.com/documentation/xcode/bundling-resources-with-a-swift-package): several files named `README.md` can stop the build.

## 4. See what will be added

This changes nothing:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part look assets-game=assets
```

You see:

```text
assets-game at assets
  add assets/README.md
  add assets/fonts/README.md
  add assets/models/README.md
  add assets/music/README.md
  add assets/shaders/README.md
  add assets/sounds/README.md
  add assets/textures/README.md
Put this row into the table "Where new things go" in AGENTS.md:
| Picture, sound, 3D model or other file that the game loads | `assets/`, in the folder of its type |
Nothing was changed.
```

Do you have files there already? Then some lines differ, and all your files stay as they are:

- `keep`: you have a file of that name.
- `leave out`: our `README.md`, because the folder holds other files already.
- `You have ... already`: you may keep these files in another folder. Then write that path instead.

**Does it end with `Nothing to add.`?** Then no note is written. If you want the row that it printed, put it into `AGENTS.md` as in step 6. Then run `git add` with the name of each file that you changed, commit, and skip all other steps.

**Stop at a line that begins with `stop:` or `error`.** A `stop:` line says what to do.

## 5. Add the files

Do not commit yet: the row for `AGENTS.md` comes first.

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part add assets-game=assets
```

You see:

```text
assets-game at assets
  add assets/README.md
  add assets/fonts/README.md
  add assets/models/README.md
  add assets/music/README.md
  add assets/shaders/README.md
  add assets/sounds/README.md
  add assets/textures/README.md
Put this row into the table "Where new things go" in AGENTS.md:
| Picture, sound, 3D model or other file that the game loads | `assets/`, in the folder of its type |
Added. The note is .parts/assets-game.assets.toml.
Now run `git commit`.
```

## 6. Add a row to `AGENTS.md`

Must you leave `AGENTS.md` as it is ([Before you start](#before-you-start))? Then skip this step and the command `part check`.

`add` printed a row. Add it at the end of the table under "Where new things go" in `AGENTS.md`:

```text
| Picture, sound, 3D model or other file that the game loads | `assets/`, in the folder of its type |
```

Did `add` print something else, for another path or fewer rows? Then copy what it printed. No such table? Say the same in your own words. No `AGENTS.md`? Skip this step and the command `part check`. Did `add` print no row? Then `AGENTS.md` holds its paths already: go on to the next step.

Then run:

```shell
git add AGENTS.md
```

This prints nothing.

## 7. Check and save

This looks in `AGENTS.md` for each path of what you added this way, as its row writes it, between backticks: your own words may differ, the path may not.

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part check
```

You see:

```text
AGENTS.md contains the paths of assets-game at assets.
```

Did you add several parts this way? Then you see a line for each that has a row for `AGENTS.md`.

```shell
git status --short --untracked-files=no
```

You see `A`, for added, before each file on a line that begins with `add` and before the note, and `A` or `M` before `AGENTS.md` if you changed it.

Save them in Git:

```shell
git commit -m "Add the files of assets-game"
```

## Take the README files out again

You may not want them. Do this only once each of these folders holds a file of yours that is saved in Git (committed): Git keeps no empty folder, so without one, other people would not get it. You may do this for some of the folders only: take the other names out of the command.

First look whether anybody changed one of them. This only reads:

```shell
git --no-pager log --oneline --name-only -- assets/README.md assets/fonts/README.md assets/models/README.md assets/music/README.md assets/shaders/README.md assets/sounds/README.md assets/textures/README.md
```

In the usual case you see one line that begins with letters and digits, for the commit (a saved step) that added the folders, and below it each name once. A name that you see more than once was changed by somebody. A name that you do not see is not saved, or not there. Leave both out of the next command. No name left? Then skip the next two commands.

Take out of the command each name that `look` did not show with `add`, and each `README.md` in which you or anybody else wrote: Git would delete that file.

```shell
git rm assets/README.md assets/fonts/README.md assets/models/README.md assets/music/README.md assets/shaders/README.md assets/sounds/README.md assets/textures/README.md
```

Then:

```shell
git commit -m "Take out the README files"
```

Took them all out? Then `part remove` finds no file and says `None of its files is at ...`. To remove the note too, run `git rm .parts/assets-game.assets.toml` and commit. With another path, take the name of the note that `add` printed.

## If something goes wrong

- A line that begins with `stop:` says what to do.
- An error that names `part.sh`, without `stop:`: the folder from step 2 is not at `../project-folder-structures`. Write its real place in the command.
- Did you or your computer stop `add` in the middle? Files may be there with no note. This shows them, with `A` or `??`:

  ```shell
  git status --short --untracked-files=all
  ```

  Choose them and take them out. Write only the names that `add` printed with `add` and that `git status` shows: `add` prints this list before it writes. Is the list gone from your screen, or are you not sure whether you wrote in a file? Then leave that file alone. Any other file is yours. If it shows the note, `.parts/assets-game.assets.toml` (with another path, its name holds your path), add that name to both commands too. Then begin again at step 4.

  ```shell
  git add assets/README.md assets/fonts/README.md assets/models/README.md assets/music/README.md assets/shaders/README.md assets/sounds/README.md assets/textures/README.md
  ```

  ```shell
  git rm -f assets/README.md assets/fonts/README.md assets/models/README.md assets/music/README.md assets/shaders/README.md assets/sounds/README.md assets/textures/README.md
  ```

## Remove it again

[Check for saved work](#before-you-start). You need the folder from step 2. Has it gone? Do that step again.

In the top folder of your project:

```shell
git -c alias.part='!sh ../project-folder-structures/part.sh' part remove assets-game=assets
```

You see:

```text
removed: assets/README.md
removed: assets/fonts/README.md
removed: assets/models/README.md
removed: assets/music/README.md
removed: assets/shaders/README.md
removed: assets/sounds/README.md
removed: assets/textures/README.md
AGENTS.md still names it. If you added a row for it, take that row out yourself.
```

A line with `kept` names a file that you changed. It stays yours. A line with `gone already` names a file that is not there any more.

Did you rename the folder? Then `remove` stops: give the folder its old name back, and run the command again.

Take out of `AGENTS.md` only the row that you added in step 6, and no other. Did you add none? Then change nothing. At the usual path, it is:

```text
| Picture, sound, 3D model or other file that the game loads | `assets/`, in the folder of its type |
```

If you changed it, run:

```shell
git add AGENTS.md
```

This prints nothing.

Does a page that stays link to one that is gone? Take that link out, and run `git add` with the name of the page that stays.

Check the result:

```shell
git status --short --untracked-files=no
```

You see `D`, for deleted, before each file that was removed and before the note, and `M` before each file that you changed here.

Then:

```shell
git commit -m "Remove the files of assets-game"
```

Files in `.parts/` are notes of what you took. No credit needed ([MIT-0](../../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
