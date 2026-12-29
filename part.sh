#!/bin/sh
# Adds a part of this collection to your project, or takes it out, with Git's own tools. It asks nothing. Run it there:
#   git -c alias.part='!sh ../project-folder-structures/part.sh' part look|add|remove PART[=PATH]...  (or: part check)
# It never changes a file that you have. Before its files, a patch may say: path (the usual one), row (for AGENTS.md), also (usual
# other folders), source, top (it may go into `.`), readme (its README.md is content, so add it beside other files too), ignored (add
# a file that Git ignores: the name is ours, not a path that you chose), stay (names that `remove` leaves).
set -eu
export LC_ALL=C
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE  # Git finds the repository from the folder, never another one
stop() { echo "stop: $1" >&2; exit 1; }

here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
top=$(git rev-parse --show-toplevel 2>/dev/null) || stop "This is not a Git repository. Go into your project, or run \`git init\` there."
[ -z "${GIT_PREFIX:-}" ] || stop "Go to the top folder of your project, and run it there."
cd "$top"

header() { sed -n "/^diff --git /q; s/^$1: //p" "$patch"; }  # the lines of a patch before its files
fill() { sed "s|{}|$p|g; s|\`\./|\`|g"; }  # a row for the path $p
row() { header row | fill; }
files() { sed -n 's|^diff --git a/.* b/||p' "$patch"; }
in_dir() { case $p in .) printf '%s\n' "$1" ;; *) printf '%s\n' "$p/$1" ;; esac; }
spot() { [ "$p" = . ] && echo 'the top folder' || printf '%s\n' "$p"; }  # "at .." would read as a slip
other_case() { ! ls -a "$1" 2>/dev/null | grep -qxF -- "$2" && ls -a "$1" 2>/dev/null | grep -qixF -- "$2"; }
# Whether AGENTS.md has a row is told by exact text only: a script cannot tell whether prose speaks of a folder. So a link
# `(./docs/adr)` or a path without its last `/` gets a no, and "never use `docs/adr/`" gets a yes. Add no more forms.
words() { grep -o '`[^`]*`' | grep -F '{}' | fill; }  # the names of a row that held {}, with their marks
has() { [ -f AGENTS.md ] && grep -qF -f - AGENTS.md; }  # whether it holds one of the lines that come in
lacks() {  # the names of one row, still with {}, that AGENTS.md does not hold
  printf '%s\n' "$1" | words | while IFS= read -r name; do printf '%s\n' "$name" | has || printf '%s\n' "$name"; done
}
absent() {  # each line of the row, still with {}, of which AGENTS.md does not hold every name
  header row | while IFS= read -r line; do [ -z "$(lacks "$line")" ] || printf '%s\n' "$line"; done
}
listed_in() { case "
$2
" in *"
$1
"* | *"
$1/"*) return 0 ;; *) return 1 ;; esac; }  # whether the list $2, a name per line, holds $1 or something in it
noted_files() {  # every file that a note in .parts/ lists
  for note in .parts/*.toml; do
    [ -f "$note" ] || continue
    at=$(field path "$note")
    listed "$note" | while read -r _ name; do case $at in '' | .) printf '\n%s' "$name" ;; *) printf '\n%s' "$at/$name" ;; esac; done
  done
}
foreign() {  # what the folder $1 holds, in it or below, that is not in the list $2 of our files
  ls -A "$1" 2>/dev/null | grep -vxF .DS_Store | while IFS= read -r entry; do
    case $1 in .) ;; *) entry=$1/$entry ;; esac
    if ! listed_in "$entry" "$2"; then echo "$entry"
    elif [ -d "$entry" ] && [ ! -L "$entry" ]; then foreign "$entry" "$2"
    fi
  done
}
folders() {  # stop unless each step of the folder $1 is missing, or a plain folder of this project
  rest=$1/ at='' depth=0
  while [ -n "$rest" ]; do
    name=${rest%%/*} rest=${rest#*/}
    [ "$name" != . ] || continue
    ! other_case "${at:-.}" "$name" || stop "A name like \`$name\` is there with other capitals. Write the path as it is on your disk."
    at=${at:+$at/}$name depth=$((depth + 1))
    ! printf '%s\n' "${claimed:-}" | grep -qixF -- "$at" || stop "An earlier part of this command makes the file \`$at\`, so it cannot be a folder here. Choose another path."
    planned=$(printf '%s\n' "${claimed:-}" | cut -d/ -f"1-$depth" | grep -ixF -- "$at" | grep -vxF -- "$at" | head -n 1)
    [ -z "$planned" ] || stop "An earlier part of this command makes \`$planned\`, with other capitals than \`$at\`. Write both with the same capitals."
    [ ! -L "$at" ] || stop "\`$at\` is a link to another place. Choose a path without links."
    [ ! -e "$at" ] || { [ -d "$at" ] && [ -w "$at" ] && [ -x "$at" ]; } || stop "\`$at\` is a file, or a folder that you cannot open and write to. Repair that, or choose another path."
    ! { [ -e "$at/.git" ] || git ls-files -s -- "$at" | grep -q "	$at\$"; } ||  # Git holds a file or a submodule
      stop "\`$at\` is a repository of its own, or a file that Git holds. Choose another path."
  done
}

