#!/usr/bin/env bash

echo "=== GIT HEAD ==="
git rev-parse HEAD

echo "=== ORIGIN MAIN ==="
git rev-parse origin/main

echo "=== TRACKED STATUS ==="
git status --short --branch --untracked-files=no

echo "=== PRESERVE CLEAN REBUILD RECEIPT ==="
proot-distro login ubuntu --bind "$HOME/AQARION-LEAN:/root/AQL" -- bash -lc '
echo "=== STRAY ROOT CHECK ==="
ls -ld /source /build.log /source.sha256 /LEAN_VERSION.txt /LEAN_TOOLCHAIN.txt 2>/dev/null
echo "STRAY ROOT CHECK DONE"
cd /root/AQL/P2-SEMIGROUP/p2-endpoint-presentation/evidence
if [ ! -d /tmp/aqarion-p2-clean-LiMkcr ]; then
  echo "FAIL: clean build directory missing"
elif [ -e degree-quotient-clean-rebuild-001 ]; then
  echo "STOP: receipt already exists"
else
  mkdir -p degree-quotient-clean-rebuild-001/source
  cp /tmp/aqarion-p2-clean-LiMkcr/*.lean degree-quotient-clean-rebuild-001/source/
  cp /tmp/aqarion-p2-clean-LiMkcr/build.log degree-quotient-clean-rebuild-001/
  cp /tmp/aqarion-p2-clean-LiMkcr/source.sha256 degree-quotient-clean-rebuild-001/
  source ~/.elan/env
  lean --version > degree-quotient-clean-rebuild-001/LEAN_VERSION.txt
  printf "%s\n" "leanprover/lean4:v4.35.0-rc4" > degree-quotient-clean-rebuild-001/LEAN_TOOLCHAIN.txt
  cd degree-quotient-clean-rebuild-001
  find source -type f -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS
  sha256sum build.log source.sha256 LEAN_VERSION.txt LEAN_TOOLCHAIN.txt >> SHA256SUMS
  echo "=== RECEIPT VERIFY ==="
  sha256sum -c SHA256SUMS
  echo "SOURCE COUNT:"
  find source -type f | wc -l
  echo "=== FINAL THEOREM ==="
  grep degreeQuotientMap_additive_bijection build.log
  if grep -q sorryAx build.log; then
    echo "CLEAN REBUILD RECEIPT FAIL: sorryAx"
  else
    echo "CLEAN REBUILD RECEIPT PASS"
  fi
fi
'

echo "DONE"
