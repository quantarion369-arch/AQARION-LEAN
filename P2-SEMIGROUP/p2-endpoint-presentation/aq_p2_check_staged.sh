#!/usr/bin/env bash

ok=1

echo "=== RESTORE WORKTREE HASH FILE FROM INDEX ==="
git restore --worktree -- evidence/source.sha256 || ok=0

echo "=== VERIFY SOURCE MANIFEST ==="
sha256sum -c evidence/source.sha256 || ok=0

echo "=== STAGED COMPILE CODE ==="
codeval=$(git show :evidence/normal-unique.exit)
printf '%s\n' "$codeval"
if [ "$codeval" != "0" ]; then
  ok=0
fi

echo "=== STAGED COMPILE LOG ==="
log=$(git show :evidence/normal-unique.log)
printf '%s\n' "$log"
case "$log" in
  *sorryAx*)
    ok=0
    ;;
esac

echo "=== STAGED FILES ==="
staged=$(git diff --cached --name-status)
printf '%s\n' "$staged"
count=$(printf '%s\n' "$staged" | grep -c .)
echo "STAGED COUNT: $count"
if [ "$count" != "5" ]; then
  ok=0
fi

echo "=== UNSTAGED TRACKED CHANGES ==="
unstaged=$(git diff --name-status)
printf '%s\n' "$unstaged"
if [ -n "$unstaged" ]; then
  ok=0
fi

if [ "$ok" = "1" ]; then
  echo "STAGED NORMAL UNIQUE CHECK PASS"
else
  echo "STAGED NORMAL UNIQUE CHECK FAIL"
fi
