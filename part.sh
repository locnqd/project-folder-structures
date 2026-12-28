#!/bin/sh
# temporary probe: what does the line give the script?
echo "args=$# [$1] [$2] [$3]"
echo "pwd=$(pwd)"
echo "GIT_PREFIX=[$GIT_PREFIX] 0=[$0] CDPATH=[$CDPATH]"
for tool in sed grep find cut sort mktemp tr head awk wc rm mkdir rmdir cat cp ls dirname uniq; do
  echo "$tool: $(command -v "$tool" || echo MISSING)"
done
git --version
