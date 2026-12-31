import os
import subprocess
import hashlib
from collections import Counter

home = os.path.expanduser("~")

def J(*parts):
    return os.path.join(home, *parts)

def git(repo, args):
    return subprocess.run(["git", "-C", repo] + args, text=True, capture_output=True, timeout=60)

def gout(repo, args):
    return git(repo, args).stdout.strip()

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def info(path):
    if not os.path.exists(path):
        return "MISSING"
    if os.path.isfile(path):
        return "file bytes=" + str(os.path.getsize(path)) + " sha256=" + sha(path)
    count = 0
    total = 0
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if d != ".git"]
        for name in files:
            count += 1
            try:
                total += os.path.getsize(os.path.join(root, name))
            except OSError:
                pass
    return "dir files=" + str(count) + " bytes=" + str(total)

def entries(repo):
    raw = git(repo, ["status", "--porcelain=v1", "-z", "--untracked-files=normal"]).stdout
    result = []
    for item in raw.split("\0"):
        if len(item) >= 4:
            result.append((item[:2], item[3:]))
    return result

def remote_short(repo):
    r = git(repo, ["remote", "get-url", "origin"])
    if r.returncode != 0:
        return "NO_REMOTE"
    s = r.stdout.strip().replace("https://github.com/", "")
    if s.endswith(".git"):
        s = s[:-4]
    return s

def primary_status(label, repo):
    print("=== PRIMARY " + label + " ===")
    print("PATH " + os.path.relpath(repo, home))
    print("REMOTE " + remote_short(repo))
    print("BRANCH " + gout(repo, ["branch", "--show-current"]))
    print("HEAD " + gout(repo, ["rev-parse", "HEAD"]))
    print("ORIGIN_MAIN " + gout(repo, ["rev-parse", "origin/main"]))
    print("BEHIND_AHEAD " + gout(repo, ["rev-list", "--left-right", "--count", "origin/main...HEAD"]))
    ents = entries(repo)
    tracked = [e for e in ents if e[0] != "??"]
    untracked = [e for e in ents if e[0] == "??"]
    print("TRACKED_CHANGES " + str(len(tracked)))
    for code, path in tracked:
        print(code + " " + path)
    print("UNTRACKED " + str(len(untracked)))
    for code, path in untracked:
        print(path + " | " + info(os.path.join(repo, path)))
    print()

aq = J("AQARION")
lean = J("AQARION-LEAN")
primary_status("AQARION", aq)
primary_status("AQARION-LEAN", lean)

candidates = [
    ("release-control", J("AQARION-release-control-u7qcntie", "checkout")),
    ("tablet", J("AQARION-tablet")),
    ("AQ-FDDS-003", J("AQARION", "AQ-FDDS-003")),
    ("AQARION-PUBLIC-IMPORT", J("AQARION", "AQARION-PUBLIC-IMPORT")),
    ("sequence-investigation", J("AQARION", "sequence-investigation")),
    ("AQARION_push", J("AQARION_push")),
    ("aq_evid", J("aq_evid_m9DuNZD7", "A")),
    ("aq_facets", J("aq_facets_stc7snXK", "L")),
    ("lean-report-D", J("aq_lean_report_D6pH0Upo", "L")),
    ("lean-report-X", J("aq_lean_report_X5q0xPu1", "L")),
    ("aq_trace", J("aq_trace_BJIEILUi", "L")),
    ("git-publish", J("aqarion_git_publish_O7dQgVBV", "AQARION")),
    ("YM", J("yang-mills-audit", "YM")),
]

for label, repo in candidates:
    print("=== CANDIDATE " + label + " ===")
    if not os.path.isdir(repo):
        print("MISSING")
        print()
        continue
    ents = entries(repo)
    staged = [p for c, p in ents if c[0] not in " ?"]
    tracked = [p for c, p in ents if c != "??"]
    untracked = [p for c, p in ents if c == "??"]
    head = gout(repo, ["rev-parse", "HEAD"])
    branch = gout(repo, ["branch", "--show-current"])
    rem = remote_short(repo)
    print(os.path.relpath(repo, home) + " | " + rem + " | " + branch + " | " + head[:12])
    print("staged=" + str(len(staged)) + " tracked_changes=" + str(len(tracked)) + " untracked=" + str(len(untracked)))
    print("LAST " + gout(repo, ["log", "-1", "--oneline"]))
    if git(repo, ["rev-parse", "--verify", "origin/main"]).returncode == 0:
        print("CLONE_BEHIND_AHEAD " + gout(repo, ["rev-list", "--left-right", "--count", "origin/main...HEAD"]))
        uniq = gout(repo, ["log", "--oneline", "origin/main..HEAD"]).splitlines()
        print("UNIQUE_COMMITS " + str(len(uniq)))
        for line in uniq[:12]:
            print(line)
    primary = None
    if rem.endswith("/AQARION"):
        primary = aq
    if rem.endswith("/AQARION-LEAN"):
        primary = lean
    if primary:
        exists = git(primary, ["cat-file", "-e", head + "^{commit}"]).returncode == 0
        print("HEAD_IN_PRIMARY " + str(exists))
        if exists:
            print("PRIMARY_ORIGIN_BEHIND_AHEAD_VS_HEAD " + gout(primary, ["rev-list", "--left-right", "--count", "origin/main..." + head]))
    if staged:
        print("STAGED_PATHS")
        for p in staged[:15]:
            print(p)
        if len(staged) > 15:
            print("... staged omitted " + str(len(staged) - 15))
    if untracked:
        print("UNTRACKED_PATHS")
        for p in untracked[:20]:
            print(p + " | " + info(os.path.join(repo, p)))
    print()

