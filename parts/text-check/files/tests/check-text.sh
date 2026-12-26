# Finds links between the Markdown files of this repository that lead to no file, and skills that agents cannot load.
# It needs only Git: on Windows, Git brings sh and awk along.
# It does not look at web addresses, at links that begin with "/", or at the heading after a "#".
# Git may write this file with the line ends of Windows, which sh cannot read. So sh gets the rest without them:
sed "1,/^sed/d" "$0" | tr -d "\r" | sh; exit #

LC_ALL=C
export LC_ALL
git -c core.quotePath=false ls-files | awk '
function wrong(file, number, what) {
  print file ":" number ": " what
  problems++
}

# "%20" stands for a space
function decoded(text,    result, high, low) {
  while (match(text, /%[0-9A-Fa-f][0-9A-Fa-f]/)) {
    high = index(hex, tolower(substr(text, RSTART + 1, 1))) - 1
    low = index(hex, tolower(substr(text, RSTART + 2, 1))) - 1
    result = result substr(text, 1, RSTART - 1) sprintf("%c", high * 16 + low)
    text = substr(text, RSTART + 3)
  }
  return result text
}

function check_link(file, number, link,    path, words, count, i, depth, parts) {
  sub(/^[ \t]+/, "", link)
  if (link ~ /^</) { sub(/^</, "", link); sub(/>.*/, "", link) }
  else sub(/[ \t].*/, "", link)
  path = link
  sub(/[#?].*/, "", path)
  if (path == "" || path ~ /^\// || path ~ /^[A-Za-z][A-Za-z0-9+.-]*:/) return
  words = file
  if (!sub(/\/[^\/]*$/, "", words)) words = ""
  count = split(words "/" decoded(path), parts, "/")
  words = ""
  depth = 0
  for (i = 1; i <= count; i++) {
    if (parts[i] == "" || parts[i] == ".") continue
    if (parts[i] != "..") { depth++; words = words "/" parts[i] }
    else if (depth-- > 0) sub(/\/[^\/]*$/, "", words)
    else break
  }
  if (depth < 0 || (words != "" && !(substr(words, 2) in known)))
    wrong(file, number, "the link " link " leads to no file in Git. Is the file new? Run git add first")
}

function check_page(file,    line, link, start, number, fence, mark, size) {
  while ((getline line < file) > 0) {
    number++
    sub(/\r$/, "", line)
    # Examples between ``` or ~~~ are no links
    start = line
    sub(/^[ \t>]+/, "", start)
    if (!fence) sub(/^([-*+]|[0-9]+[.)])[ \t]+/, "", start)
    if (start ~ /^(```|~~~)/) {
      size = 3
      while (substr(start, size + 1, 1) == substr(start, 1, 1)) size++
      if (!fence && (start ~ /^~/ || substr(start, size + 1) !~ /`/)) {
        fence = size
        mark = substr(start, 1, 1)
        continue
      }
      if (fence && substr(start, 1, 1) == mark && size >= fence && substr(start, size + 1) ~ /^[ \t]*$/) {
        fence = 0
        continue
      }
    }
    if (fence) continue
    gsub(/``([^`]|`[^`])*``/, "", line)
    gsub(/`[^`]*`/, "", line)
    gsub(/<!--.*-->/, "", line)
    if (line ~ /^ *\[[^]^][^]]*\]:[ \t]*[^ \t]/) {
      sub(/^ *\[[^]]*\]:/, "", line)
      check_link(file, number, line)
      continue
    }
    while (match(line, /\]\([^()]*(\([^()]*\)[^()]*)*\)/)) {
      link = substr(line, RSTART + 2, RLENGTH - 3)
      line = substr(line, RSTART + RLENGTH)
      check_link(file, number, link)
    }
  }
  close(file)
}

function check_skill(file,    line, number, folder, name, about, inside, last) {
  while ((getline line < file) > 0) {
    number++
    sub(/\r$/, "", line)
    if (number == 1) { if (line != "---") break; continue }
    if (line == "---") { inside = 1; break }
    if (line ~ /^name:/) { name = line; sub(/^name:[ \t]*/, "", name); gsub(/["\047 \t]/, "", name) }
    if (line ~ /^description:/) {
      about = line
      sub(/^description:[ \t]*/, "", about)
      if (about ~ /^[^"\047|>].*: /) wrong(file, number, "put the description in quotes, because it has a colon")
      if (about ~ /^[|>][-+]?[ \t]*$/) about = ""
      last = "description"
    } else if (line ~ /^[ \t]+[^ \t]/ && last == "description") about = about line
    else last = ""
  }
  close(file)
  if (!inside) { wrong(file, 1, "a skill begins with name and description between two lines ---"); return }
  folder = file
  sub(/\/?SKILL\.md$/, "", folder)
  sub(/.*\//, "", folder)
  if (name !~ /^[a-z0-9]+(-[a-z0-9]+)*$/) wrong(file, 1, "the name must have only a-z, 0-9 and single hyphens: " name)
  else if (folder != "" && name != folder) wrong(file, 1, "the name " name " must be the same as the folder " folder)
  gsub(/["\047 \t]/, "", about)
  if (about == "") wrong(file, 1, "the description is missing")
}

BEGIN { hex = "0123456789abcdef" }
{
  names[NR] = $0
  path = $0
  known[path] = 1
  while (sub(/\/[^\/]*$/, "", path)) known[path] = 1
}
END {
  for (n = 1; n <= NR; n++) {
    if (names[n] !~ /\.(md|markdown)$/) continue
    pages++
    check_page(names[n])
    if (names[n] ~ /(^|\/)SKILL\.md$/) check_skill(names[n])
  }
  if (problems) { print "Problems: " problems; exit 1 }
  print "Markdown files: " pages + 0 ". Nothing is wrong."
}
'
