# Change this collection

How to change a part, add a language or add a folder of your own, and how to check it.

You need Python 3.11 or newer.

| To | Do |
|---|---|
| Change a part | Edit `parts/<part>/part.toml` and its files, `git add` them, run `python3 tools/build.py`. A part with `[free]` in its `part.toml` goes to any path: its files lie right in `files/`, without the folders of a path |
| Add a language | Write `ecosystems/<name>.toml` and a folder `files-<name>/` in `first-test`, `example` and, if the starter writes no `.gitignore`, `gitignore`. `git add` them, then run `python3 tools/build.py` |
| Try all pages | Commit first, then run `python3 tests/try_pages.py bash false`. For one kind only, add `kinds choices` and the name of its file in `kinds/`, such as `app`. For the pages where you choose the path, add `free` |
| Try the page writer | Run `python3 -m unittest tests/test_report.py tests/test_pages.py` |
| Try `part.sh` | Run `python3 -m unittest tests/test_part.py` |
| Check the workflows | Install [actionlint](https://github.com/rhysd/actionlint), then run `python3 tests/try_workflows.py` |

## Add a folder of your own

The part `docs-dev` is a good example. It is two files:

```text
parts/docs-dev/
    part.toml
    files/docs/dev/README.md    a project gets it as docs/dev/README.md
```

To offer a folder `docs/meetings/` in the same way:

1. Copy the two files to `parts/meetings/part.toml` and `parts/meetings/files/docs/meetings/README.md`.
2. In the new `README.md`, say in a few lines what belongs in the folder.
3. In the new `part.toml`, write your own words, with `meetings` in place of `docs-dev` and `docs/meetings` in place of `docs/dev`. `group` says under which heading of the [list of parts](README.md#parts) it stands: `code`, `docs`, `research`, `agents`, `community` or `assets`.
4. For new projects too, add `"meetings"` to `listed` or `after` in `kinds/package.toml`, `kinds/monorepo.toml`, `kinds/app.toml`, `kinds/app-web-api.toml`, `kinds/backend.toml` or `kinds/service.toml`.
5. Run `git add parts/meetings`, then `python3 tools/build.py`. It writes the page `parts/meetings/README.md` and puts the folder into the trees.
