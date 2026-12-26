# template-draft

Starting structures for projects. Take a whole kind of project or a single part. You need only Git: you copy a few commands, and the files are yours.

**This is a draft.** It is being tried out and will change.

## Start a new project

| You want to build | Open |
|---|---|
| A library or a command-line tool | [Start a new package](kinds/package.md) |

## Parts

Add one of these to a project that you already have:

| Part | What you get |
|---|---|
| [`ci-python`](parts/ci-python/README.md) | The tests run on GitHub for every pull request |
| [`decisions`](parts/decisions/README.md) | A place for decisions that somebody will question later |
| [`example-python`](parts/example-python/README.md) | An example that a test runs, so that it stays correct |
| [`package-python`](parts/package-python/README.md) | `AGENTS.md` with your commands and the place for new things, a first test |

## With a coding agent

Copy this, change the first line and give it to your agent:

```text
Set up a new Python library called my-project in this folder.
Follow https://github.com/nguyenquocduyloc/template-draft (start with its README.md).
Show me the full list of parts and let me choose before you write anything.
Run the commands from the page. Do not write the files from memory.
Never overwrite or delete a file of mine. Stop and tell me if a command shows an error.
```

## What is safe here

- Nothing from this repository runs while you add a part. Git places plain files that you can read first, in `parts/`.
- Git refuses a part if one of its files exists in your project. Then it adds nothing.
- Your project does not depend on this repository afterwards.
