<!-- Written by tools/build.py. Change the .toml file, not this page. -->
# Add `code-by-feature` to your project

One place for each thing that your app does: its code and tests stay together. The folders have a short `README.md` each and hold no code.

**These are different ways to arrange the same code. Take one of them, or none:**

- `code-by-feature` is for an app where most changes stay inside one feature, such as billing or login.
- [`code-folders`](../../parts/code-folders/README.md) is for a small app, or one that follows the examples of its framework.
- [`code-ports-adapters`](../../parts/code-ports-adapters/README.md) is for a FastAPI app whose database or outside services may be exchanged.

Choose what you use:

- [FastAPI](fastapi.md)
- [Next.js](nextjs.md)
- [Vite with React](vite.md)

No credit needed ([MIT-0](../../LICENSE)). Set to be tried every Monday on Windows, macOS and Linux: [see how the runs ended](https://github.com/locnqd/project-folder-structures/actions/workflows/try.yml?query=event%3Aschedule).
