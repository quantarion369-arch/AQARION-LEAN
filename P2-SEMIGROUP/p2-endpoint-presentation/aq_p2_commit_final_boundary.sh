#!/usr/bin/env bash

echo "=== PRECOMMIT CHECKS ==="
touch .aq_commit_ok
git diff --quiet || rm -f .aq_commit_ok
git diff --cached --quiet && rm -f .aq_commit_ok
git diff --cached --name-only > .aq_staged.txt
grep -c '^' .aq_staged.txt > .aq_staged_count.txt
echo "STAGED COUNT:"
cat .aq_staged_count.txt
grep -qx '37' .aq_staged_count.txt || rm -f .aq_commit_ok
grep -E 'AuditP2|CheckQuotientAPI|CheckWF|ReachConfluent|aq_p2_' .aq_staged.txt && rm -f .aq_commit_ok || echo "NO EXCLUDED STAGED"
grep -q 'DegreeQuotientFinal.lean' .aq_staged.txt || rm -f .aq_commit_ok
grep -q 'degree-quotient-clean-rebuild-001/SHA256SUMS' .aq_staged.txt || rm -f .aq_commit_ok

if [ -e .aq_commit_ok ]; then
  rm -f .aq_commit_ok
  rm -f .aq_staged.txt
  rm -f .aq_staged_count.txt
  echo "=== COMMIT LOCAL ONLY ==="
  git commit -m "P2 endpoint: prove degree quotient additive bijection" -m "Exact scope: Quotient rewriteSetoid to attainable DegreeImage." -m "Governance: FROZEN / EXACT / NO PROMOTION. Publication BLOCKED. promotable=false." -m "Evidence: degree-quotient-clean-rebuild-001, 18 sources, final axioms propext, Classical.choice, Quot.sound."
  echo "COMMIT COMMAND DONE"
else
  rm -f .aq_commit_ok
  rm -f .aq_staged.txt
  rm -f .aq_staged_count.txt
  echo "COMMIT NOT RUN"
fi

echo "=== GIT HEAD ==="
git rev-parse HEAD
echo "=== ORIGIN MAIN ==="
git rev-parse origin/main
echo "=== LOCAL COMMITS AHEAD ==="
git --no-pager log --oneline origin/main..HEAD
echo "=== TRACKED STATUS ==="
git status --short --branch --untracked-files=no
echo "=== HEAD STAT TAIL ==="
git --no-pager diff --stat HEAD^..HEAD | tail -n 5

echo "DONE"