field() { tr -d '\r' < "$2" | sed -n "s/^$1 = \"\(.*\)\"\$/\1/p"; }  # a line of a note, also with CRLF
listed() { tr -d '\r' < "$1" | sed -n 's/^"\(.*\)" = "\(.*\)"$/\2 \1/p'; }  # "hash name" for each file of a note
check() {
  missing=0 seen=''
  for note in .parts/*.toml; do
    [ -f "$note" ] || continue
    part=$(field part "$note") p=$(field path "$note") patch=$here/patches/$(field part "$note" | tr '[:upper:]' '[:lower:]').patch
    [ -n "$p" ] && { [ ! -f "$patch" ] || [ -n "$(row)" ]; } || continue; seen=1  # a note without a path is from a page
    [ -f "$patch" ] || { echo "$part at $(spot): this part is no longer in the collection, so its row cannot be shown."; continue; }
    lack=$(absent)
    [ -n "$lack" ] || { echo "AGENTS.md contains the paths of $part at $(spot)."; continue; }
    missing=1
    printf '%s\n' "$lack" | while IFS= read -r line; do
      names=$(lacks "$line" | tr '\n' ' ' | sed 's/ $//; s/` `/`, `/g; s/\(.*\)`, `/\1` or `/')
      case $names in (*'` or `'*) those='the paths' ;; (*) those='the path' ;; esac
      echo "AGENTS.md does not contain $names, written with these marks. Put in this row, or write $those that way in your own text:"
      printf '%s\n' "$line" | fill
    done
  done
  [ -n "$seen" ] || echo "Nothing to check: no note here is of a part that you added at a path and that has a row."
  exit "$missing"
}

one() {  # one word, PART or PART=PATH. $run is dry to find every stop before anything changes
  part=${1%%=*} raw=''
  case $1 in *=*) raw=${1#*=}; [ -n "$raw" ] || stop "Write a path after \`$part=\`, or leave out the \`=\`." ;; esac
  case $part in '' | *[!A-Za-z0-9_/-]* | /* | */ | */*/*) part='' ;; esac
  # A Mac and Windows find a file by any spelling. Git does not, and Linux does not.
  low=$(printf '%s' "$part" | tr '[:upper:]' '[:lower:]')
  [ "$mode" = remove ] || [ "$part" = "$low" ] ||  # `remove` takes the spelling of the note, also one of an earlier version
    stop "The names of parts have no capitals: write \`$low\`, not \`$part\`."
  patch=$here/patches/$low.patch
  [ -n "$part" ] && { [ -f "$patch" ] || [ "$mode" = remove ]; } ||  # `remove` needs only the note
    stop "There is no part \`${1%%=*}\`. Look up its name in the list of parts. A path goes right behind its part, such as \`decisions=docs/adr\`."
  [ -n "$raw" ] || { [ ! -f "$patch" ] || raw=$(header path); }
  [ -n "$raw" ] || stop "There is no part \`$part\` in the collection now. To remove it all the same, write its path too, as \`$part=PATH\`."
  p=${raw%/}
  [ "$p" = . ] || case /$p/ in
    *[!A-Za-z0-9._/-]* | *//* | *./* | /-*) stop "Write the path like \`docs/decisions\`: only letters, digits and \`. _ - /\`, from the top folder of your project." ;;
    */.[Gg][Ii][Tt]/*) stop "\`.git\` belongs to Git. Choose another path." ;; esac
  ! printf '%s\n' "$heads" | grep -qxF -- "$part at $p" || stop "You wrote \`$part\` twice for \`$p\`."
  note=.parts/$(printf '%s' "$part" | tr / .).$(printf '%s' "$p" | sed 's/^\.$/top/; s|/|.|g').toml
  [ ${#note} -le 262 ] || stop "This path is too long: the name of its note would pass 255 bytes. Choose a shorter path."  # 262 with .parts/
  ! printf '%s\n' "$heads" | grep -qixF -- "$note" || stop "Two paths that you wrote for \`$part\` would give the same note, \`$note\`. Add one of them, and choose another path for the other."
  heads="$heads
$part at $p
$note"
  if other_case .parts "${note#.parts/}"; then  # Git holds the note under its own spelling only
    there=.parts/$(ls -a .parts | grep -ixF -- "${note#.parts/}" | head -n 1)
    stop "The note \`$there\` has other capitals than what you wrote. It is the note of \`$(field part "$there")=$(field path "$there")\`: write that, as it is there, to remove it."
  fi
  [ ! -L "$note" ] || stop "\`$note\` is a link to another place. Delete that link, then run this again."  # before anything reads or writes it
  noted=$(field path "$note" 2>/dev/null)
  [ -z "$noted" ] || [ "$noted" = "$p" ] || stop "\`$note\` is the note for \`$noted\`, so \`$p\` cannot have one. Choose another path."

if [ "$mode" = remove ]; then
  [ -n "$noted" ] || stop "No note says that \`$part\` is at \`$p\`. The files in \`.parts/\` say where each part is."
  list=$(listed "$note") found=0 stays=''
  [ ! -f "$patch" ] || stays=$(header stay)
  ! tr -d '\r' < "$note" | sed '1,/^\[files\]$/d; /^$/d; /^".*" = "[0-9a-f]\{40\}"$/d; /^".*" = "[0-9a-f]\{64\}"$/d' | grep -q . || stop "A line below \`[files]\` in \`$note\` is damaged. Repair the note."
  set --  # read the whole list first, so that a stop leaves all as it was; then Git takes the files out at once
  while read -r hash file; do
    [ -n "$file" ] || continue
    case /$file/ in */../* | //*) stop "A note names \`$file\`, which is outside the folder. Repair the note." ;; esac
    target=$(in_dir "$file")
    folders "$(dirname -- "$target")"
    [ -e "$target" ] || [ -L "$target" ] || { echo "gone already: $target"; continue; }
    found=1
    case " $stays " in *" ${file##*/} "*) echo "kept, because your own code may need it: $target"; continue ;; esac
    if [ ! -L "$target" ] && [ "$(git hash-object -- "$target")" = "$hash" ] && [ "$(git rev-parse -q --verify ":$target")" = "$hash" ]; then
      set -- "$@" "$target"
    else
      echo "kept, because you changed it or took it out of Git: $target"
    fi
  done <<END
