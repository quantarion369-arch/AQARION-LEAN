#!/usr/bin/env bash

echo "=== ROOT COPIES MATCH RECEIPT SOURCE SHA ==="
sha256sum -c evidence/degree-quotient-clean-rebuild-001/source.sha256

echo "=== RECEIPT VERIFY ==="
cd evidence
cd degree-quotient-clean-rebuild-001
sha256sum -c SHA256SUMS
cd ..
cd ..
pwd

echo "=== UPDATE TRACKED SOURCE SHA ==="
cd evidence
cp degree-quotient-clean-rebuild-001/source.sha256 source.sha256
cd ..
sha256sum evidence/source.sha256
wc -l evidence/source.sha256

echo "=== STAGE EXACT BOUNDARY ==="
git add README.md STATUS.md evidence/source.sha256
git add DegreeAdd.lean DegreeEqv.lean DegreeImageMonoid.lean
git add DegreeMonoid.lean DegreeQuotient.lean DegreeQuotientAdd.lean
git add DegreeQuotientFinal.lean DegreeQuotientHom.lean
git add DegreeQuotientInjective.lean DegreeQuotientMonoid.lean
git add NormalFormExists.lean
git add evidence/degree-quotient-clean-rebuild-001

echo "=== STAGED NAME STATUS ==="
git --no-pager diff --cached --name-status

echo "=== STAGED STAT ==="
git --no-pager diff --cached --stat

echo "=== UNSTAGED TRACKED ==="
git --no-pager diff --name-status

echo "=== TRACKED STATUS ==="
git status --short --branch --untracked-files=no

echo "DONE"
