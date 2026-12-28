# template-draft

Folders for your project, already well arranged, so that you, other people and coding agents find things quickly. Take the whole frame for one kind of project, or a single part. To add a part, you paste a few commands, and the files are yours.

**This is a draft.** It will change.

A finished project looks like this. It is a Python package. Each name on the right is a part of this collection, and you choose the parts. The rest comes from the official starter.

<!-- tree: written by tools/build.py -->
```text
my-project/
    .github/workflows/check.yml  ci
    .parts/                      notes on the parts you took
    examples/quickstart.py       example
    src/my_project/
        __init__.py
        py.typed                 in a library
    tests/
        test_examples.py         example
        test_package.py          first-test
    .gitignore
    .python-version
    AGENTS.md                    agents-file
    pyproject.toml
    README.md                    not with --no-readme
    uv.lock                      once a package is installed
```
<!-- end of tree -->

## Start a new project

<!-- kinds: written by tools/build.py -->
| People get | Open |
|---|---|
| An app that keeps running, and you put **one** part online | [Next.js](kinds/app-nextjs.md) |
| An app that keeps running, and you put **two** parts online, each on its own: a web page and an API | [Vite with React and FastAPI](kinds/app-web-api.md) |
| A **backend** alone: a program that waits for requests from other programs and answers them (an API), with no web page of its own | [FastAPI](kinds/backend-fastapi.md), [Go](kinds/backend-go.md) |
| **Several** packages or programs that share code | [Python with uv](kinds/monorepo.md) |
| A library or a command-line tool | [Go](kinds/package-go.md), [Python](kinds/package-python.md), [Rust](kinds/package-rust.md), [TypeScript](kinds/package-typescript.md) |
| A **service**: a program that runs on by itself in the background, such as a bot, or a worker that does jobs one after the other | [Python](kinds/service-python-app.md), [Go](kinds/service-go.md) |
| **Many small things** of one sort, such as skills or prompts, and people take single ones | [Collection](kinds/collection.md) |
| A **game with an engine of your own**: you also write the code that draws, plays sound and reads keys | [Rust](kinds/engine-rust.md) |
| The **answer** to a question, with the sources that show it | [Research](kinds/research.md) |
<!-- end of kinds -->

**First question: one project, or several that share code?** If two or more packages or programs need the same code of yours, take **Several packages or programs that share code**. All else is one project, also an app with a web page and an API.

**For an app, one question: how many parts do you deploy on their own?** To deploy is to put online. The files tell you:

- **One part:** one `package.json` at the top holds all of it, the pages and what runs on the server.
- **Two parts:** the web page has a `package.json` in its own folder, and beside it the API has a `pyproject.toml` in another. You need this if your app has a web page and its server code is Python.

No part is required. Each page shows all folders first, and you leave out what you do not want.

