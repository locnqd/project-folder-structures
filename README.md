# template-draft

Starting structures for projects. Take a whole kind of project or a single part. To add a part, you paste a few commands, and the files are yours.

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
        py.typed
    tests/
        test_examples.py         example
        test_package.py          first-test
    .gitignore
    .python-version
    AGENTS.md                    agents-file
    pyproject.toml
    README.md
    uv.lock
```
<!-- end of tree -->

## Start a new project

<!-- kinds: written by tools/build.py -->
| People get | Open |
|---|---|
| An app that keeps running, and you put **one** part online | [Next.js](kinds/app-nextjs.md) |
| An app that keeps running, and you put **two** parts online, each on its own: a web page and an API | [Vite with React and FastAPI](kinds/app-web-api.md) |
| A library or a command-line tool | [Go](kinds/package-go.md), [Python](kinds/package-python.md), [TypeScript](kinds/package-typescript.md) |
| **Many small things** of one sort, such as skills or prompts, and people take single ones | [Collection](kinds/collection.md) |
| The **answer** to a question, with the sources that show it | [Research](kinds/research.md) |
<!-- end of kinds -->

**For an app, one question: how many parts do you deploy on their own?** To deploy is to put online. The files tell you:

- **One part:** one `package.json` at the top holds all of it, the pages and what runs on the server.
- **Two parts:** the web page has a `package.json` in its own folder, and beside it the API has a `pyproject.toml` in another. You need this if your server code is Python.

No part is required. Each page shows all folders first, and you leave out what you do not want.

## Parts

Add one of these to a project that you already have. If you have an `AGENTS.md`, some parts add a row to it. Each part also puts a small note into `.parts/`.

<!-- parts: written by tools/build.py -->
| Part | What you get | Creates | Also |
|---|---|---|---|
| [`agent-limits`](parts/agent-limits/README.md) | A short section in `AGENTS.md` that says what coding agents may not do without your yes. | a section in `AGENTS.md` | Changes `AGENTS.md`. |
| [`agents-file`](parts/agents-file/README.md) | One page that tells coding agents and new people your commands and where new things go. | `AGENTS.md` |  |
| [`api-types`](parts/api-types/README.md) | `web/` gets its types from `api/`, and `ci` fails when they differ. | `api/routers/health.py`<br>`web/api-types/.gitignore`<br>`web/api-types/package.json`<br>`web/api-types/types.js`<br>`web/api-types/package-lock.json`<br>`web/api-types/api.d.ts` | Changes `api/main.py`, `web/vite.config.ts` and `AGENTS.md`. Installs packages. |
| [`benchmark-folders`](parts/benchmark-folders/README.md) | Three folders for a comparison that others can repeat: the tasks, the systems that are compared, and the results. A result can then no longer hide in the task that it belongs to. [MLPerf](https://github.com/mlcommons/inference/blob/master/tools/submission/submission_structure.md) keeps systems and results apart in the same way. | `results/README.md`<br>`systems/README.md`<br>`tasks/README.md` | Changes `AGENTS.md`. |
| [`changelog`](parts/changelog/README.md) | `CHANGELOG.md` tells your users what changed, and `docs/dev/releasing.md` says how to release. Nothing is published by itself. | `CHANGELOG.md`<br>`docs/dev/releasing.md` |  |
| [`ci`](parts/ci/README.md) | GitHub tests every pull request, a change that somebody proposes, and every push to your main branch. This is called CI. | `.github/workflows/check.yml` | Installs a test tool, if you have none. |
| [`code-by-feature`](parts/code-by-feature/README.md) | One place for each thing that your app does: its code and tests stay together. The folders have a short `README.md` each and hold no code. | FastAPI:<br>`features/README.md`<br>`features/__init__.py`<br>`shared/README.md`<br>`shared/__init__.py`<br>Next.js:<br>`features/README.md`<br>`shared/README.md`<br>Vite with React:<br>`src/features/README.md`<br>`src/shared/README.md` | Changes `AGENTS.md`. |
| [`code-folders`](parts/code-folders/README.md) | Folders with a short `README.md` each, which says what belongs there. They hold no code. | FastAPI:<br>`models/README.md`<br>`models/__init__.py`<br>`routers/README.md`<br>`routers/__init__.py`<br>`services/README.md`<br>`services/__init__.py`<br>Next.js:<br>`app/api/README.md`<br>`components/README.md`<br>`lib/README.md`<br>Vite with React:<br>`src/components/README.md`<br>`src/lib/README.md`<br>`src/pages/README.md` | Changes `AGENTS.md`. |
| [`code-ports-adapters`](parts/code-ports-adapters/README.md) | For FastAPI: the rules of your app stay apart from its database and other outside services, so you can exchange one, or test the rules without it. The folders have a short `README.md` each and hold no code. | `adapters/README.md`<br>`adapters/__init__.py`<br>`core/README.md`<br>`core/__init__.py`<br>`ports/README.md`<br>`ports/__init__.py` | Changes `AGENTS.md`. |
| [`collection-readme`](parts/collection-readme/README.md) | The front page of a collection on GitHub: what it is, a table of what is in it, and how to take one. | `README.md` |  |
| [`contributing`](parts/contributing/README.md) | `CONTRIBUTING.md` tells other people how to set up your project, test it and send a change. | `CONTRIBUTING.md` |  |
| [`data-folders`](parts/data-folders/README.md) | Two folders that keep original data separate from data made by a script, so that nobody has to guess which file is the original. After [Cookiecutter Data Science](https://cookiecutter-data-science.drivendata.org/). | `data/processed/README.md`<br>`data/raw/README.md` | Changes `AGENTS.md`. |
| [`decisions`](parts/decisions/README.md) | One short page per decision that somebody will question later. | `docs/decisions/README.md` | Changes `AGENTS.md`. |
| [`docs-dev`](parts/docs-dev/README.md) | A folder for pages that help people and agents change your project. Its `README.md` says where each kind of page goes and how to name it. | `docs/dev/README.md` | Changes `AGENTS.md`. |
| [`docs-dev-diataxis`](parts/docs-dev-diataxis/README.md) | Four folders in `docs/dev/` for people who change your project: lessons, steps, facts and explanations, instead of one pile of pages. The method is [Diátaxis](https://diataxis.fr/). | `docs/dev/explanation/README.md`<br>`docs/dev/how-to/README.md`<br>`docs/dev/reference/README.md`<br>`docs/dev/tutorials/README.md` | Changes `AGENTS.md`. |
| [`docs-map`](parts/docs-map/README.md) | One page that says which folder in `docs/` a page goes in, by who reads it. It is right with any of the folders, or none. | `docs/README.md` | Changes `AGENTS.md`. |
| [`docs-product`](parts/docs-product/README.md) | One page that says who your project is for, which problem it solves and what it will not do. An agent can check a wish against it before it builds. | `docs/product/README.md` | Changes `AGENTS.md`. |
| [`docs-user`](parts/docs-user/README.md) | A folder for pages that help people use your project. Its `README.md` says where each kind of page goes and how to name it. | `docs/user/README.md` | Changes `AGENTS.md`. |
| [`docs-user-diataxis`](parts/docs-user-diataxis/README.md) | Four folders in `docs/user/` for people who use your project: lessons, steps, facts and explanations, instead of one pile of pages. The method is [Diátaxis](https://diataxis.fr/). | `docs/user/explanation/README.md`<br>`docs/user/how-to/README.md`<br>`docs/user/reference/README.md`<br>`docs/user/tutorials/README.md` | Changes `AGENTS.md`. |
| [`e2e`](parts/e2e/README.md) | A test that starts the whole app, opens it in a real browser and looks for errors. This is called an end-to-end test, or e2e. | Next.js:<br>`e2e/start.e2e.ts`<br>`playwright.config.ts`<br>Vite and FastAPI:<br>`web/e2e/start.e2e.ts`<br>`web/playwright.config.ts` | Changes `AGENTS.md`. Installs packages. |
| [`env-example`](parts/env-example/README.md) | `.env.example` lists the settings of your project without their secret values, and Git ignores your own `.env`. | `.env.example` | Changes `.gitignore`. |
| [`example`](parts/example/README.md) | A small example for the people who use your code. Your tests run it, so you see when it no longer works. | Go:<br>`example_test.go`<br>Python:<br>`examples/quickstart.py`<br>`tests/test_examples.py`<br>TypeScript:<br>`examples/quickstart.ts`<br>`tests/examples.test.ts` | Installs a test tool, if you have none. |
| [`experiments`](parts/experiments/README.md) | A folder for what you measure or try yourself, one folder for each trial with its results beside it. No run overwrites an earlier one: each has a folder with its day, as in [William Noble's guide](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1000424). | `experiments/README.md` | Changes `AGENTS.md`. |
| [`first-test`](parts/first-test/README.md) | A small test that passes at once. It loads your code. | FastAPI:<br>`conftest.py`<br>`tests/test_main.py`<br>Go:<br>`first_test.go`<br>Next.js:<br>`tests/page.test.tsx`<br>`vitest.config.mts`<br>Python:<br>`tests/test_package.py`<br>TypeScript:<br>`tests/package.test.ts`<br>Vite with React:<br>`src/App.test.tsx` | Installs a test tool, if you have none. |
| [`gitignore`](parts/gitignore/README.md) | Keeps installed packages, build results and settings with passwords out of Git, also for everybody who gets a copy of your project. | `.gitignore` |  |
| [`issue-forms`](parts/issue-forms/README.md) | Two forms on GitHub, one for bugs and one for ideas, that ask for what you need to know. | `.github/ISSUE_TEMPLATE/bug.yml`<br>`.github/ISSUE_TEMPLATE/config.yml`<br>`.github/ISSUE_TEMPLATE/idea.yml` |  |
| [`operations`](parts/operations/README.md) | One page for the person who runs your app: start, stop, read the logs, go back and ask for help. | `docs/operations/run.md` | Changes `AGENTS.md`. |
| [`operations-pages`](parts/operations-pages/README.md) | Two folders for an app that several people keep running: the steps for each job or failure, and a report on each outage. They replace one page that holds everything. The reports are what Google calls [postmortems](https://sre.google/sre-book/postmortem-culture/). | `docs/operations/postmortems/README.md`<br>`docs/operations/runbooks/README.md` | Changes `AGENTS.md`. |
| [`reading-notes`](parts/reading-notes/README.md) | A folder with one file for each source that you read in depth, when one row in `sources.md` is not enough space. What a source says stays apart from what you conclude. The idea is that of [child notes in Zotero](https://www.zotero.org/support/notes). | `notes/README.md` | Changes `AGENTS.md`. |
| [`research-notes`](parts/research-notes/README.md) | The question with the answer so far, what you found and how sure it is, and where it comes from. | `README.md`<br>`findings.md`<br>`sources.md` | Changes `AGENTS.md`. |
| [`scripts-folder`](parts/scripts-folder/README.md) | `scripts/` keeps your helper scripts in one place, with a table that says what each one does and how to run it. | `scripts/README.md` | Changes `AGENTS.md`. |
| [`security-policy`](parts/security-policy/README.md) | `SECURITY.md` tells people how to report a security hole in private and what happens next. | `SECURITY.md` |  |
| [`skills-folder`](parts/skills-folder/README.md) | The folder `skills/`, with a page that says where a skill lies, what it consists of and how to name it, after the rules of [Agent Skills](https://agentskills.io/specification). | `skills/README.md` |  |
| [`tests-by-kind`](parts/tests-by-kind/README.md) | Keeps fast tests of one piece of code apart from slower tests of several pieces together, so you can run the fast ones alone. The folders have a short `README.md` each and hold no test. | FastAPI:<br>`tests/__init__.py`<br>`tests/integration/README.md`<br>`tests/integration/__init__.py`<br>`tests/unit/README.md`<br>`tests/unit/__init__.py`<br>Next.js:<br>`tests/integration/README.md`<br>`tests/unit/README.md`<br>Python:<br>`tests/__init__.py`<br>`tests/integration/README.md`<br>`tests/integration/__init__.py`<br>`tests/unit/README.md`<br>`tests/unit/__init__.py`<br>TypeScript:<br>`tests/integration/README.md`<br>`tests/unit/README.md` | Changes `AGENTS.md`. Installs a test tool, if you have none. |
| [`text-check`](parts/text-check/README.md) | Finds dead links between your own Markdown files, and skills that agents cannot load. It fits any project, also one with code. You can run it, and GitHub does so for each pull request and each push to your main branch. | `.github/workflows/text.yml`<br>`tests/check-text.sh` | Changes `AGENTS.md`. |
| [`work-tracker`](parts/work-tracker/README.md) | `work/` has one file for each piece of work: its goal, who has it and the next step. People and agents see what is going on without another service. | `work/README.md`<br>`work/archive/README.md`<br>`work/items/README.md` | Changes `AGENTS.md`. |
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
- Git never overwrites a file of yours when you add a part. It refuses the part.
- Later steps install packages and run code, also code of the part. The page names each file that they write, or lets Git show it.
- Your project does not depend on this repository afterwards.
- Every Monday all commands run on Windows, macOS and Linux. [See when they last passed](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).

## Use it freely

The [licence](LICENSE) is MIT-0. No credit needed.

## Change this collection

You need Python 3.11 or newer.

| To | Do |
|---|---|
| Change a part | Edit `parts/<part>/part.toml` and its files, `git add` them, run `python3 tools/build.py` |
| Add a language | Write `ecosystems/<name>.toml` and a folder `files-<name>/` in `first-test`, `example` and, if the starter writes no `.gitignore`, `gitignore`. `git add` them, then run `python3 tools/build.py` |
| Try all pages | Commit first, then run `python3 tests/try_pages.py bash false`. For one kind only, add `kinds choices` and the name of its file in `kinds/`, such as `app` |
| Try the page writer | Run `python3 -m unittest tests/test_report.py tests/test_pages.py` |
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
3. In the new `part.toml`, write your own words and `meetings` in place of `decisions`.
4. For new projects too, add `"meetings"` to `listed` or `after` in `kinds/package.toml`, `kinds/app.toml` or `kinds/app-web-api.toml`.
5. Run `git add parts/meetings`, then `python3 tools/build.py`. It writes the page `parts/meetings/README.md` and puts the folder into the trees.
