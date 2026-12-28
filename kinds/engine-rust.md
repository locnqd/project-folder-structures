<!-- Written by tools/build.py. Change kinds/engine.toml or ecosystems/, not this page. -->
# Start a new game with your own engine, in Rust

A game whose engine you write too: the engine is the code that draws, plays sound and reads keys. Both are in one Git repository, a library `engine` and a program `game` that uses it.

For a game in Godot or Unity, this is the wrong page: begin with a new project in their editor.

Already have a project? Take single parts from the [list](../README.md#parts). The commands work in PowerShell, bash and zsh.

**Coding agents:** show the user the tree and the list below and ask for the names of the project and the parts. Create, download and install nothing before the answer. Change only these names in the commands. Skip what is only for other parts. Stop if a command does not show what the page says. Ask for the words that fill the blanks. Commit only if the user told you to.

## Choose your parts

This comes out. `[x]`: a part that you get if you change nothing. `[ ]`: a part that you can add. After a folder, the box counts for all in it. No box: step 1 makes it.

```text
my-project/
    .github/workflows/check.yml  [x] ci
    .parts/                      notes on the parts you took
    assets/
        fonts/README.md          [x] assets-game
        models/README.md         [x] assets-game
        music/README.md          [x] assets-game
        shaders/README.md        [x] assets-game
        sounds/README.md         [x] assets-game
        textures/README.md       [x] assets-game
        README.md                [x] assets-game
    assets-source/               [ ] assets-source
    docs/
        decisions/README.md      [ ] decisions
        dev/README.md            [x] docs-dev
        user/README.md           [ ] docs-user
    engine/
        src/lib.rs
        Cargo.toml
    game/
        src/main.rs
        Cargo.toml
    .gitignore                   [x] gitignore
    AGENTS.md                    [x] agents-file
    Cargo.lock
    Cargo.toml
```

The parts with a tick are in the commands below. No part is required. If you take none, skip steps 2 to 5.

- [x] [`agents-file`](../parts/agents-file/rust.md): One page that tells coding agents and new people your commands and where new things go.
- [x] [`ci`](../parts/ci/rust.md): GitHub tests every pull request, a change that somebody proposes, and every push to your main branch.
- [x] [`gitignore`](../parts/gitignore/rust.md): Keeps files such as build results and settings with passwords out of Git, also for everybody who gets a copy of your project.
- [x] [`docs-dev`](../parts/docs-dev/README.md): A folder for pages that help people and agents change your project.
- [x] [`assets-game`](../parts/assets-game/README.md): Folders for the files that your game loads while it runs: pictures, 3D models, sounds, music, fonts and shaders.
- [ ] [`docs-user`](../parts/docs-user/README.md): A folder for pages that help people use your project.
- [ ] [`decisions`](../parts/decisions/README.md): One short page per decision that somebody will question later.

After step 7 you can add these, or others from the [list](../README.md#parts), each from its own page:

- [ ] [`assets-source`](../parts/assets-source/README.md): Working files of artists. You choose its path.

## Before you start

- `git --version` shows a version number. Git keeps the history of your files.
- `cargo --version` shows 1.84 or a higher number. Cargo builds and tests Rust code, and comes with it. Missing, or older? [Install Rust](https://rust-lang.org/tools/install), or run `rustup update stable`.

## 1. Create the project

Open a terminal, the window where you type commands. Go to the folder with your projects. It must not be inside another project or a Git repository, a folder with a history:

```shell
git rev-parse --show-toplevel
```

Go on if you see `fatal: not a git repository`. Stop if you see the name of a folder, and go to another one.

Look for a Rust project in the folders above. It would take your new one in:

```shell
cargo locate-project --workspace
```

Go on if you see `or any parent directory`. Stop if you see the name of a file, and go to a folder outside that project.

Make a new folder, with the name of your project instead of `my-project`. Write a name without spaces. Keep the names `engine` and `game` in the commands below.

```shell
mkdir my-project
```

**Stop if you see an error:** the name is taken. Choose another.

Go into it, and stay there:

```shell
cd my-project
```

Make it a Git repository:

```shell
git init
```

You see `Initialized empty Git repository`.

Make the file `Cargo.toml` in this folder, with a text editor, and put these two lines into it. They say that the packages in this folder belong together, which Cargo calls a workspace:

```text
[workspace]
resolver = "3"
```

Look that Cargo reads the file:

```shell
cargo locate-project --workspace
```

You see `Cargo.toml"}`. **Stop if you see an error:** the file has another name, such as `Cargo.toml.txt`, or other lines.

Make the engine as a library, which is code that another program uses:

```shell
cargo new engine --lib
```

You see `as member of workspace`.

Make the game, the program:

```shell
cargo new game
```

You see `as member of workspace`.

Let the game use the engine:

```shell
cargo add -p game --path engine
```

You see `Adding engine`.

- The game uses the engine, and the engine never uses the game.
- A shader that the engine cannot do without belongs into `engine/`, built into the program with `include_str!` or `include_bytes!`.
- Your code finds `assets/` from its program file, not from the folder where you start it: `assets/README.md`, if you have it, says how.
- To send the game to somebody, run `cargo build --release`. Put the program from `target/release/` and the whole folder `assets/` side by side.

## 2. Download the parts next to your project

```shell
git clone https://github.com/nguyenquocduyloc/template-draft ../template-draft
```

If it says `already exists`, write any name that is not taken yet, such as `../template-draft-2`, here and in all later commands.

## 3. See what will be added

**You choose the part names, the same here and in step 4.** Delete those you do not take, and add others that you take. Skip the command of a part that you do not take, and a command that has no name left.

This looks whether the files fit, and changes nothing:

```shell
git --git-dir=.git apply --index --check ../template-draft/patches/rust/agents-file.patch ../template-draft/patches/rust/ci.patch ../template-draft/patches/rust/gitignore.patch ../template-draft/patches/docs-dev.patch
```

This prints nothing.

This shows them, and changes nothing:

```shell
git --git-dir=.git apply --check --summary ../template-draft/patches/rust/agents-file.patch ../template-draft/patches/rust/ci.patch ../template-draft/patches/rust/gitignore.patch ../template-draft/patches/docs-dev.patch
```

You see:

```text
 create mode 100644 .parts/agents-file.toml
 create mode 100644 AGENTS.md
 create mode 100644 .github/workflows/check.yml
 create mode 100644 .parts/ci.toml
 create mode 100644 .gitignore
 create mode 100644 .parts/gitignore.toml
 create mode 100644 .parts/docs-dev.toml
 create mode 100644 docs/dev/README.md
```

- To add one, open its page to see what it needs. Then put a space and its name at the end of both commands:

  ```text
  ../template-draft/patches/docs-user.patch
  ../template-draft/patches/decisions.patch
  ```

Only with `assets-game`: this changes nothing. The script [`part.sh`](../part.sh) adds this part. The last word is its folder:

```shell
git -c alias.part='!sh ../template-draft/part.sh' part look assets-game assets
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

**Stop if you see `error`, or no list.** See [If something goes wrong](#if-something-goes-wrong).

## 4. Add the files

```shell
git --git-dir=.git apply --index ../template-draft/patches/rust/agents-file.patch ../template-draft/patches/rust/ci.patch ../template-draft/patches/rust/gitignore.patch ../template-draft/patches/docs-dev.patch
```

This prints nothing.

Only with `assets-game`: it ends with `Now run git commit`. Wait with that until step 7.

```shell
git -c alias.part='!sh ../template-draft/part.sh' part add assets-game assets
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
Added. The note is .parts/assets-game.assets.toml. Now run `git commit`.
```

## 5. Fill in the blanks

Only with `agents-file`: some words only you know. This shows where they belong:

```shell
git grep FILL_ME_IN
```

Replace each `FILL_ME_IN` and the hint in brackets after it with your own words. Repeat the command until it prints nothing.

Only with `ci`: if your main branch is not called `main` or `master`, write its name into `.github/workflows/check.yml`.

Only with `agents-file`, and with `docs-dev`, `docs-user`, `decisions` or `assets-game`: in `AGENTS.md`, add the rows for the parts that you took at the end of the table under "Where new things go":

```text
| A page for people who change the project | `docs/dev/`, see its README |
| A page for people who use the project | `docs/user/`, see its README |
| A choice that somebody will question later | `docs/decisions/`, see its README |
| Picture, sound, 3D model or other file that the game loads | `assets/`, in the folder of its type |
```

Only with `agents-file`: in `AGENTS.md`, put these rows in the place of the rows from "Install" to "Build" in the table under "Commands":

```text
| Install | `cargo fetch` |
| Start | `cargo run -p game` |
| Test | `cargo test --workspace` |
| Check | `cargo clippy --workspace --all-targets -- --deny warnings` |
| Build | `cargo build --workspace` |
```

Only with `agents-file`: in `AGENTS.md`, put these rows in the place of the rows from "Code" to "Runnable example" in the table under "Where new things go":

```text
| Code of the engine: what draws, plays sound and reads keys | `engine/src/`. It never uses code of the game |
| Code of the game | `game/src/`. It uses the engine |
| Test, if no other row fits | At the end of the file with the code. `engine/tests/NAME.rs` for a test that uses the engine from outside, as the game does |
| Runnable example of the engine | `engine/examples/EXAMPLE_NAME.rs`. Run it with `cargo run -p engine --example EXAMPLE_NAME` |
```

## 6. Check the result

Check it:

```shell
cargo test --workspace
```

It ends without an error.

Start the game:

```shell
cargo run -p game
```

You see `Hello, world!`. Cargo may warn that `engine` is not used: your game does not call it yet.

Look for common mistakes with Clippy, as the check on GitHub does:

```shell
cargo clippy --workspace --all-targets --locked -- --deny warnings
```

You see `Finished`.

Your project is ready.

## 7. Save your first commit

Only without `gitignore`: add this at the end of `.git/info/exclude`, Git's private list. It stays on this computer, and copies of your project do not get it:

```text
/target/
# The list of the exact packages: Git must keep it, also if your list for all projects leaves it out
!/Cargo.lock
.env
.env.*
!.env.example
# Private keys
*.pem
*.key
```

These hold what Cargo builds. This shows each name that Git leaves out:

```shell
git check-ignore target/
```

You see:

```text
target/
```

**Stop if a name is missing,** and add it to `.gitignore`.

A commit is a state that you can go back to. This lists its files:

```shell
git status --short --untracked-files=all
```

**Stop if you see a file that Git must not keep,** such as `.env` or a private key, often a file `*.pem` or `*.key`. Move a private key out of the folder of your project. Write the name of any other such file into `.gitignore`.

Choose them all:

```shell
git add --all
```

Save them:

```shell
git commit -m "Start the project"
```

## If something goes wrong

- `already exists`: you did step 4 before.
- `'--index' outside a repository`: you are not in the top folder of your project.
- `error` only in step 4: some files may be missing. Start over.
- A line that begins with `stop:` comes from the script `part.sh`, and says what to do.
- To start over, begin at step 1 with another name.

To add or remove a part later, open its page. Files in `.parts/` are only notes of what you took. No credit needed ([MIT-0](../LICENSE)). Tested every Monday on Windows, macOS and Linux: [last pass](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).
