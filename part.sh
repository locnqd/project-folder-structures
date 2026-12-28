#!/bin/sh
# Adds one part of this collection to your project, or takes it out again. Run it from your project:
#   git -c alias.part='!sh ../template-draft/part.sh' part look|add|remove PART PATH
#   git -c alias.part='!sh ../template-draft/part.sh' part check
# It uses only Git and the tools that come with it. It asks nothing and never changes a file that you have.
# Before its files, a patch may say: row (for AGENTS.md), also (usual other folders), source,
# top (it may go into `.`), readme (its README.md is content, so add it beside other files too).
set -eu
export LC_ALL=C
stop() { echo "stop: $1" >&2; exit 1; }

here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
top=$(git rev-parse --show-toplevel 2>/dev/null) || stop "This is not a Git repository. Go into your project, or run \`git init\` there."
[ -z "${GIT_PREFIX:-}" ] || stop "Go to the top folder of your project, and run it there."
cd "$top"

header() { sed -n "/^diff --git /q; s/^$1: //p" "$patch"; }  # the lines of a patch before its files
row() { header row | sed "s|{}|$p|g; s|\`\./|\`|g"; }
files() { sed -n 's|^diff --git a/.* b/||p' "$patch"; }
in_dir() { case $p in .) printf '%s\n' "$1" ;; *) printf '%s\n' "$p/$1" ;; esac; }
other_case() { ! ls -a "$1" 2>/dev/null | grep -qxF -- "$2" && ls -a "$1" 2>/dev/null | grep -qixF -- "$2"; }
named() {  # whether AGENTS.md speaks of the folder $p, or of the file $1 if the part is in the top folder
  word=$p/
  [ "$p" != . ] || word=$1
  [ -f AGENTS.md ] && grep -qE "(^|[^A-Za-z0-9._/-])$(printf '%s' "$word" | sed 's/\./\\./g')" AGENTS.md
}
prune() {  # take away the folders above $1 that are empty now
  d=$(dirname -- "$1")
  while [ "$d" != . ] && rmdir "$d" 2>/dev/null; do d=$(dirname -- "$d"); done
}
folders() {  # stop unless each step of the folder $1 is missing, or a plain folder of this project
  rest=$1/ at=''
  while [ -n "$rest" ]; do
    name=${rest%%/*} rest=${rest#*/}
    [ "$name" != . ] || continue
    ! other_case "${at:-.}" "$name" || stop "A name like \`$name\` is there with other capitals. Write the path as it is on your disk."
    at=${at:+$at/}$name
    [ ! -L "$at" ] || stop "\`$at\` is a link to another place. Choose a path without links."
    [ ! -e "$at" ] || [ -d "$at" ] || stop "\`$at\` is a file. Choose a path where it can be a folder."
    if [ -e "$at/.git" ] || git ls-files -s -- "$at" | grep -q "	$at\$"; then  # Git holds a file or a submodule
      stop "\`$at\` is a repository of its own, or a file that Git holds. Choose another path."
    fi
  done
}

