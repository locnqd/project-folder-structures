# Release a new version

A release is a version that other people can install. Run the commands in the top folder of the project. The `git` commands work in PowerShell, bash and zsh.

## 1. Choose the version number

A version number has three parts, such as `2.4.1`. This page follows [Semantic Versioning](https://semver.org/).

| Since the last release | Raise | Example |
|---|---|---|
| Something that worked before now breaks or is gone | The first number | `2.4.1` to `3.0.0` |
| Something new or marked as deprecated (to be removed later), and the old things still work | The middle number | `2.4.1` to `2.5.0` |
| Only fixes | The last number | `2.4.1` to `2.4.2` |

For a first release, take `0.1.0`, or `1.0.0` if people can already rely on the project. While the first number is `0`, anything may change. Many projects then raise the middle number for a change that breaks something.

## 2. Prepare the change

In `CHANGELOG.md`, add a heading below `## Unreleased` with your number and today's date as `YYYY-MM-DD`, such as `## 2.5.0 - 2026-01-31`. The lines that were under "Unreleased" now stand under the new heading.

Other places that hold the version number, to change as well:

FILL_ME_IN (the files that hold your version number, or "none, the tag is enough")

## 3. Test

Run the tests. Stop if a test fails.

```shell
FILL_ME_IN (command that runs your tests)
```

## 4. Merge the change

Commit these edits and get them into your main branch, the same way as any other change. Then switch to that branch. If it is not called `main`, write its name:

```shell
git switch main
```

You see `Switched to branch` or `Already on`, with the name of the branch.

Download the newest commits:

```shell
git pull
```

You see the files that changed, or `Already up to date.`

Show the last three commits:

```shell
git log --oneline -3
```

You see your release change at the top, or the merge of it. **Stop if it is missing, or if other changes are above it.**

## 5. Tag the version

A tag is a name for one commit. **Stop and check first if your repository has automation that runs for new tags: sending the tag may then publish.**

In the next two commands, replace `VERSION` with your number, without a `v` in front, such as `2.5.0`. If the repository holds several packages, also put the package name in front of the `v`, such as `ui-v2.5.0`.

Create the tag. This prints nothing:

```shell
git tag -a vVERSION -m "Version VERSION"
```

A mistake? Before you send the tag, `git tag -d` with its name removes it.

Send the tag to the server:

```shell
git push origin vVERSION
```

You see a line with `[new tag]`.

## 6. Publish

Publishing is hard to undo. Some package stores, such as PyPI or npm, never let you use the same version number again.

Publish:

FILL_ME_IN (the commands that publish your package, or "nothing, the tag is the release")

Then get the new version in a clean place, such as an empty folder, and check that it works.