def compare(label, src, dst):
    print("=== COMPARE " + label + " ===")
    print("SRC " + os.path.relpath(src, home) + " | " + info(src))
    print("DST " + os.path.relpath(dst, home) + " | " + info(dst))
    if os.path.isfile(src) and os.path.isfile(dst):
        print("SAME_SHA " + str(sha(src) == sha(dst)))
    print()

compare(
    "Facets",
    J("aq_facets_stc7snXK", "L", "P2-SEMIGROUP", "p2-core", "Facets.lean"),
    J("AQARION-LEAN", "P2-SEMIGROUP", "p2-core", "Facets.lean")
)
compare(
    "P2Skeleton",
    J("aq_trace_BJIEILUi", "L", "P2-SEMIGROUP", "p2-mathlib", "P2Skeleton.lean"),
    J("AQARION-LEAN", "P2-SEMIGROUP", "p2-mathlib", "P2Skeleton.lean")
)
trace = J("aq_trace_BJIEILUi", "L")
print("=== TRACE DIFF ===")
print(gout(trace, ["diff", "--stat"]))
print(gout(trace, ["diff", "--numstat"]))
print()

compare(
    "explicit-resolution main",
    J("aq_evid_m9DuNZD7", "A", "AQARION-QUANTARION-AI", "research", "explicit-resolution-q", "proof-drafts", "20261124T060450Z-characteristic-uniform-resolution", "main"),
    J("AQARION", "AQARION-QUANTARION-AI", "research", "explicit-resolution-q", "proof-drafts", "20261124T060450Z-characteristic-uniform-resolution", "main")
)

print("=== TABLET SCRIPTS IN AQARION TRACKED ===")
tracked_aq = gout(aq, ["ls-files"]).splitlines()
for name in ["check_p2_generation.py", "claim_ledger.py", "exact_pack.py"]:
    src = J("AQARION-tablet", name)
    print(name + " | " + info(src))
    matches = [p for p in tracked_aq if os.path.basename(p) == name]
    print("MATCHES " + str(matches))
    for m in matches:
        dst = os.path.join(aq, m)
        print(m + " | " + info(dst) + " | SAME_SHA " + str(os.path.isfile(src) and os.path.isfile(dst) and sha(src) == sha(dst)))
print()

for label, repo in [
    ("AQ-FDDS-003", J("AQARION", "AQ-FDDS-003")),
    ("AQARION-PUBLIC-IMPORT", J("AQARION", "AQARION-PUBLIC-IMPORT")),
    ("sequence-investigation", J("AQARION", "sequence-investigation")),
]:
    print("=== NESTED " + label + " ===")
    tracked = gout(repo, ["ls-files"]).splitlines()
    print("TRACKED_COUNT " + str(len(tracked)))
    print(gout(repo, ["log", "--oneline", "-5"]))
    tops = Counter(p.split("/")[0] for p in tracked)
    print("TOPS " + str(tops.most_common(20)))
    print()

fix = J("AQARION", "AQARION-QUANTARION-AI", "research", "aqarion-lean-nonlean", "P2-SEMIGROUP", "imports", "2026-12-18", "AQARION_FAMILY3_N7_N8_SERIALIZATION_FIX_2026-12-19")
print("=== FAMILY3 SERIALIZATION FIX IMPORT ===")
print(os.path.relpath(fix, home) + " | " + info(fix))
if os.path.isdir(fix):
    for root, dirs, files in os.walk(fix):
        dirs[:] = [d for d in dirs if d != ".git"]
        for name in sorted(files):
            path = os.path.join(root, name)
            print(os.path.relpath(path, fix) + " | bytes=" + str(os.path.getsize(path)) + " | sha256=" + sha(path)[:16])
probe = J("AQARION", "AQARION-QUANTARION-AI", "research", "aqarion-lean-nonlean", "P2-SEMIGROUP", "imports", "2026-12-18", "AQARION_FAMILY3_N7_N8_soh5NuxI", "serialization_probe.m2")
print("PROBE " + os.path.relpath(probe, home) + " | " + info(probe))
print()

print("=== AQARION ROOT WEIRD FILE ===")
for code, path in entries(aq):
    if code == "??" and path.startswith("-tree"):
        full = os.path.join(aq, path)
        print(path + " | " + info(full))
        if os.path.isfile(full):
            with open(full, "rb") as f:
                print(repr(f.read(200)))
print()

print("=== API SEARCH ===")
skip = {".git", ".cache", ".local", ".npm", ".elan", ".cargo", ".rustup", ".gradle", ".termux", "node_modules", "__pycache__"}
name_hits = []
content_hits = []
for root, dirs, files in os.walk(home):
    depth = root[len(home):].count(os.sep)
    if depth >= 6:
        dirs[:] = []
    dirs[:] = [d for d in dirs if d not in skip]
    for d in dirs:
        low = d.lower()
        if "fastapi" in low or "fast-api" in low or low == "api" or low.endswith("-api") or low.endswith("_api"):
            name_hits.append(os.path.relpath(os.path.join(root, d), home))
    for name in files:
        path = os.path.join(root, name)
        low = name.lower()
        if "fastapi" in low or "fast-api" in low:
            name_hits.append(os.path.relpath(path, home))
        if name.endswith(".py"):
            try:
                if os.path.getsize(path) <= 2000000:
                    text = open(path, "r", errors="ignore").read()
                    if "FastAPI" in text or "from fastapi" in text:
                        content_hits.append(os.path.relpath(path, home))
            except OSError:
                pass
print("NAME_HITS " + str(len(set(name_hits))))
for hit in sorted(set(name_hits))[:100]:
    print(hit)
print("CONTENT_HITS " + str(len(set(content_hits))))
for hit in sorted(set(content_hits))[:100]:
    print(hit)
print("DONE")
