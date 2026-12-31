#!/usr/bin/env bash

echo "=== HEAD ==="
git rev-parse HEAD
echo "=== ORIGIN ==="
git rev-parse origin/main
echo "=== AHEAD COMMITS ==="
git --no-pager log --oneline origin/main..HEAD
echo "=== HEAD COMMIT MESSAGE ==="
git --no-pager log -1 --format=%B

echo "=== TRACKED CLEAN CHECKS ==="
git diff --quiet && echo "UNSTAGED TRACKED CLEAN"
git diff --cached --quiet && echo "STAGED CLEAN"
git status --short --branch --untracked-files=no

echo "=== ORIGIN TO HEAD PATHS ==="
git diff --name-only origin/main..HEAD > .aq_origin_head.txt
echo "ORIGIN TO HEAD COUNT:"
grep -c '^' .aq_origin_head.txt
cat .aq_origin_head.txt
echo "=== EXCLUDED IN ORIGIN TO HEAD ==="
grep -E 'AuditP2|CheckQuotientAPI|CheckWF|ReachConfluent|aq_p2_' .aq_origin_head.txt || echo "NO EXCLUDED IN ORIGIN TO HEAD"
rm -f .aq_origin_head.txt

echo "=== TRACKED FILE COUNT ==="
git ls-files | wc -l
echo "=== COMMITTED RECEIPT FILE COUNT ==="
git ls-tree -r --name-only HEAD -- evidence/degree-quotient-clean-rebuild-001 | wc -l

echo "=== COMMITTED FINAL ROOT MODULES ==="
git ls-tree --name-only HEAD -- DegreeAdd.lean DegreeEqv.lean DegreeImageMonoid.lean
git ls-tree --name-only HEAD -- DegreeMonoid.lean DegreeQuotient.lean DegreeQuotientAdd.lean
git ls-tree --name-only HEAD -- DegreeQuotientFinal.lean DegreeQuotientHom.lean
git ls-tree --name-only HEAD -- DegreeQuotientInjective.lean DegreeQuotientMonoid.lean
git ls-tree --name-only HEAD -- NormalFormExists.lean NormalUnique.lean

echo "=== COMMITTED STATUS KEY LINES ==="
git show HEAD:./STATUS.md | grep -F 'Governance: FROZEN / EXACT / NO PROMOTION'
git show HEAD:./STATUS.md | grep -F 'Publication: BLOCKED'
git show HEAD:./STATUS.md | grep -F 'promotable=false'
git show HEAD:./STATUS.md | grep -F 'degreeQuotientMap_additive_bijection'
git show HEAD:./STATUS.md | grep -F 'DERIVABLE_EXACT'
git show HEAD:./STATUS.md | grep -F 'Full toric ideal equality'
git show HEAD:./STATUS.md | grep -F 'General-n presentation'

echo "=== COMMITTED README KEY LINES ==="
git show HEAD:./README.md | grep -F 'Governance: FROZEN / EXACT / NO PROMOTION'
git show HEAD:./README.md | grep -F 'Publication: BLOCKED'
git show HEAD:./README.md | grep -F 'promotable=false'
git show HEAD:./README.md | grep -F 'not all of Z^5'
git show HEAD:./README.md | grep -F 'Full toric ideal equality remains OPEN'

echo "=== COMMITTED SOURCE SHA ==="
git show HEAD:./evidence/source.sha256 | wc -l
git show HEAD:./evidence/source.sha256 | sha256sum

echo "DONE"
