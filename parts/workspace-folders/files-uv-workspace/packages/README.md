# Packages

Code that other members use. Each package has its own folder here, with its `pyproject.toml`, its code in `src/` and its tests in `tests/`.

Not here:

- A program that people start, or that you put online: it goes in `apps/`.
- Code that is private to one member: it stays there.
- A second `uv.lock`: there is one for all, in the top folder.

Make a new one from the top folder:

```shell
uv init --lib --author-from none packages/MEMBER_NAME
```

Does it get tests? Give it pytest:

```shell
uv --directory packages/MEMBER_NAME add --dev pytest
```

Then write it into the shared `uv.lock`, and commit that file too:

```shell
uv lock
```

Let another member use it, with the folder of that member instead of `OTHER_FOLDER`. Without this, its tests can pass here and fail for other people:

```shell
uv --directory OTHER_FOLDER add MEMBER_NAME
```

A package never uses code from `apps/`.
