# This looks into the Markdown files of this repository. It finds:
# - links that lead to no file in Git
# - skills (files named SKILL.md) that agents cannot load: the name is not that of the folder, or the description is missing
# It does not look at web addresses, at links that begin with "/", at the heading after a "#", at lines that begin with four spaces, or at examples in code, `<pre>` or a comment.
# To switch it off, delete this file. GitHub then skips it. If AGENTS.md has a row with its name, delete that too.
# Nothing is installed: Git needs sh and awk itself, and brings them along on Windows.
# On Windows, the lines of this file may end in a way that sh cannot read. The next line repairs that:
sed "1,/^sed/d" "$0" | tr -d "\r" | sh; exit #

LC_ALL=C
export LC_ALL
git -c core.quotePath=false ls-files | awk '
function wrong(what) { print file ":" number ": " what; problems++ }

function check_link(link,    path, shown) {
  shown = link
  sub(/[#?].*/, "", link)
  if (link ~ /^\// || link ~ /^[A-Za-z][A-Za-z0-9+.-]*:/ || link !~ /[.\/][^.]/) return
  gsub(/%20/, " ", link)
  if (link ~ /%/) return
  path = "/" file
  sub(/[^\/]*$/, "", path)  # the folder of the page
  path = path link "/"
  while (sub(/\/\.?\//, "/", path)) continue
  while (path !~ /^\/\.\.\// && sub(/\/[^\/]+\/\.\.\//, "/", path)) continue
  if (path ~ /^\/\.\.\//) return  # out of the repository, such as ../../issues on GitHub
  if (!(path in known)) wrong("the link " shown " leads to no file in Git. Is the file new? Run git add first")
}

# Only what is plainly a link on one line counts. Whatever could be an example is skipped: a missed link is better than a false alarm.
function check_page(    line, mark, fence, comment, start, link) {
  number = 0
  while ((getline line < file) > 0) {
    number++
    sub(/\r$/, "", line)
    sub(/^( *>)+ ?/, "", line)
    if (!comment && match(line, /^[ \t]*([-*+] +|[0-9]+[.)] +)?(```+|~~~+)/)) {  # code between ``` or ~~~
      mark = substr(line, 1, RLENGTH)
      sub(/^[^`~]*/, "", mark)
      line = substr(line, RLENGTH + 1)
      if (!fence && line !~ /`/) fence = mark
      else if (fence && index(mark, fence) == 1 && line ~ /^[ \t]*$/) fence = ""
      continue
    }
    if (fence) continue
    if (line ~ /<!--|<pre/) comment = 1
    if (comment) { if (line ~ /-->|<\/pre>/) comment = 0; continue }
    gsub(/`[^`]+`/, "", line)
    if (line ~ /^(    |\t)|`|\\/) continue
    if (line ~ /^ *\[[^]^][^]]*\]: +[^ ]+ *$/) { sub(/^ *\[[^]]*\]: +/, "", line); gsub(/^<|>? *$/, "", line); check_link(line) }
    else while (match(line, /\[[^][]*\]\([^][ ()<>{}$]+( +("[^"]*"|\047[^\047]*\047))?\)/)) {
      start = RSTART
      link = substr(line, start, RLENGTH)
      line = substr(line, 1, start - 1) "x" substr(line, start + RLENGTH)
      sub(/^[^]]*\]\(/, "", link)
      sub(/[ )].*/, "", link)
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
    if (line ~ /^(name|description):/) sub(/[ \t]+#.*/, "", line)  # a comment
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
    if (line ~ /^name:/) { name = substr(line, 6); gsub(/^["\047 \t]+|["\047 \t]+$/, "", name) }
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
