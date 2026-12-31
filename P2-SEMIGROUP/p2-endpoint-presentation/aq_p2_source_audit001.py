#!/usr/bin/env python3

from pathlib import Path
import hashlib
import re
import shutil
import subprocess
import sys

ROOT = Path.cwd()
EVIDENCE = ROOT / "evidence" / "normal-form-source-audit-001"
SOURCE = EVIDENCE / "source"

FILES = [
    "P2EndpointCore.lean",
    "WeightTermination.lean",
    "StepDegree.lean",
    "Irreducible.lean",
    "IrreducibleNormal.lean",
    "NormalCases.lean",
    "NormalUnique.lean",
    "NormalFormExists.lean",
    "ReachConfluent.lean",
    "DegreeEqv.lean",
]

DECL = re.compile(
    r"^\s*(?:@\[[^\]]*\]\s*)?"
    r"(?:private\s+|protected\s+|noncomputable\s+)*"
    r"(theorem|lemma|def|inductive|structure|abbrev|instance)\s+"
    r"([A-Za-z0-9_'.]+)"
)

def run(args):
    try:
        p = subprocess.run(
            args, cwd=ROOT, text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False
        )
        return p.stdout.strip()
    except Exception as exc:
        return "UNAVAILABLE: " + str(exc)

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

if EVIDENCE.exists():
    print("STOP: evidence directory already exists:")
    print(EVIDENCE)
    print("Do not overwrite an earlier audit.")
    sys.exit(2)

SOURCE.mkdir(parents=True)

inventory = []
missing = []

for name in FILES:
    src = ROOT / name

    if not src.is_file():
        missing.append(name)
        continue

    dst = SOURCE / name
    shutil.copy2(src, dst)

    lines = src.read_text(
        encoding="utf-8",
        errors="replace"
    ).splitlines()

    inventory.append("")
    inventory.append("=" * 72)
    inventory.append("FILE: " + name)
    inventory.append("LINES: " + str(len(lines)))
    inventory.append("SHA256: " + sha256(src))
    inventory.append("IMPORTS:")

    imports = [
        (i, line.strip())
        for i, line in enumerate(lines, 1)
        if re.match(r"^\s*import\s+", line)
    ]

    if imports:
        inventory.extend(
            f"  L{i}: {line}" for i, line in imports
        )
    else:
        inventory.append("  NONE")

    inventory.append("DECLARATIONS:")

    found = False
    for i, line in enumerate(lines, 1):
        match = DECL.match(line)
        if match:
            found = True
            inventory.append(
                f"  L{i}: {match.group(1)} {match.group(2)}"
            )

    if not found:
        inventory.append("  NO MATCHES")

    inventory.append("FIRST 12 LINES:")
    for i, line in enumerate(lines[:12], 1):
        inventory.append(f"  {i:04d}: {line}")

(EVIDENCE / "inventory.txt").write_text(
    "\n".join(inventory) + "\n",
    encoding="utf-8"
)

(EVIDENCE / "missing-files.txt").write_text(
    "\n".join(missing) if missing else "NONE",
    encoding="utf-8"
)

(EVIDENCE / "git-status.txt").write_text(
    "GIT HEAD:\n" + run(["git", "rev-parse", "HEAD"]) +
    "\n\nGIT STATUS:\n" + run(["git", "status", "--short"]) +
    "\n",
    encoding="utf-8"
)

(EVIDENCE / "LEAN_VERSION.txt").write_text(
    run(["proot-distro", "login", "ubuntu",
         "--", "bash", "-lc",
         "source ~/.elan/env && lean --version"]) + "\n",
    encoding="utf-8"
)

toolchain = ROOT / "lean-toolchain"
(EVIDENCE / "LEAN_TOOLCHAIN.txt").write_text(
    toolchain.read_text(encoding="utf-8")
    if toolchain.exists()
    else "MISSING\n",
    encoding="utf-8"
)

manifest = []
for path in sorted(EVIDENCE.rglob("*")):
    if path.is_file() and path.name != "SHA256SUMS":
        rel = path.relative_to(EVIDENCE)
        manifest.append(
            f"{sha256(path)}  {rel.as_posix()}"
        )

(EVIDENCE / "SHA256SUMS").write_text(
    "\n".join(manifest) + "\n",
    encoding="utf-8"
)

print("AQARION P2 SOURCE AUDIT 001")
print("MODE=READ_ONLY_SOURCE_CAPTURE")
print("FILES_EXPECTED=", len(FILES))
print("FILES_CAPTURED=", len(FILES) - len(missing))
print("FILES_MISSING=", len(missing))
print("EVIDENCE=", EVIDENCE)
print("")

print("=== SOURCE INVENTORY ===")
print((EVIDENCE / "inventory.txt").read_text())

print("=== GIT STATUS ===")
print((EVIDENCE / "git-status.txt").read_text())

print("=== TOOLCHAIN ===")
print((EVIDENCE / "LEAN_VERSION.txt").read_text())
print((EVIDENCE / "LEAN_TOOLCHAIN.txt").read_text())

print("=== CHECKSUM VERIFICATION ===")
for line in manifest:
    digest, rel = line.split("  ", 1)
    path = EVIDENCE / rel
    if sha256(path) != digest:
        print("FAIL:", rel)
        sys.exit(1)
    print("OK:", rel)

if missing:
    print("SOURCE AUDIT INCOMPLETE")
    sys.exit(1)

print("")
print("SOURCE AUDIT 001 CAPTURE PASS")
