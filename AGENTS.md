# About this collection

**Goal:** a template with a folder frame that is already well arranged: the arrangement makes sense, an agent works in it easily, and anybody finds and sees what is there.

This file is for work on the collection itself. The `AGENTS.md` that a project gets is the part `parts/agents-file/`.

## Judge every change by the goal
1. **The frame is the point.** What people write in it, code or text, is theirs. We do not teach them how to write their program.
2. **Easy to find.** A folder's name says what is in it, and a new file has an obvious place.
3. **Nothing is required.** A part may be ticked beforehand, and everybody can leave it out. What remains still works.
4. **A folder may come without content.** Git does not keep an empty folder, so a short `README.md` in it says what belongs there. The rest is up to the people who use it.
5. **Helper tools are welcome, the frame works without them.** To add parts, Git alone is enough.
6. **For everybody.** The frame does not depend on one person's habits or one agent program. A part that needs one service, such as GitHub, says so and can be left out.
7. **A free path where projects differ.** Some folders are arranged the same way inside, but projects put them at different places: an `assets/` folder, the four folders of Diátaxis. Make such a folder a part that the reader can put at any path: the page prints a usual one, and the reader changes it. Ask two things. Can the folder keep the same contents and work at another path? Do real projects put it at different places? Two times yes: the path is free, and text in other parts that names the folder must follow the chosen path. If a tool requires a particular path, keep it fixed. If several paths work for different tools or purposes, let the reader choose among them.

Does a new part, file or sentence serve none of this? Do not add it.

## Where things are
| Thing | Place |
|---|---|
| A whole kind of project | `kinds/` |
| A single part and its files | `parts/PART_NAME/` |
| Several parts for one purpose | `sets/` |
| What differs for each language | `ecosystems/`, and `parts/PART_NAME/files-LANGUAGE/` for code |
| The program that writes the pages and patches | `tools/build.py` |
| The pictures of the `README.md`, one for light and one for dark mode, and the one for sharing | `.github/images/` |
| Tests of the page writer, and trials of the printed commands and workflows | `tests/` |

The `.md` pages in `kinds/` and `sets/` and directly in `parts/PART_NAME/`, all of `patches/` and the lists in `README.md` are generated: change their source, then run `python3 tools/build.py`. All commands stand in `CONTRIBUTING.md`.
