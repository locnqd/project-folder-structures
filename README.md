# template-draft

Starting structures for projects. Take a whole kind of project or a single part. To add parts you need only Git: you paste a few commands, and the files are yours.

**This is a draft.** It is being tried out and will change.

## Start a new project

<!-- kinds: written by tools/build.py -->
| You want to build | Open |
|---|---|
| A library or a command-line tool | [Python](kinds/package-python.md), [TypeScript](kinds/package-typescript.md) |
<!-- end of kinds -->

No part is required. Each page has a list, and you leave out what you do not want.

## Parts

Add one of these to a project that you already have:

<!-- parts: written by tools/build.py -->
| Part | What you get | Files |
|---|---|---|
| [`agents-file`](parts/agents-file/README.md) | One page that tells coding agents and new people your commands and where new things go. | `AGENTS.md` |
| [`ci`](parts/ci/README.md) | GitHub runs your tests for every pull request and every push to the main branch. This is called CI. | `.github/workflows/check.yml` |
| [`decisions`](parts/decisions/README.md) | One short page per decision that somebody will question later. | `docs/decisions/README.md` |
| [`example`](parts/example/README.md) | A small example program, and a test that runs every file in `examples/`, so that none of them goes stale. | `examples/quickstart.py`<br>`tests/test_examples.py`<br>`examples/quickstart.ts`<br>`tests/examples.test.ts` |
| [`first-test`](parts/first-test/README.md) | A small test that passes at once. It checks that your package can be imported. | `tests/test_package.py`<br>`tests/package.test.ts` |
| [`gitignore`](parts/gitignore/README.md) | Keeps installed packages, build results and settings with passwords out of Git. Without it, thousands of files land in your first commit. | `.gitignore` |
<!-- end of parts -->

## With a coding agent

Copy this, change the first line and give it to your agent:

```text
Set up a new Python library called my-project in this folder.
Follow https://github.com/nguyenquocduyloc/template-draft (start with its README.md).
Read the pages online. Show me every part with its files, ticked or not, and wait for my choice.
Before I choose, create, download and install nothing.
Run the commands from the page. Do not write the files from memory.
Ask me for the words that replace FILL_ME_IN. You are done when none is left.
Never overwrite or delete a file of mine. Do not commit. Stop and tell me if a command shows an error.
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
| Try all pages | Commit first, then run `python3 tests/try_pages.py bash false` |
