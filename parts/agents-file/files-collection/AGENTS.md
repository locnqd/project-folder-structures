# About this project

FILL_ME_IN (one sentence that says what this collection holds and for whom)

## Before you commit
| To | Do this |
|---|---|
| Check the links, after `git add` with the names of new files | `git -c 'alias.check=!sh tests/check-text.sh' check` |
| Check that agents know when to use the skill | Its `description` says what it does and when. Before they choose, agents read only that and the `name` |
| Check that the skill works | Give a new agent session a task that needs it, and look at the result. If you cannot, say so |

## Where new things go
| New thing | Goes in |
|---|---|
| A skill | `skills/SKILL_NAME/SKILL.md`, with the same `name` in the file as the folder: a-z, 0-9 and hyphens. If there is a `README.md`, add a row for it there |
| Details that only some tasks need | `skills/SKILL_NAME/references/`, with a link in `SKILL.md` |
| A program that the skill runs | `skills/SKILL_NAME/scripts/` |
| Another sort of thing, such as prompts | A folder beside `skills/`, such as `prompts/` |

People take single skills, so each one works without the others and links to nothing outside its folder. Create a folder when its first file arrives.
