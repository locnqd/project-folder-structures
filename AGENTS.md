# About this collection

**Goal:** give a project a folder frame that is already well arranged, so that an agent works in it easily and anybody finds things at a glance.

This file is for work on the collection itself. The `AGENTS.md` that a project gets is the part `parts/agents-file/`.

## Judge every change by the goal
1. **The frame is the point.** What people write in it, code or text, is theirs. We do not teach them how to write their program.
2. **Easy to find.** A folder's name says what is in it. Things that are used together lie together. A new file has one obvious place, and `AGENTS.md` or a table in the folder names it.
3. **Nothing is required.** A part may be ticked beforehand, and everybody can leave it out. What remains still works.
4. **No empty folders.** A folder comes with its first real file, never with a placeholder.
5. **Helper tools are welcome, the frame works without them.** To add parts, Git alone is enough.
6. **For everybody.** No arrangement that fits only one person, company or agent program.

Does a part, a file or a sentence serve none of this? Leave it out.

## Where things are
| Thing | Place |
|---|---|
| A whole kind of project | `kinds/` |
| A single part and its files | `parts/PART_NAME/` |
| Several parts for one purpose | `sets/` |
| What differs for each language | `ecosystems/` |
| The program that writes the pages and patches | `tools/build.py` |
| The trials that run the printed commands | `tests/` |

Pages in `kinds/`, `parts/` and `sets/` and all of `patches/` are generated: change their source, then run `python3 tools/build.py`. All commands stand under "Change this collection" in the `README.md`.