**Something else?** Begin with the tool or guide of its makers. Then add [single parts](#parts):

- **A game:** the editor of your engine makes the project. For the folders, see the guide of [Godot](https://docs.godotengine.org/en/stable/tutorials/best_practices/project_organization.html) or [Unity](https://unity.com/how-to/organizing-your-project). These fit afterwards: [`assets-game`](parts/assets-game/README.md) for the pictures and sounds that the game loads, [`assets-source`](parts/assets-source/README.md) for the files that artists edit, `docs-product`, `decisions`, `docs-dev`, `issue-forms`.
- **An app for phones or computers:** use the starter of one of these tools. These fit afterwards: [`assets-app`](parts/assets-app/README.md) for the pictures, icons and fonts that the app shows, `docs-user`, `docs-product`, `decisions`, `issue-forms`.
  - Computers: [Electron](https://www.electronjs.org/docs/latest/tutorial/tutorial-first-app) or [Tauri](https://v2.tauri.app/start/create-project/): a desktop app whose screens you build like web pages; for Tauri you also [install Rust](https://v2.tauri.app/start/prerequisites/). [Xcode](https://developer.apple.com/documentation/xcode/creating-an-xcode-project-for-an-app) makes apps for the Mac and runs only on a Mac.
  - Phones: [Expo](https://docs.expo.dev/get-started/create-a-project/) for Android and iPhone with React, [Android Studio](https://developer.android.com/studio/projects/create-project) for Android, [Xcode](https://developer.apple.com/documentation/xcode/creating-an-xcode-project-for-an-app) for iPhone.
  - The same code for phones and computers: [Flutter](https://docs.flutter.dev/reference/create-new-app).
  - To build an app for the iPhone on your own computer, you need a Mac. If you use Expo, [its servers can build your iPhone app](https://docs.expo.dev/build/introduction/) without a Mac. To install that build on an iPhone, you need a [paid Apple Developer account](https://docs.expo.dev/build/internal-distribution/).
- **Infrastructure, such as servers described in files:** follow the guide of [Terraform](https://developer.hashicorp.com/terraform/language/style) or [OpenTofu](https://opentofu.org/docs/language/modules/develop/structure/). These fit afterwards: `docs-dev`, `decisions`, `operations-pages`, `agent-limits`.

## Parts

Add one of these to a project that you already have. If you have an `AGENTS.md`, some parts add a row to it. A part with files of its own also puts a small note into `.parts/`, if you take all of them. Where a page lets you choose the path, a script of this collection, [`part.sh`](part.sh), adds the files. It writes the note also when you have some of them already.

<!-- parts: written by tools/build.py -->
### Code and tests

| Part | What you get | Creates | Also |
|---|---|---|---|
| [`api-types`](parts/api-types/README.md) | `web/` gets its types from `api/`, and `ci` fails when they differ. | `api/routers/health.py`<br>`web/api-types/` | Changes `api/main.py`, `web/vite.config.ts` and `AGENTS.md`. Installs packages. |
| [`ci`](parts/ci/README.md) | GitHub tests every pull request, a change that somebody proposes, and every push to your main branch. | `.github/workflows/check.yml` | Installs a test tool, if you have none. |
| [`code-by-feature`](parts/code-by-feature/README.md) | One place for each thing that your app does: its code and tests stay together. | By language, such as<br>`features/`<br>`shared/` | Changes `AGENTS.md`. |
| [`code-folders`](parts/code-folders/README.md) | Folders for your code, each with a short `README.md` that says what belongs there. | By language, such as<br>`models/`<br>`routers/`<br>`services/` | Changes `AGENTS.md`. |
| [`code-ports-adapters`](parts/code-ports-adapters/README.md) | For FastAPI: the rules of your app stay apart from its database and other outside services, so you can exchange one, or test the rules without it. | `adapters/`<br>`core/`<br>`ports/` | Changes `AGENTS.md`. |
| [`deploy`](parts/deploy/README.md) | A folder for the files that put your program online. | `deploy/`, or your path | Changes `AGENTS.md`. |
| [`e2e`](parts/e2e/README.md) | A test that starts the whole app, opens it in a real browser and looks for errors. | By language, such as<br>`e2e/start.e2e.ts`<br>`playwright.config.ts` | Changes `AGENTS.md`. Installs packages. |
| [`env-example`](parts/env-example/README.md) | `.env.example` lists the settings of your project without their secret values, and Git ignores your own `.env`. | `.env.example` | Changes `.gitignore`. |
| [`example`](parts/example/README.md) | A small example for the people who use your code. | By language, such as<br>`example_test.go` | Installs a test tool, if you have none. |
| [`first-test`](parts/first-test/README.md) | A small test that passes at once. | By language, such as<br>`conftest.py`<br>`tests/test_main.py` | Installs a test tool, if you have none. |
| [`gitignore`](parts/gitignore/README.md) | Keeps files such as build results and settings with passwords out of Git, also for everybody who gets a copy of your project. | `.gitignore` |  |
| [`handlers-folder`](parts/handlers-folder/README.md) | For a service in Python: a folder `handlers/` for what your program does when a message or an event comes in, with a short `README.md`. | `handlers/README.md` | Changes `AGENTS.md`. |
| [`jobs-folder`](parts/jobs-folder/README.md) | For a service in Python: a folder `jobs/` for what your program does at a time of its own, such as every hour, with a short `README.md`. | `jobs/README.md` | Changes `AGENTS.md`. |
| [`queries`](parts/queries/README.md) | A folder for the SQL files of your program, one query in each. | `queries/`, or your path | Changes `AGENTS.md`. |
| [`scripts-folder`](parts/scripts-folder/README.md) | `scripts/` keeps your helper scripts in one place, with a table that says what each one does and how to run it. | `scripts/README.md` | Changes `AGENTS.md`. |
| [`services-folder`](parts/services-folder/README.md) | For a service in Python: a folder `services/` for the work of your program, with a short `README.md`. | `services/README.md` | Changes `AGENTS.md`. |
| [`tests-by-kind`](parts/tests-by-kind/README.md) | Keeps fast tests of one piece of code apart from slower tests of several pieces together, so you can run the fast ones alone. | `tests/integration/README.md`<br>`tests/unit/README.md` | Changes `AGENTS.md`. |
| [`workspace-folders`](parts/workspace-folders/README.md) | `packages/` for code that others use and `apps/` for programs, each with a short `README.md` that says what belongs there. | `apps/README.md`<br>`packages/README.md` | Changes `AGENTS.md`. |

### Documentation

| Part | What you get | Creates | Also |
|---|---|---|---|
| [`decisions`](parts/decisions/README.md) | One short page per decision that somebody will question later. | `docs/decisions/README.md` | Changes `AGENTS.md`. |
| [`docs-dev`](parts/docs-dev/README.md) | A folder for pages that help people and agents change your project. | `docs/dev/README.md` | Changes `AGENTS.md`. |
| [`docs-dev-diataxis`](parts/docs-dev-diataxis/README.md) | Four folders in `docs/dev/` for people who change your project: lessons, steps, facts and explanations, instead of one pile of pages. | `docs/dev/explanation/README.md`<br>`docs/dev/how-to/README.md`<br>`docs/dev/reference/README.md`<br>`docs/dev/tutorials/README.md` | Changes `AGENTS.md`. |
| [`docs-map`](parts/docs-map/README.md) | One page that says which folder in `docs/` a page goes in, by who reads it. | `docs/README.md` | Changes `AGENTS.md`. |
| [`docs-product`](parts/docs-product/README.md) | One page that says who your project is for, which problem it solves and what it will not do. | `docs/product/README.md` | Changes `AGENTS.md`. |
| [`docs-user`](parts/docs-user/README.md) | A folder for pages that help people use your project. | `docs/user/README.md` | Changes `AGENTS.md`. |
| [`docs-user-diataxis`](parts/docs-user-diataxis/README.md) | Four folders in `docs/user/` for people who use your project: lessons, steps, facts and explanations, instead of one pile of pages. | `docs/user/explanation/README.md`<br>`docs/user/how-to/README.md`<br>`docs/user/reference/README.md`<br>`docs/user/tutorials/README.md` | Changes `AGENTS.md`. |
| [`operations`](parts/operations/README.md) | One page for the person who runs your app: start, stop, read the logs, go back and ask for help. | `docs/operations/run.md` | Changes `AGENTS.md`. |
| [`operations-pages`](parts/operations-pages/README.md) | Two folders for an app that several people keep running: the steps for each job or failure, and a report on each outage. | `docs/operations/postmortems/README.md`<br>`docs/operations/runbooks/README.md` | Changes `AGENTS.md`. |
| [`text-check`](parts/text-check/README.md) | Finds dead links between your own Markdown files, and skills that agents cannot load. | `.github/workflows/text.yml`<br>`tests/check-text.sh` | Changes `AGENTS.md`. |

### Research, data and collections

| Part | What you get | Creates | Also |
|---|---|---|---|
| [`benchmark-folders`](parts/benchmark-folders/README.md) | Three folders for a comparison that others can repeat: the tasks, the systems that are compared, and the results. | `results/README.md`<br>`systems/README.md`<br>`tasks/README.md` | Changes `AGENTS.md`. |
| [`collection-readme`](parts/collection-readme/README.md) | The front page of a collection on GitHub: what it is, a table of what is in it, and how to take one. | `README.md` |  |
| [`data-folders`](parts/data-folders/README.md) | Two folders that keep original data separate from data made by a script, so that nobody has to guess which file is the original. | `data/processed/README.md`<br>`data/raw/README.md` | Changes `AGENTS.md`. |
| [`experiments`](parts/experiments/README.md) | A folder for what you measure or try yourself, one folder for each trial with its results beside it. | `experiments/README.md` | Changes `AGENTS.md`. |
| [`reading-notes`](parts/reading-notes/README.md) | A folder with one file for each source that you read in depth, when one row in `sources.md` is not enough space. | `notes/README.md` | Changes `AGENTS.md`. |
| [`research-notes`](parts/research-notes/README.md) | The question with the answer so far, what you found and how sure it is, and where it comes from. | `README.md`<br>`findings.md`<br>`sources.md` | Changes `AGENTS.md`. |

### Coding agents

| Part | What you get | Creates | Also |
|---|---|---|---|
| [`agent-limits`](parts/agent-limits/README.md) | A short section in `AGENTS.md` that says what coding agents may not do without your yes. |  | Changes `AGENTS.md`. |
| [`agents-file`](parts/agents-file/README.md) | One page that tells coding agents and new people your commands and where new things go. | `AGENTS.md` |  |
| [`skills-folder`](parts/skills-folder/README.md) | The folder `skills/`, with a page that says where a skill lies, what it consists of and how to name it, after the rules of [Agent Skills](https://agentskills.io/specification). | `skills/README.md` |  |
| [`work-tracker`](parts/work-tracker/README.md) | `work/` has one file for each piece of work: its goal, who has it and the next step. | `work/README.md`<br>`work/archive/README.md`<br>`work/items/README.md` | Changes `AGENTS.md`. |

### Users and contributors

| Part | What you get | Creates | Also |
|---|---|---|---|
| [`changelog`](parts/changelog/README.md) | `CHANGELOG.md` tells your users what changed, and `docs/dev/releasing.md` says how to release. | `CHANGELOG.md`<br>`docs/dev/releasing.md` |  |
| [`contributing`](parts/contributing/README.md) | `CONTRIBUTING.md` tells other people how to set up your project, test it and send a change. | `CONTRIBUTING.md` |  |
| [`issue-forms`](parts/issue-forms/README.md) | Two forms on GitHub, one for bugs and one for ideas, that ask for what you need to know. | `.github/ISSUE_TEMPLATE/` |  |
| [`security-policy`](parts/security-policy/README.md) | `SECURITY.md` tells people how to report a security hole in private and what happens next. | `SECURITY.md` |  |

### Pictures, sounds and other assets

| Part | What you get | Creates | Also |
|---|---|---|---|
| [`assets-app`](parts/assets-app/README.md) | Folders for the pictures, icons and fonts that your app shows. | `src/assets/`, or your path | Changes `AGENTS.md`. |
| [`assets-game`](parts/assets-game/README.md) | Folders for the files that your game loads while it runs: pictures, 3D models, sounds, music, fonts and shaders. | `assets/`, or your path | Changes `AGENTS.md`. |
| [`assets-source`](parts/assets-source/README.md) | One folder for the files that artists edit, such as `.blend`, `.psd` or `.kra` files. | `assets-source/`, or your path | Changes `AGENTS.md`. |
<!-- end of parts -->

Take several at once:

<!-- sets: written by tools/build.py -->
- [Prepare a project for several coding agents](sets/agents.md): `agents-file`, `agent-limits`, `work-tracker` and `decisions`
- [Add a frame for your documentation](sets/docs.md): `docs-user`, `docs-dev`, `docs-product`, `decisions`, `operations` and `docs-map`
- [Add the pages that an open source project needs](sets/open-source.md): `contributing`, `security-policy` and `issue-forms`
<!-- end of sets -->

## With a coding agent

Copy one of these, change the first line and give it to your agent. For a new project, start the agent in the folder that holds your projects:

```text
Set up a new Python library called my-project, in a new folder inside this one.
Follow https://raw.githubusercontent.com/nguyenquocduyloc/template-draft/main/README.md
and its links. Read them with curl: search results can be old.
Show me the tree and the list of parts from the page, and wait for my choice.
Before I choose, create, download and install nothing.
Run the commands from the page. Do not write the files from memory.
Ask me for the words that replace FILL_ME_IN, until none is left.
Make the first commit as the page says. Ask me before any other commit.
Go on if the first check shows "fatal: not a git repository".
Apart from that, stop and tell me if a command does not show what the page says.
```

For a project that you already have, start it in that project:

```text
Add decision records to the project in this folder.
Follow https://raw.githubusercontent.com/nguyenquocduyloc/template-draft/main/README.md
and its links. Read them with curl: search results can be old.
Show me the parts that fit, with what each creates, changes and installs, and wait.
Before I choose, create, download and install nothing.
Run the commands from the page of each part. Do not write the files from memory.
Ask me for the words that replace FILL_ME_IN, until none is left.
Never overwrite or delete a file of mine. Ask me before you change one. Do not commit.
Stop and tell me if a command does not show what the page says.
```

## What is safe here

- Git adds a part as plain text files. You can read them first: each part's page links to them.
- Adding a part never overwrites a file of yours. Git refuses the part. Or, where you choose the path, `part.sh` leaves your file as it is and adds the others.
- `part.sh` is a short script that runs on your computer. You can read it first.
- Later steps install packages and run code, also code of the part. The page names each file that they write, or lets Git show it.
- Your project does not depend on this repository afterwards.
- Every Monday all commands run on Windows, macOS and Linux. [See when they last passed](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).

## Use it freely

The [licence](LICENSE) is MIT-0. No credit needed.

## Change this collection

You need Python 3.11 or newer.

| To | Do |
|---|---|
| Change a part | Edit `parts/<part>/part.toml` and its files, `git add` them, run `python3 tools/build.py`. A part with `[free]` in its `part.toml` goes to any path |
| Add a language | Write `ecosystems/<name>.toml` and a folder `files-<name>/` in `first-test`, `example` and, if the starter writes no `.gitignore`, `gitignore`. `git add` them, then run `python3 tools/build.py` |
| Try all pages | Commit first, then run `python3 tests/try_pages.py bash false`. For one kind only, add `kinds choices` and the name of its file in `kinds/`, such as `app`. For the pages where you choose the path, add `free` |
| Try the page writer | Run `python3 -m unittest tests/test_report.py tests/test_pages.py` |
| Try `part.sh` | Run `python3 -m unittest tests/test_part.py` |
| Check the workflows | Install [actionlint](https://github.com/rhysd/actionlint), then run `python3 tests/try_workflows.py` |

### Add a folder of your own

The part `decisions` is a good example. It is two files:

```text
parts/decisions/
    part.toml
    files/docs/decisions/README.md    a project gets it as docs/decisions/README.md
```

To offer a folder `docs/meetings/` in the same way:

1. Copy the two files to `parts/meetings/part.toml` and `parts/meetings/files/docs/meetings/README.md`.
2. In the new `README.md`, say in a few lines what belongs in the folder.
3. In the new `part.toml`, write your own words and `meetings` in place of `decisions`. `group` says under which heading of the list above it stands: `code`, `docs`, `research`, `agents`, `community` or `assets`.
4. For new projects too, add `"meetings"` to `listed` or `after` in `kinds/package.toml`, `kinds/monorepo.toml`, `kinds/app.toml`, `kinds/app-web-api.toml`, `kinds/backend.toml` or `kinds/service.toml`.
5. Run `git add parts/meetings`, then `python3 tools/build.py`. It writes the page `parts/meetings/README.md` and puts the folder into the trees.
