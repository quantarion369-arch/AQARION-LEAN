import os
import subprocess
from collections import Counter

home = os.path.expanduser("~")
env = dict(os.environ)
env["GIT_TERMINAL_PROMPT"] = "0"

def J(*parts):
    return os.path.join(home, *parts)

def git(repo, args):
    return subprocess.run(["git", "-C", repo] + args, text=True, capture_output=True, timeout=90, env=env)

def gout(repo, args):
    return git(repo, args).stdout.strip()

def head_lines(label, path, limit=30):
    print("=== HEAD " + label + " ===")
    print(os.path.relpath(path, home))
    if os.path.isfile(path):
        with open(path, "r", errors="ignore") as f:
            for i, line in enumerate(f):
                if i >= limit:
                    break
                print(line.rstrip())
    else:
        print("MISSING")
    print()

aq = J("AQARION")
lean = J("AQARION-LEAN")

print("=== PRIMARY STATUS AFTER PHASE2 ===")
for label, repo in [("AQARION", aq), ("AQARION-LEAN", lean)]:
    print(label + " HEAD " + gout(repo, ["rev-parse", "HEAD"]))
    print(label + " ORIGIN_MAIN " + gout(repo, ["rev-parse", "origin/main"]))
    print(label + " BEHIND_AHEAD " + gout(repo, ["rev-list", "--left-right", "--count", "origin/main...HEAD"]))
    print(gout(repo, ["status", "--short", "--branch", "--untracked-files=normal"]))
    print()

print("=== LEAN CLONE HEADS ===")
for label, repo in [
    ("report-d", J("aq_lean_report_D6pH0Upo", "L")),
    ("report-x", J("aq_lean_report_X5q0xPu1", "L")),
    ("facets", J("aq_facets_stc7snXK", "L")),
    ("trace", J("aq_trace_BJIEILUi", "L")),
]:
    print("--- " + label + " ---")
    print("branch " + gout(repo, ["branch", "--show-current"]))
    print("head " + gout(repo, ["rev-parse", "HEAD"]))
    print("clone_origin_main " + gout(repo, ["rev-parse", "origin/main"]))
    print("behind_ahead " + gout(repo, ["rev-list", "--left-right", "--count", "origin/main...HEAD"]))
    print("unique")
    print(gout(repo, ["log", "--oneline", "origin/main..HEAD"]))
    print("diff_stat")
    for line in gout(repo, ["diff", "--stat", "origin/main...HEAD"]).splitlines()[-25:]:
        print(line)
    print("log5")
    print(gout(repo, ["log", "--oneline", "-5"]))
    print()

head_lines("primary P2Skeleton", J("AQARION-LEAN", "P2-SEMIGROUP", "p2-mathlib", "P2Skeleton.lean"), 40)
print("=== UNITTRACE TRACKED ===")
hits = [p for p in gout(lean, ["ls-files"]).splitlines() if "UnitTrace" in p or "P2Skeleton" in p]
for p in hits:
    print(p)
print()

head_lines("release RUN_ONE.sh", J("AQARION-release-control-u7qcntie", "checkout", "RUN_ONE.sh"), 40)
head_lines("AQARION-RAG api.py", J("AQARION", "AQARION-QUANTARION-AI", "PACKAGES", "AQARION-RAG", "api.py"), 50)

print("=== AQARION CONTENT GREP FASTAPI UVICORN ===")
for term in ["fastapi", "uvicorn", "FastAPI"]:
    r = git(aq, ["grep", "-I", "-n", "-i", term, "HEAD", "--", "*.py"])
    lines = r.stdout.strip().splitlines() if r.stdout.strip() else []
    print(term + " hits=" + str(len(lines)))
    for line in lines[:40]:
        print(line)
print()

print("=== AQARION TRACKED STRUCTURE HITS ===")
tracked = gout(aq, ["ls-files"]).splitlines()
for pattern in ["aq-fdds", "AQ-FDDS", "sequence", "EXP-007", "3IA", "yang-mills-audit", "claim", "exact_pack", "P2-SEMIGROUP", "AQARION-RAG"]:
    hits = [p for p in tracked if pattern.lower() in p.lower()]
    print(pattern + " hits=" + str(len(hits)))
    for p in hits[:30]:
        print(p)
    print()

print("=== YM ARCHIVE REFERENCED BY C.PY ===")
archive = J("AQARION-resolution-evidence-20261114T171514834259Z.tar.gz")
print(os.path.relpath(archive, home))
print("exists=" + str(os.path.exists(archive)))
if os.path.isfile(archive):
    print("bytes=" + str(os.path.getsize(archive)))
print()

print("=== LEAN ENDPOINT EVIDENCE DIRS ===")
evidence = J("AQARION-LEAN", "P2-SEMIGROUP", "p2-endpoint-presentation", "evidence")
if os.path.isdir(evidence):
    for name in sorted(os.listdir(evidence)):
        path = os.path.join(evidence, name)
        if os.path.isdir(path):
            count = 0
            total = 0
            exts = Counter()
            for root, dirs, files in os.walk(path):
                dirs[:] = [d for d in dirs if d != ".git"]
                for fn in files:
                    count += 1
                    total += os.path.getsize(os.path.join(root, fn))
                    exts[os.path.splitext(fn)[1]] += 1
            print(name + " files=" + str(count) + " bytes=" + str(total) + " exts=" + str(exts.most_common()))
print("DONE")
