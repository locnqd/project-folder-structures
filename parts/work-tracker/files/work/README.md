# Work

One file for each piece of work. Work in hand and ideas are in `items/`, finished work is in `archive/`.

**Who has an item?** Only the one named under "Who" works on it and changes its file, and only the person who gives out the work, or an agent that they ask to, writes that name.

## Start an item
Make a file in `items/` and name it after the work, such as `reset-password.md`:

```markdown
# Let people reset their password
- **Goal:** somebody who forgot the password gets back in without our help.
- **Done when:** the link in the e-mail works once, and a test shows it.
- **Status:** doing
- **Who:** the agent on the branch `reset-password`
- **Next step:** write the text of the e-mail.
```

The status is one of these: `idea`, `to do`, `doing`, `waiting`, `done`. An idea that nobody works on yet is an item too. It needs only a name, a goal and the status `idea`.

Change the status and the next step when you stop, so that somebody else can go on.

## See all items
In the top folder of the project:

```shell
git grep --untracked Status: -- work/items
```

## Finish an item
Set its status to `done`, commit it, and move it, here with the file from above:

```shell
git mv work/items/reset-password.md work/archive/reset-password.md
```
