#!/usr/bin/env bash

echo "=== FILE LINE COUNTS ==="
wc -l STATUS.md README.md evidence/source.sha256

echo "=== STATUS MD ==="
cat STATUS.md

echo "=== README KEY LINES ==="
grep -inE 'promotable|blocked|frozen|exact|no promotion' README.md || echo "NO README GOVERNANCE MATCH"
grep -inE 'degreeQuotientMap_additive_bijection|NormalUnique|DegreeQuotientFinal|clean rebuild|sorryAx' README.md || echo "NO README FINAL MATCH"

echo "=== TRACKED SOURCE SHA ==="
cat evidence/source.sha256

echo "=== RECEIPT SOURCE SHA ==="
cat evidence/degree-quotient-clean-rebuild-001/source.sha256

echo "=== DIFF STATUS SOURCE SHA ORIGIN HEAD ==="
git --no-pager diff origin/main..HEAD -- STATUS.md evidence/source.sha256

echo "=== ROOT LEAN NOT IN RECEIPT ==="
ls -1 *.lean | sort > .aq_root_lean.txt
ls -1 evidence/degree-quotient-clean-rebuild-001/source | sort > .aq_receipt_lean.txt
comm -23 .aq_root_lean.txt .aq_receipt_lean.txt
echo "=== RECEIPT LEAN NOT IN ROOT ==="
comm -13 .aq_root_lean.txt .aq_receipt_lean.txt
rm -f .aq_root_lean.txt
rm -f .aq_receipt_lean.txt

echo "=== TRACKED RECEIPT LEAN ==="
git ls-files -- DegreeAdd.lean DegreeEqv.lean DegreeImageMonoid.lean
git ls-files -- DegreeMonoid.lean DegreeQuotient.lean DegreeQuotientAdd.lean
git ls-files -- DegreeQuotientFinal.lean DegreeQuotientHom.lean DegreeQuotientInjective.lean
git ls-files -- DegreeQuotientMonoid.lean Irreducible.lean IrreducibleNormal.lean
git ls-files -- NormalCases.lean NormalFormExists.lean NormalUnique.lean
git ls-files -- P2EndpointCore.lean StepDegree.lean WeightTermination.lean

echo "=== UNTRACKED RECEIPT LEAN ==="
git ls-files --others --exclude-standard -- DegreeAdd.lean DegreeEqv.lean DegreeImageMonoid.lean
git ls-files --others --exclude-standard -- DegreeMonoid.lean DegreeQuotient.lean DegreeQuotientAdd.lean
git ls-files --others --exclude-standard -- DegreeQuotientFinal.lean DegreeQuotientHom.lean DegreeQuotientInjective.lean
git ls-files --others --exclude-standard -- DegreeQuotientMonoid.lean Irreducible.lean IrreducibleNormal.lean
git ls-files --others --exclude-standard -- NormalCases.lean NormalFormExists.lean NormalUnique.lean
git ls-files --others --exclude-standard -- P2EndpointCore.lean StepDegree.lean WeightTermination.lean

echo "=== STRAY ROOT DUPLICATE CHECK ==="
proot-distro login ubuntu --bind "$HOME/AQARION-LEAN:/root/AQL" -- bash -lc '
cd /root/AQL
cd P2-SEMIGROUP
cd p2-endpoint-presentation
cd evidence
cd degree-quotient-clean-rebuild-001
pwd
sha256sum /build.log build.log
sha256sum /source.sha256 source.sha256
sha256sum /LEAN_VERSION.txt LEAN_VERSION.txt
sha256sum /LEAN_TOOLCHAIN.txt LEAN_TOOLCHAIN.txt
diff -qr /source source
touch /root/.aq_stray_ok
cmp -s /build.log build.log || rm -f /root/.aq_stray_ok
cmp -s /source.sha256 source.sha256 || rm -f /root/.aq_stray_ok
cmp -s /LEAN_VERSION.txt LEAN_VERSION.txt || rm -f /root/.aq_stray_ok
cmp -s /LEAN_TOOLCHAIN.txt LEAN_TOOLCHAIN.txt || rm -f /root/.aq_stray_ok
diff -qr /source source >/dev/null || rm -f /root/.aq_stray_ok
if [ -e /root/.aq_stray_ok ]; then
  rm -f /root/.aq_stray_ok
  echo "STRAY ROOT DUPLICATES IDENTICAL"
  rm -rf /source
  rm -f /build.log
  rm -f /source.sha256
  rm -f /LEAN_VERSION.txt
  rm -f /LEAN_TOOLCHAIN.txt
  echo "STRAY ROOT CLEANUP DONE"
  ls -ld /source /build.log /source.sha256 /LEAN_VERSION.txt /LEAN_TOOLCHAIN.txt 2>/dev/null
  echo "STRAY ROOT ABSENCE CHECK DONE"
else
  echo "STRAY ROOT RETAINED"
fi
'

echo "DONE"
