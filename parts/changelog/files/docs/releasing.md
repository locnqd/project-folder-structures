# Release a new version

A release is a version that other people can install. Run the commands in the top folder of the project.

## 1. Choose the version number

A version number has three parts, such as `2.4.1`. This page follows [Semantic Versioning](https://semver.org/).

| Since the last release | Raise | Example |
|---|---|---|
| Something that worked before now breaks or is gone | The first number | `2.4.1` to `3.0.0` |
| Something new, and the old things still work | The middle number | `2.4.1` to `2.5.0` |
| Only fixes | The last number | `2.4.1` to `2.4.2` |

While the first number is `0`, anything may change. Many projects then raise the middle number for a change that breaks something.

## 2. Prepare the change

In `CHANGELOG.md`, add a heading such as `## 2.5.0 - 2026-01-31` below `## Unreleased`, with your number and the date of today. The lines that were under "Unreleased" now stand under the new heading.

Then write the same number in this place too:

FILL_ME_IN (the file that holds your version number, or "nowhere, the tag is enough")

## 3. Test

```shell
FILL_ME_IN
```

The blank above is the command that runs your tests. Stop if a test fails.

## 4. Merge the change

Send these edits the same way as every other change. Then switch to your main branch. If it is not called `main`, write its name:

```shell
git switch main
```

Download the merged change:

```shell
git pull
```

## 5. Tag the version

A tag is a name for one commit. **Stop and check first if your repository has automation that runs for new tags: pushing the tag may then publish.**

Create the tag. Replace `VERSION` with your number, here and in the next command:

```shell
git tag -a vVERSION -m "Version VERSION"
```

Send the tag to the server:

```shell
git push origin vVERSION
```

## 6. Publish

Publishing is hard to undo. Some package registries never let you use the same version number again.

FILL_ME_IN (the commands that publish your package, or "nothing, the tag is the release")

Then install the new version in an empty folder and check that it works.
