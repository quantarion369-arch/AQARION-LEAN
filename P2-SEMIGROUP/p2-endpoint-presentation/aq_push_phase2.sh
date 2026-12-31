#!/usr/bin/env bash
echo "=== MERGE AND PUSH AQARION-LEAN MAIN ==="
cd ../..
pwd
git fetch origin main
echo "HEAD_BEFORE"
git rev-parse HEAD
echo "ORIGIN_MAIN_BEFORE"
git rev-parse origin/main
git status --short --branch --untracked-files=no
if git merge-base --is-ancestor origin/main HEAD; then
  echo "ORIGIN_ALREADY_INTEGRATED"
else
  git merge --no-ff origin/main -m "Merge origin/main counting sources" -m "Governance: FROZEN / EXACT / NO PROMOTION. Publication BLOCKED. promotable=false."
fi
echo "HEAD_AFTER_MERGE"
git rev-parse HEAD
git --no-pager log --oneline -5
git push origin main
echo "ORIGIN_MAIN_AFTER_PUSH"
git rev-parse origin/main
git status --short --branch --untracked-files=no

echo "=== FAST-FORWARD AND PUSH AQARION MAIN ==="
cd ~
cd AQARION
pwd
git fetch origin main
echo "HEAD_BEFORE"
git rev-parse HEAD
echo "ORIGIN_MAIN_BEFORE"
git rev-parse origin/main
echo "PUBLIC_IMPORT_REF"
git rev-parse refs/preservation/public-import
git status --short --branch --untracked-files=no
if git merge-base --is-ancestor HEAD refs/preservation/public-import; then
  git merge --ff-only refs/preservation/public-import
else
  echo "AQARION FF BLOCKED: HEAD is not ancestor of public-import"
fi
echo "HEAD_AFTER_FF"
git rev-parse HEAD
git --no-pager log --oneline -8
git push origin main
echo "ORIGIN_MAIN_AFTER_PUSH"
git rev-parse origin/main
git status --short --branch --untracked-files=no

echo "=== REMAINING AUDIT ==="
cd ~
cd AQARION-LEAN
cd P2-SEMIGROUP
cd p2-endpoint-presentation
python3 aq_remaining_audit.py
