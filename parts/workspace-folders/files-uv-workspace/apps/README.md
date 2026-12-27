# Programs

What people start, or what you put online. Each program has its own folder here, with its `pyproject.toml`, its code in `src/` and its tests in `tests/`.

Not here:

- Code that a second program needs too: make it a package in `packages/`. Programs do not use each other's code.
- A second `uv.lock`: there is one for all, in the top folder.

Make a new one from the top folder:

```shell
uv init --package --author-from none apps/MEMBER_NAME
```

Start it:

```shell
uv run --package MEMBER_NAME MEMBER_NAME
```
