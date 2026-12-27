# Packages

Code that other members use. Each package has its own folder here, with its `pyproject.toml`, its code in `src/` and its tests in `tests/`.

Not here:

- A program that people start, or that you put online: it goes in `apps/`.
- Code that only one member uses: it stays in that member.
- A second `uv.lock`: there is one for all, in the top folder.

Make a new one from the top folder:

```shell
uv init --lib --author-from none packages/MEMBER_NAME
```

Let another member use it. Without this, its tests can pass here and fail for other people:

```shell
uv add --package OTHER_NAME MEMBER_NAME
```

A package never uses code from `apps/`.
