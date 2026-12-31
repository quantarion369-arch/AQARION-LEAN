import os
import re
import subprocess
import hashlib
from collections import Counter

home = os.path.expanduser("~")
env = dict(os.environ)
env["GIT_TERMINAL_PROMPT"] = "0"

def J(*parts):
    return os.path.join(home, *parts)

def git(repo, args):
    return subprocess.run(["git", "-C", repo] + args, text=True, capture_output=True, timeout=120, env=env)

def gout(repo, args):
    return git(repo, args).stdout.strip()

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def inventory(label, root):
    print("=== INVENTORY " + label + " ===")
    print(os.path.relpath(root, home))
    if not os.path.exists(root):
        print("MISSING")
        print()
        return
    if os.path.isfile(root):
        print("files=1 bytes=" + str(os.path.getsize(root)) + " sha256=" + sha(root))
        print()
        return
    count = 0
    total = 0
    exts = Counter()
    rows = []
    for cur, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d != ".git"]
        for name in files:
            path = os.path.join(cur, name)
            rel = os.path.relpath(path, root)
            size = os.path.getsize(path)
            count += 1
            total += size
            exts[os.path.splitext(name)[1]] += 1
            rows.append((rel, size, sha(path)))
    print("files=" + str(count) + " bytes=" + str(total) + " exts=" + str(exts.most_common()))
    for rel, size, digest in rows[:80]:
        print(rel + " bytes=" + str(size) + " sha256=" + digest)
    if len(rows) > 80:
        print("TRUNCATED_ROWS " + str(len(rows) - 80))
    print()

def head_lines(label, path, limit=40):
    print("=== HEAD " + label + " ===")
    print(os.path.relpath(path, home))
    if os.path.isfile(path):
        print("bytes=" + str(os.path.getsize(path)) + " sha256=" + sha(path))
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

print("=== AQARION FETCH AND FAST-FORWARD ===")
print(git(aq, ["fetch", "origin", "main"]).stderr.strip())
print("HEAD_BEFORE " + gout(aq, ["rev-parse", "HEAD"]))
print("ORIGIN_MAIN " + gout(aq, ["rev-parse", "origin/main"]))
print("BEHIND_AHEAD_BEFORE " + gout(aq, ["rev-list", "--left-right", "--count", "origin/main...HEAD"]))
if git(aq, ["merge-base", "--is-ancestor", "HEAD", "origin/main"]).returncode == 0:
    r = git(aq, ["merge", "--ff-only", "origin/main"])
    print(r.stdout.strip())
    print(r.stderr.strip())
else:
    print("FF_BLOCKED_HEAD_NOT_ANCESTOR_OF_ORIGIN")
print("HEAD_AFTER " + gout(aq, ["rev-parse", "HEAD"]))
print("BEHIND_AHEAD_AFTER " + gout(aq, ["rev-list", "--left-right", "--count", "origin/main...HEAD"]))
print("COMMITS_C641_TO_HEAD")
print(gout(aq, ["log", "--oneline", "c641747c2098c04a59e8c29fda753672f07d7307..HEAD"]))
print("STATUS")
print(gout(aq, ["status", "--short", "--branch", "--untracked-files=normal"]))
print()

tracked = gout(aq, ["ls-files"]).splitlines()
tracked_set = set(tracked)
print("=== AQARION TRACKED CHECKS ===")
for pattern in ["aq-fdds-series-003-007", "SERIALIZATION_FIX", "serialization_probe", "resolution-evidence", "yang-mills-audit", "check_p2_generation", "claim_ledger", "exact_pack", "AQARION-RAG/api.py"]:
    hits = [p for p in tracked if pattern in p]
    print(pattern + " hits=" + str(len(hits)))
    for p in hits[:20]:
        print(p)
print()

family_base = J("AQARION", "AQARION-QUANTARION-AI", "research", "aqarion-lean-nonlean", "P2-SEMIGROUP", "imports", "2026-12-18")
inventory("Family3 serialization fix", os.path.join(family_base, "AQARION_FAMILY3_N7_N8_SERIALIZATION_FIX_2026-12-19"))
head_lines("serialization probe", os.path.join(family_base, "AQARION_FAMILY3_N7_N8_soh5NuxI", "serialization_probe.m2"), 30)

print("=== AQARION ROOT WEIRD FILE ===")
for name in sorted(os.listdir(aq)):
    if name.startswith("-tree"):
        path = os.path.join(aq, name)
        print(repr(name) + " bytes=" + str(os.path.getsize(path)) + " sha256=" + sha(path))
        head_lines("weird file", path, 20)
print()

print("=== NESTED AQARION REPOS ===")
for label, repo in [("AQ-FDDS-003", J("AQARION", "AQ-FDDS-003")), ("AQARION-PUBLIC-IMPORT", J("AQARION", "AQARION-PUBLIC-IMPORT"))]:
    print("--- " + label + " ---")
    print("head " + gout(repo, ["rev-parse", "HEAD"]))
    print("branch " + gout(repo, ["branch", "--show-current"]))
    print("origin " + gout(repo, ["remote", "get-url", "origin"]))
    print("status")
    print(gout(repo, ["status", "--short", "--branch", "--untracked-files=normal"]))
    print("head_is_ancestor_of_aqarion_head " + str(git(aq, ["merge-base", "--is-ancestor", gout(repo, ["rev-parse", "HEAD"]), "HEAD"]).returncode == 0))
