# template-draft

Starting structures for projects. Take a whole kind of project or a single part. To add parts you need only Git: you paste a few commands, and the files are yours.

**This is a draft.** It is being tried out and will change.

## Start a new project

<!-- kinds: written by tools/build.py -->
| You want to build | Open |
|---|---|
| An app that keeps running, and you put **one** part online | [Next.js](kinds/app-nextjs.md) |
| An app that keeps running, and you put **two** parts online, each on its own: a web page and an API | [Vite with React and FastAPI](kinds/app-web-api.md) |
| A library or a command-line tool | [Python](kinds/package-python.md), [TypeScript](kinds/package-typescript.md) |
<!-- end of kinds -->

**For an app, one question: how many parts do you deploy on their own?** To deploy is to put online. The files tell you:

- **One part:** one `package.json` at the top holds all of it, the pages and what runs on the server.
- **Two parts:** the web page has a `package.json` in its own folder, and beside it the API has a `pyproject.toml` in another. You need this if your server code is Python.

No part is required. Each page has a list, and you leave out what you do not want.

## Parts

Add one of these to a project that you already have:

<!-- parts: written by tools/build.py -->
| Part | What you get | Files |
|---|---|---|
| [`agents-file`](parts/agents-file/README.md) | One page that tells coding agents and new people your commands and where new things go. | `AGENTS.md` |
| [`api-client`](parts/api-client/README.md) | `web/` gets a function and types for each path of the API, made from the API's own description. This is called a client. The part `ci` fails when the two no longer fit. | `api/health.py`<br>`web/orval.config.ts` |
| [`changelog`](parts/changelog/README.md) | `CHANGELOG.md` tells your users what changed, and `docs/releasing.md` says how to release. Nothing is published by itself. | `CHANGELOG.md`<br>`docs/releasing.md` |
| [`ci`](parts/ci/README.md) | GitHub tests every pull request, a change that somebody proposes, and every push to your main branch. This is called CI. | `.github/workflows/check.yml` |
| [`contributing`](parts/contributing/README.md) | `CONTRIBUTING.md` tells other people how to set up your project, test it and send a change. | `CONTRIBUTING.md` |
| [`decisions`](parts/decisions/README.md) | One short page per decision that somebody will question later. | `docs/decisions/README.md` |
| [`e2e`](parts/e2e/README.md) | A test that starts the whole app, opens it in a real browser and looks for errors. This is called an end-to-end test, or e2e. | `e2e/start.e2e.ts`<br>`playwright.config.ts`<br>`web/e2e/start.e2e.ts`<br>`web/playwright.config.ts` |
| [`env-example`](parts/env-example/README.md) | `.env.example` lists the settings of your project without their secret values, and Git ignores your own `.env`. | `.env.example` |
| [`example`](parts/example/README.md) | A small example program, and a test that runs every program directly in `examples/`, but none in folders below it. | `examples/quickstart.py`<br>`tests/test_examples.py`<br>`examples/quickstart.ts`<br>`tests/examples.test.ts` |
| [`first-test`](parts/first-test/README.md) | A small test that passes at once. It loads your code. | `conftest.py`<br>`tests/test_main.py`<br>`tests/page.test.tsx`<br>`vitest.config.mts`<br>`tests/test_package.py`<br>`tests/package.test.ts`<br>`src/App.test.tsx` |
| [`gitignore`](parts/gitignore/README.md) | Keeps installed packages, build results and settings with passwords out of Git. Without it, thousands of files land in your first commit. | `.gitignore` |
| [`issue-forms`](parts/issue-forms/README.md) | Two forms on GitHub, one for bugs and one for ideas, that ask for what you need to know. | `.github/ISSUE_TEMPLATE/bug.yml`<br>`.github/ISSUE_TEMPLATE/config.yml`<br>`.github/ISSUE_TEMPLATE/idea.yml` |
| [`operations`](parts/operations/README.md) | One page for the person who runs your app: start, stop, read the logs, go back and ask for help. | `docs/operations/run.md` |
| [`security-policy`](parts/security-policy/README.md) | `SECURITY.md` tells people how to report a security hole in private and what happens next. | `SECURITY.md` |
<!-- end of parts -->

Take several at once:

<!-- sets: written by tools/build.py -->
- [Add the pages that an open source project needs](sets/open-source.md): `contributing`, `security-policy` and `issue-forms`
<!-- end of sets -->

## With a coding agent

Copy this, change the first line and give it to your agent:

```text
Set up a new Python library called my-project in this folder.
Follow https://github.com/nguyenquocduyloc/template-draft (start with its README.md).
Read the pages online. Show me every part with its files, ticked or not, and wait for my choice.
Before I choose, create, download and install nothing.
Run the commands from the page. Do not write the files from memory.
Ask me for the words that replace FILL_ME_IN. You are done when none is left.
Never overwrite or delete a file of mine. Do not commit.
The first check on a page for a new project must show "fatal: not a git repository".
Apart from that, stop and tell me if a command does not show what the page says.
```

## What is safe here

- Nothing from this repository runs while you add a part. Git places plain text files. You can read them first: each part's page links to them.
- Git refuses a part if one of its files exists in your project. Your file stays as it is.
- Your project does not depend on this repository afterwards.
- Every Monday all commands run on Windows, macOS and Linux. [See when they last passed](https://github.com/nguyenquocduyloc/template-draft/actions/workflows/try.yml?query=event%3Aschedule+is%3Asuccess).

## Use it freely

The [licence](LICENSE) is MIT-0. You need not name or credit this collection.

## Change this collection

| To | Do |
|---|---|
| Change a part | Edit `parts/<part>/part.toml` and its files, `git add` them, run `python3 tools/build.py` |
| Add a language | Write `ecosystems/<name>.toml` and a folder `files-<name>/` in `first-test` and `example`, then run `python3 tools/build.py` |
| Try all pages | Commit first, then run `python3 tests/try_pages.py bash false`. For one kind only, add `kinds choices` and the name of its file in `kinds/`, such as `app` |
| Try the page writer | Run `python3 -m unittest tests/test_report.py tests/test_pages.py` |
| Check the workflows | Install [actionlint](https://github.com/rhysd/actionlint), then run `python3 tests/try_workflows.py` |
