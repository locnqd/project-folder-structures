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

function check_link(link,    path, rest, out) {
  sub(/^[ \t]+/, "", link)
  sub(/[ \t]+$/, "", link)
  if (link ~ /^</) {
    if (link !~ /^<[^<>]*>([ \t]+("[^"]*"|\047[^\047]*\047|\([^)]*\)))?$/) return
    sub(/^</, "", link)
    sub(/>.*/, "", link)
  } else {
    if (link !~ /^[^ \t<>]+([ \t]+("[^"]*"|\047[^\047]*\047|\([^)]*\)))?$/) return
    sub(/[ \t].*/, "", link)
  }
  rest = link
  sub(/[#?].*/, "", rest)
  if (rest == "" || rest ~ /^\// || rest ~ /^[A-Za-z][A-Za-z0-9+.-]*:/) return
  if (index(rest, "\\")) {
    out = ""
    while (match(rest, /\\[][!"#$%&()*+,.\/:;<=>?@\\^_`{|}~\047-]/)) {
      out = out substr(rest, 1, RSTART - 1) substr(rest, RSTART + 1, 1)
      rest = substr(rest, RSTART + 2)
    }
    rest = out rest
  }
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

function strip_code(s,    out, rest, i, k, pos, j, n) {
  if (!index(s, "`")) return s
  out = ""
  while ((i = index(s, "`")) > 0) {
    out = out substr(s, 1, i - 1)
    k = 1
    while (substr(s, i + k, 1) == "`") k++
    rest = substr(s, i + k)
    pos = 0
    j = 1
    while (j <= length(rest)) {
      if (substr(rest, j, 1) == "`") {
        n = 1
        while (substr(rest, j + n, 1) == "`") n++
        if (n == k) { pos = j; break }
        j += n
      } else {
        n = index(substr(rest, j), "`")
        if (!n) break
        j += n - 1
      }
    }
    if (pos) s = substr(rest, pos + k)
    else { out = out substr(s, i, k); s = rest }
  }
  return out s
}

function update_depth(s, depth,    i, c, n) {
  if (!index(s, "[") && !index(s, "]")) return depth
  n = length(s)
  for (i = 1; i <= n; i++) {
    c = substr(s, i, 1)
    if (c == "\\") { i++; continue }
    if (c == "[") depth++
    else if (c == "]" && depth > 0) depth--
  }
  return depth
}

function escaped_end(s,    n, bs) {
  n = length(s)
  bs = 0
  while (n - bs > 0 && substr(s, n - bs, 1) == "\\") bs++
  return bs % 2
}

function check_page(    line, body, text, before, link, fence, mark, size, list, empty, code, comment, depth, pos, end) {
  number = 0
  empty = 1
  while ((getline line < file) > 0) {
    number++
    sub(/\r$/, "", line)
    if (comment) {
      pos = index(line, "-->")
      if (!pos) continue
      line = substr(line, pos + 3)
      comment = 0
    }
    body = line
    sub(/^([ \t]*> ?)+/, "", body)
    text = body
    sub(/^[ \t]+/, "", text)
    if (!fence && text ~ /^([-*+]|[0-9]+[.)])[ \t]/) { list = 1; sub(/^[^ \t]+[ \t]+/, "", text) }
    else if (body ~ /^[^ \t]/) list = 0
    # Examples of code are no links: between ``` or ~~~, or four spaces in after an empty line, but not in a list
    if (text ~ /^(```|~~~)/) {
      size = 3
      while (substr(text, size + 1, 1) == substr(text, 1, 1)) size++
      if (!fence && (text ~ /^~/ || substr(text, size + 1) !~ /`/)) { fence = size; mark = substr(text, 1, 1); depth = 0; continue }
      if (fence && substr(text, 1, 1) == mark && size >= fence && substr(text, size + 1) ~ /^[ \t]*$/) { fence = 0; continue }
    }
    if (fence) continue
    code = !list && (empty || code) && body ~ /^(    |\t)/
    empty = body ~ /^[ \t]*$/
    if (empty) depth = 0
    if (code) continue
    line = strip_code(body)
    while ((pos = index(line, "<!--")) > 0) {
      end = index(substr(line, pos + 4), "-->")
      if (end) line = substr(line, 1, pos - 1) substr(line, pos + 6 + end)
      else { line = substr(line, 1, pos - 1); comment = 1; break }
    }
    if (line ~ /^ ? ? ?\[[^]^][^]]*\]:[ \t]*(<[^<>]*>|[^ \t<>]+)([ \t]+("[^"]*"|\047[^\047]*\047|\([^)]*\)))?[ \t]*$/) { sub(/^ *\[[^]]*\]:/, "", line); check_link(line); depth = 0 }
    else {
      while (match(line, /\]\([^()]*(\([^()]*\)[^()]*)*\)/)) {
        before = substr(line, 1, RSTART - 1)
        link = substr(line, RSTART + 2, RLENGTH - 3)
        line = substr(line, RSTART + RLENGTH)
        depth = update_depth(before, depth)
        if (!escaped_end(before) && depth > 0) {
          depth--
          check_link(link)
        }
      }
      depth = update_depth(line, depth)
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
  sub(/\r$/, "")
  names[NR] = $0
  path = "/" $0 "/"
  do known[path] = 1; while (sub(/[^\/]+\/$/, "", path))
}
END {
  for (n = 1; n <= NR; n++) {
    file = names[n]
    if (tolower(file) !~ /\.(md|markdown)$/) continue
    pages++
    check_page()
    if (file ~ /(^|\/)SKILL\.md$/) check_skill()
  }
  if (problems) { print "Problems: " problems; exit 1 }
  print "Markdown files: " pages + 0 ". Nothing is wrong."
}
'
