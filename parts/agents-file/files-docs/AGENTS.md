# About this project

FILL_ME_IN (one sentence that says what these pages explain and for whom)

## Before you commit
| Make sure that | How |
|---|---|
| The links work, after `git add` with the names of new files | `git -c 'alias.check=!sh tests/check-text.sh' check` |
| Each step on a page works | Do the steps yourself. If you cannot, say which ones you did not try |
| Readers find the page | It has a row in `docs/index.md` |

## Where new things go
| New thing | Goes in |
|---|---|
| The way of a new reader to a first result | `docs/getting-started.md`, only one |
| How to do one task | `docs/`, with a verb in the name, such as `docs/change-password.md` |
| Facts to look up, such as all settings | `docs/`, named after the thing, such as `docs/settings.md` |
| Why something is as it is | `docs/`, such as `docs/why-two-accounts.md` |
| A picture | Beside the page that shows it |

One page does one of these jobs. Say each fact on one page, and link to it from the others. Create a folder when its first file arrives. When you move or rename a page, repair the links to it in the same commit.