field() { tr -d '\r' < "$2" | sed -n "s/^$1 = \"\(.*\)\"\$/\1/p"; }  # a line of a note, also with CRLF
listed() { tr -d '\r' < "$1" | sed -n 's/^"\(.*\)" = "\(.*\)"$/\2 \1/p'; }  # "hash name" for each file of a note
check() {
  missing=0
  for note in .parts/*.toml; do
    [ -f "$note" ] || continue
    part=$(field part "$note") p=$(field path "$note") patch=$here/patches/folder/$(field part "$note").patch
    [ -n "$p" ] && [ -f "$patch" ] && [ -n "$(row)" ] || continue  # a note without a path is from a page
    named "$(listed "$note" | sed -n '1s/^[^ ]* //p')" || { missing=1; printf 'AGENTS.md does not name %s at %s. Its row:\n%s\n' "$part" "$p" "$(row)"; }
  done
  [ "$missing" = 1 ] || echo "AGENTS.md names every part that the notes list."
  exit "$missing"
}

mode=${1:-}
case $mode in
  check) check ;;
  look | add | remove) ;;
  *) stop "Write look, add, remove or check after \`part\`." ;;
esac
part=${2:-} raw=${3:-}
[ -n "$part" ] && [ -n "$raw" ] && [ $# = 3 ] || stop "Write one part and one path, such as \`part $mode decisions docs/decisions\`."
patch=$here/patches/folder/$part.patch
case $part in *[!A-Za-z0-9_-]*) stop "There is no part \`$part\`. Look up its name in the list of parts." ;; esac
[ "$mode" = remove ] || [ -f "$patch" ] || stop "There is no part \`$part\`. Look up its name in the list of parts."
p=${raw%/}
[ "$p" = . ] || case /$p/ in
  *[!A-Za-z0-9._/-]* | *//* | *./* | /-*) stop "Write the path like \`docs/decisions\`: only letters, digits and \`. _ - /\`, from the top folder of your project." ;;
  */.[Gg][Ii][Tt]/*) stop "\`.git\` belongs to Git. Choose another path." ;;
esac
folders "$p"
folders .parts
slug=$p
[ "$p" != . ] || slug=top
note=.parts/$part.$(printf '%s' "$slug" | tr / .).toml
noted=''
[ ! -f "$note" ] || noted=$(field path "$note")
[ -z "$noted" ] || [ "$noted" = "$p" ] || stop "\`$note\` is the note for \`$noted\`, so \`$p\` cannot have one. Choose another path."

if [ "$mode" = remove ]; then
  [ -n "$noted" ] || stop "No note says that \`$part\` is at \`$p\`. The files in \`.parts/\` say where each part is."
  list=$(listed "$note") found=0
  while read -r hash file; do
    [ -n "$file" ] || continue
    case /$file/ in */../* | //*) stop "A note names \`$file\`, which is outside the folder. Repair the note." ;; esac
    target=$(in_dir "$file")
    folders "$(dirname -- "$target")"
    [ -e "$target" ] || [ -L "$target" ] || { echo "gone already: $target"; continue; }
    found=1
    staged=$(git ls-files -s -- "$target" | cut -d ' ' -f 2)
    if [ ! -L "$target" ] && [ "$(git hash-object -- "$target")" = "$hash" ] && [ "${staged:-$hash}" = "$hash" ]; then
      git rm -q --cached --ignore-unmatch -f -- "$target"
      rm -f -- "$target"
      prune "$target"
      echo "removed: $target"
    else
      echo "kept, because you changed it: $target"
    fi
  done <<END
$list
END
  [ "$found" = 1 ] || stop "None of its files is at \`$p\`. Did you rename the folder? Give it the old name back, and run this again."
  git rm -q --cached --ignore-unmatch -f -- "$note"
  rm -f -- "$note"
  prune "$note"
  ! named "$(printf '%s' "$list" | sed -n '1s/^[^ ]* //p')" || echo "AGENTS.md still names it. Take its row out yourself."
  exit 0
fi

[ ! -e "$note" ] && [ -z "$(git ls-files -- "$note")" ] || stop "\`$part\` was added at \`$p\` before. Remove it first, or take back a deleted file with Git."
! git check-ignore -q -- "$note" || stop "Git ignores \`$note\`, the note of what you took. Stop ignoring \`.parts/\`."
[ "$p" != . ] || [ -n "$(header top)" ] || stop "This part needs a folder of its own. Write a folder instead of \`.\`."
new='' kept=''
set --
for file in $(files); do
  target=$(in_dir "$file")
  dir=$(dirname -- "$target")
  folders "$dir"
  if [ -e "$target" ] || [ -L "$target" ] || other_case "$dir" "${target##*/}" || [ -n "$(git ls-files -- "$target")" ]; then
    kept="$kept  keep $target: you have a file of that name
"
  elif [ "${file##*/}" = README.md ] && [ -z "$(header readme)" ] && [ -n "$(ls -A "$dir" 2>/dev/null | grep -vx .DS_Store)" ]; then
    kept="$kept  leave out $target: the folder holds other files already
"
  else
    ! git check-ignore -q -- "$target" || stop "Git ignores \`$target\`, so it would not be saved. Choose another path."
    new="$new $target"
    continue
  fi
  set -- "$@" "--exclude=$target"
done

echo "$part at $p"
for target in $new; do echo "  add $target"; done
printf '%s' "$kept"
if [ "$mode" = look ]; then
  for other in $(header also); do
    [ "$other" = "$p" ] || [ ! -d "$other" ] || echo "You have \`$other/\` already. Is that your folder for this? Then write it as the path."
  done
fi
if [ -n "$(row)" ] && ! named "$(files | head -n 1)"; then
  printf 'Put this row into the table "Where new things go" in AGENTS.md:\n%s\n' "$(row)"
fi
[ ! -e "$(git rev-parse --git-path index.lock)" ] || stop "Git is busy here: \`.git/index.lock\` is there. Close the other Git program first."
if [ -n "$new" ]; then
  [ "$p" = . ] || set -- "$@" "--directory=$p"
  git apply --index --check --whitespace=nowarn "$@" "$patch" || stop "Git cannot add these files here. Its message is above. Nothing was changed."
fi
[ "$mode" = add ] || { echo "Nothing was changed."; exit 0; }
[ -n "$new" ] || { echo "Nothing to add."; exit 0; }

made=$(for target in $new "$note"; do  # the folders that are not there yet
  d=$(dirname -- "$target")
  while [ ! -d "$d" ]; do echo "$d"; d=$(dirname -- "$d"); done
done)
undo() {  # nothing of a part may stay if a step fails: none of these files was there before
  for target in $new "$note"; do
    git rm -q --cached --ignore-unmatch -f -- "$target" || :
    rm -f -- "$target"
  done
  for d in $made; do rmdir "$d" 2>/dev/null || :; done
  echo "stop: Something failed, and nothing was added." >&2
}
trap undo EXIT
trap 'exit 1' HUP INT TERM
git apply --index --whitespace=nowarn "$@" "$patch"
mkdir -p .parts
{
  printf 'part = "%s"\npath = "%s"\nsource = "%s"\n' "$part" "$p" "$(header source)"
  [ ! -e "$here/.git" ] || echo "commit = \"$(unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE; git -C "$here" rev-parse HEAD)\""
  printf '\n[files]\n'
  for target in $new; do echo "\"${target#"$p/"}\" = \"$(git rev-parse ":$target")\""; done
} > "$note"
git add -- "$note"
trap - EXIT
echo "Added. The note is $note. Now run \`git commit\`."