print()

print("=== LEAN UNTRACKED ALL ===")
raw = git(lean, ["status", "--porcelain=v1", "-z", "--untracked-files=all"]).stdout
untracked = []
for item in raw.split("\0"):
    if len(item) >= 4 and item[:2] == "??":
        untracked.append(item[3:])
total = 0
exts = Counter()
for rel in untracked:
    path = os.path.join(lean, rel)
    if os.path.isfile(path):
        total += os.path.getsize(path)
        exts[os.path.splitext(rel)[1]] += 1
print("files=" + str(len(untracked)) + " bytes=" + str(total) + " exts=" + str(exts.most_common()))
for rel in untracked:
    print(rel)
print()

print("=== LEAN UNTRACKED LEAN TOKEN SCAN ===")
pattern = re.compile(r"\b(sorry|admit|axiom|native_decide)\b")
hits = 0
for rel in untracked:
    if not rel.endswith(".lean"):
        continue
    path = os.path.join(lean, rel)
    with open(path, "r", errors="ignore") as f:
        for i, line in enumerate(f, 1):
            if pattern.search(line):
                hits += 1
                print(rel + ":" + str(i) + ":" + line.rstrip())
print("token_hits=" + str(hits))
print()

endpoint = J("AQARION-LEAN", "P2-SEMIGROUP", "p2-endpoint-presentation")
for name in ["AuditP2.lean", "CheckQuotientAPI.lean", "CheckWF.lean", "ReachConfluent.lean"]:
    head_lines(name, os.path.join(endpoint, name), 60)
head_lines("p2-core lake-manifest", J("AQARION-LEAN", "P2-SEMIGROUP", "p2-core", "lake-manifest.json"), 60)

print("=== LEAN CLONE SNAPSHOT CHECKS ===")
for label, repo in [
    ("report-d", J("aq_lean_report_D6pH0Upo", "L")),
    ("report-x", J("aq_lean_report_X5q0xPu1", "L")),
    ("facets", J("aq_facets_stc7snXK", "L")),
    ("trace", J("aq_trace_BJIEILUi", "L")),
]:
    print(label + " shallow=" + gout(repo, ["rev-parse", "--is-shallow-repository"]) + " head=" + gout(repo, ["rev-parse", "HEAD"]))
    hits = [p for p in gout(repo, ["ls-files"]).splitlines() if "UnitTrace" in p or p.endswith("P2Skeleton.lean")]
    print(label + " unit_trace_hits=" + str(hits))
print()
inventory("report-d REPORTS", J("aq_lean_report_D6pH0Upo", "L", "REPORTS"))

def compare_staged(label, clone, primary):
    print("=== STAGED COMPARE AFTER FF " + label + " ===")
    raw = git(clone, ["diff", "--cached", "--name-only", "-z"]).stdout
    paths = [p for p in raw.split("\0") if p]
    same = []
    diff = []
    missing = []
    total_bytes = 0
    for p in paths:
        src = os.path.join(clone, p)
        dst = os.path.join(primary, p)
        if os.path.isfile(src):
            total_bytes += os.path.getsize(src)
        if not os.path.isfile(dst):
            missing.append(p)
        elif os.path.isfile(src) and sha(src) == sha(dst):
            same.append(p)
        else:
            diff.append(p)
    print("staged=" + str(len(paths)) + " bytes=" + str(total_bytes) + " same=" + str(len(same)) + " diff=" + str(len(diff)) + " missing=" + str(len(missing)))
    for p in diff[:30]:
        print("DIFF " + p)
    for p in missing[:30]:
        print("MISSING " + p)
    print()

compare_staged("release-control", J("AQARION-release-control-u7qcntie", "checkout"), aq)
compare_staged("tablet", J("AQARION-tablet"), aq)
head_lines("release RUN_ONE", J("AQARION-release-control-u7qcntie", "checkout", "RUN_ONE.sh"), 10)
for name in ["check_p2_generation.py", "claim_ledger.py", "exact_pack.py"]:
    head_lines("tablet " + name, J("AQARION-tablet", name), 5)

print("=== YM CANDIDATES ===")
for rel in [
    os.path.join("yang-mills-audit", "YM", "submissions", "openai-20261028", "c.py"),
    os.path.join("yang-mills-audit", "YM", "submissions", "openai-20261028", "h.py"),
    "AQARION-resolution-evidence-20261114T171514834259Z.tar.gz",
]:
    path = J(rel)
    if os.path.isfile(path):
        print(rel + " bytes=" + str(os.path.getsize(path)) + " sha256=" + sha(path))
    else:
        print(rel + " MISSING")
print("DONE")
