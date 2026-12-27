# This looks into the Markdown files of this repository. It finds:
# - links that lead to no file in Git
# - skills (files named SKILL.md) that agents cannot load: the name is not that of the folder, or the description is missing
# It does not look at web addresses, at links that begin with "/", at the heading after a "#", or at examples of code.
# To switch it off, delete this file. GitHub then skips it. If AGENTS.md has a row with its name, delete that too.
# Nothing is installed: Git needs sh and awk itself, and brings them along on Windows.
# On Windows, the lines of this file may end in a way that sh cannot read. The next line repairs that:
sed "1,/^sed/d" "$0" | tr -d "\r" | sh; exit #

LC_ALL=C
export LC_ALL
git -c core.quotePath=false ls-files | awk '
function wrong(what) { print file ":" number ": " what; problems++ }

function digit(text, place) { return index("0123456789abcdef", tolower(substr(text, place, 1))) - 1 }

function check_link(link,    path, rest) {
  sub(/^[ \t]+/, "", link)
  if (link ~ /^</) { sub(/^</, "", link); sub(/>.*/, "", link) }
  else sub(/[ \t].*/, "", link)
  rest = link
  sub(/[#?].*/, "", rest)
  if (rest == "" || rest ~ /^\// || rest ~ /^[A-Za-z][A-Za-z0-9+.-]*:/) return
  path = file
  sub(/[^\/]*$/, "", path)  # the folder of the page
  path = "/" path
  while (match(rest, /%[0-9A-Fa-f][0-9A-Fa-f]/)) {  # "%20" stands for a space
    path = path substr(rest, 1, RSTART - 1) sprintf("%c", digit(rest, RSTART + 1) * 16 + digit(rest, RSTART + 2))
    rest = substr(rest, RSTART + 3)
  }
  path = path rest "/"
  while (sub(/\/\.?\//, "/", path)) continue
  while (path !~ /^\/\.\.\// && sub(/\/[^\/]+\/\.\.\//, "/", path)) continue
  if (!(path in known)) wrong("the link " link " leads to no file in Git. Is the file new? Run git add first")
}

function check_page(    line, text, link, fence, mark, size, list, empty, code) {
  number = 0
  empty = 1
  while ((getline line < file) > 0) {
    number++
    sub(/\r$/, "", line)
    text = line
    sub(/^[ \t>]+/, "", text)
    if (!fence && text ~ /^([-*+]|[0-9]+[.)])[ \t]/) { list = 1; sub(/^[^ \t]+[ \t]+/, "", text) }
    else if (line ~ /^[^ \t]/) list = 0
    # Examples of code are no links: between ``` or ~~~, or four spaces in after an empty line, but not in a list
    if (text ~ /^(```|~~~)/) {
      size = 3
      while (substr(text, size + 1, 1) == substr(text, 1, 1)) size++
      if (!fence && (text ~ /^~/ || substr(text, size + 1) !~ /`/)) { fence = size; mark = substr(text, 1, 1); continue }
      if (fence && substr(text, 1, 1) == mark && size >= fence && substr(text, size + 1) ~ /^[ \t]*$/) { fence = 0; continue }
    }
    if (fence) continue
    code = !list && (empty || code) && line ~ /^(    |\t)/
    empty = line ~ /^[ \t]*$/
    if (code) continue
    gsub(/``([^`]|`[^`])*``|`[^`]*`|<!--.*-->/, "", line)
    if (line ~ /^ *\[[^]^][^]]*\]:[ \t]*[^ \t]/) { sub(/^ *\[[^]]*\]:/, "", line); check_link(line) }
    else while (match(line, /\]\([^()]*(\([^()]*\)[^()]*)*\)/)) {
      link = substr(line, RSTART + 2, RLENGTH - 3)
      line = substr(line, RSTART + RLENGTH)
      check_link(link)
    }
  }
  close(file)
}

function check_skill(    line, folder, name, about, ended) {
  number = 0
  while (!ended && (getline line < file) > 0) {
    sub(/\r$/, "", line)
    if (++number == 1 && line != "---") break
    if (line ~ /^description:/) {
      about = substr(line, 13)
      if (about ~ /^[ \t]*[^"\047|> \t].*: /) wrong("put the description in quotes, because it has a colon")
      if (about ~ /^[ \t]*([|>][-+]?)?[ \t]*$/ && (getline line < file) > 0) {  # the text begins on the next line
        number++
        sub(/\r$/, "", line)
        about = line ~ /^[ \t]/ ? line : ""
      }
      gsub(/["\047 \t]/, "", about)
    }
    if (line ~ /^name:/) { name = substr(line, 6); gsub(/["\047 \t]/, "", name) }
    if (number > 1 && line == "---") ended = 1
  }
  close(file)
  number = 1
  folder = "/" file
  sub(/\/SKILL\.md$/, "", folder)
  sub(/.*\//, "", folder)
  if (!ended) wrong("a skill begins with name and description between two lines ---")
  else if (name !~ /^[a-z0-9]+(-[a-z0-9]+)*$/) wrong("the name must have only a-z, 0-9 and single hyphens: " name)
  else if (folder != "" && name != folder) wrong("the name " name " must be the same as the folder " folder)
  if (ended && about == "") wrong("the description is missing")
}

{
  names[NR] = $0
  path = "/" $0 "/"
  do known[path] = 1; while (sub(/[^\/]+\/$/, "", path))
}
END {
  for (n = 1; n <= NR; n++) {
    file = names[n]
    if (file !~ /\.(md|markdown)$/) continue
    pages++
    check_page()
    if (file ~ /(^|\/)SKILL\.md$/) check_skill()
  }
  if (problems) { print "Problems: " problems; exit 1 }
  print "Markdown files: " pages + 0 ". Nothing is wrong."
}
'
