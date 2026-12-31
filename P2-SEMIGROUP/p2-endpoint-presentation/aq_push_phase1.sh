#!/usr/bin/env bash
echo "=== PUSH AQARION-LEAN MAIN ==="
cd ../..
pwd
git fetch origin main
echo "HEAD"
git rev-parse HEAD
echo "ORIGIN_MAIN_BEFORE"
git rev-parse origin/main
git --no-pager log --oneline origin/main..HEAD
if git merge-base --is-ancestor origin/main HEAD; then
  git push origin main
else
  echo "PUSH BLOCKED: origin/main is not ancestor of HEAD"
fi
echo "ORIGIN_MAIN_AFTER"
git rev-parse origin/main
git status --short --branch --untracked-files=no
cd P2-SEMIGROUP
cd p2-endpoint-presentation
echo "=== ROUTE AUDIT ==="
python3 aq_route_audit.py