$list
END
  [ "$found" = 1 ] || stop "None of its files is at \`$p\`. Did you rename the folder? Give it the old name back, and run this again."
  [ "$run" != dry ] || return 0
  git rm -q -f --ignore-unmatch -- "$@" "$note" || stop "Git could not take the files out. Its message is above."  # empty folders go too
  rm -f -- "$note"; for target; do echo "removed: $target"; done  # the note is still there if Git did not hold it
  if [ -f "$patch" ]; then names=$(header row | words | grep -vxF '`README.md`') || :  # most projects name that file anyway
  else names=$(printf '%s\n' "$list" | sed -n 's/^[^ ]* \(.*\)\/[^/]*$/\1/p' | while IFS= read -r name; do echo "\`$(in_dir "$name")/\`"; done); fi  # no patch: its folders
  [ -z "$names" ] || ! printf '%s\n' "$names" | has || echo "AGENTS.md still names it. If you added a row for it, take that row out yourself."
  return 0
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
  if listed_in "$target" "$claimed"; then
    kept="$kept  keep $target: an earlier part of this command brings it\\n"
  elif [ -e "$target" ] || [ -L "$target" ] || other_case "$dir" "${target##*/}" || [ -n "$(git ls-files -- "$target")" ]; then
    says='you have a file of that name'
    ! other_case "$dir" "${target##*/}" || says='your file has other capitals in its name, so a link to this name may lead nowhere. Rename your file, or change the links'
    kept="$kept  keep $target: $says\\n"
  elif [ "${file##*/}" = README.md ] && [ -z "$(header readme)" ] && [ -n "$(foreign "$dir" "$claimed$(noted_files)")" ]; then
    kept="$kept  leave out $target: the folder holds other files already\\n"
  else
    ! git check-ignore -q -- "$target" || {
      [ "$(header ignored)" = add ] || stop "Git ignores \`$target\`, so it would not be saved. Choose another path."
      kept="$kept  your .gitignore ignores $target: Git holds it all the same, but would not take up a new file like it\\n"
    }
    new="$new $target"
    continue
  fi
  set -- "$@" "--exclude=$target"
done

echo "$part at $(spot)"
for target in $new; do echo "  add $target"; claimed="$claimed
$target"; done
printf '%b' "$kept"
for other in $(header also); do
  [ "$other" = "$p" ] || [ ! -d "$other" ] || echo "You have \`$other/\` already. Is that your folder for this? Then write it as the path."
done
lack=$(absent)
if [ -n "$lack" ]; then
  these='this row'
  [ -z "$(printf '%s\n' "$lack" | sed 1d)" ] || these='these rows'
  printf 'Put %s into the table "Where new things go" in AGENTS.md:\n%s\n' "$these" "$(printf '%s\n' "$lack" | fill)"
fi
[ -n "$new" ] || { echo "Nothing to add."; return 0; }
[ "$p" = . ] || set -- "$@" "--directory=$p"
git apply --index --check --whitespace=nowarn "$@" "$patch" || stop "Git cannot add these files here. Its message is above. Nothing was changed."
[ "$run" = real ] && [ "$mode" = add ] || return 0

git apply --index --whitespace=nowarn "$@" "$patch" || stop "Git could not add the files. Its message is above."
if ! { mkdir -p .parts && {
  printf 'part = "%s"\npath = "%s"\nsource = "%s"\n' "$part" "$p" "$(header source)"
  [ ! -e "$here/.git" ] || echo "commit = \"$(git -C "$here" rev-parse HEAD)\""
  printf '\n[files]\n'
  for target in $new; do echo "\"${target#"$p/"}\" = \"$(git rev-parse ":$target")\""; done
} > "$note" && git -c core.safecrlf=false add -- "$note"; }; then
  rm -f -- "$note" || :  # the way back runs whatever `rm` says
  git apply --index --reverse --whitespace=nowarn "$@" "$patch"
  stop "The note could not be written, so nothing was added.$([ ! -e "$note" ] || echo " Delete \`$note\`, which is left over.")"
fi
echo "Added. The note is $note."
}
in_turn() {  # each word in turn. $1: dry, each in a shell of its own, which a stop ends alone; or real
  run=$1 claimed='' heads='' done_='' failed=0  # claimed: the files of the parts so far. heads: "PART at PATH" and the note of each
  shift
  [ "$run" = dry ] || trap '[ "$?" = 0 ] || [ -z "$done_" ] || echo "stop: done before this one:$done_" >&2' EXIT
  for word; do
    if [ "$run" = real ]; then
      one "$word"
      done_="$done_ $word"
      continue
    fi
    case $mode in look) exec 3>&1 ;; *) exec 3>/dev/null ;; esac  # add and remove: only the stops, the rest comes in the real turn
    set +e
    out=$(exec 4>&1 1>&3; set -e; one "$word"; printf '%s\n/\n%s' "$claimed" "$heads" >&4)  # what the next word has to know
    status=$?
    set -e
    [ "$status" = 0 ] || { failed=1; continue; }
    claimed=${out%%"
/
"*} heads=${out#*"
/
"}
  done
}

mode=${1:-}
case $mode in
  check) check ;;
  look | add | remove) [ "$(git config --bool core.sparseCheckout)" != true ] || stop "Git shows only some of the folders here. Run \`git sparse-checkout disable\` first, then run this again." ;;
  *) stop "Write look, add, remove or check after \`part\`." ;;
esac
shift
[ $# -gt 0 ] || stop "Write the parts after \`$mode\`, such as \`part $mode python/ci decisions=docs/adr\`."
folders .parts
in_turn dry "$@"
[ "$failed" = 0 ] || { [ $# = 1 ] || [ "$mode" = look ] || echo "stop: nothing was changed, for none of the parts." >&2; exit 1; }
if [ "$mode" = look ]; then
  case $claimed in *[!"
"]*) echo "Nothing was changed." ;; esac
  exit 0
fi
in_turn real "$@"
case $mode/$claimed in add/*[!"
"]*) echo "Now run \`git commit\`." ;; esac
