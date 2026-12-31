import os
import subprocess
import hashlib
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

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def entries(repo):
    raw = git(repo, ["status", "--porcelain=v1", "-z", "--untracked-files=normal"]).stdout
    result = []
    for item in raw.split("\0"):
        if len(item) >= 4:
            result.append((item[:2], item[3:]))
    return result

def fetch_preserve(primary, source, ref):
    r = git(primary, ["fetch", source, "+HEAD:refs/preservation/" + ref])
    print("FETCH_PRESERVE " + ref + " rc=" + str(r.returncode))
    if r.returncode != 0:
        print((r.stderr or r.stdout).strip()[-500:])

aq = J("AQARION")
lean = J("AQARION-LEAN")

print("=== LEAN DIVERGENCE ===")
base = gout(lean, ["merge-base", "HEAD", "origin/main"])
print("MERGE_BASE " + base)
print("LOCAL_HEAD " + gout(lean, ["rev-parse", "HEAD"]))
print("ORIGIN_MAIN " + gout(lean, ["rev-parse", "origin/main"]))
print("ORIGIN_COMMIT")
for line in gout(lean, ["log", "-1", "--format=fuller", "--stat", "origin/main"]).splitlines()[:90]:
    print(line)
print("ORIGIN_CHANGED")
origin_changed = gout(lean, ["diff", "--name-status", base + "..origin/main"]).splitlines()
for line in origin_changed:
    print(line)
local_changed = gout(lean, ["diff", "--name-only", base + "..HEAD"]).splitlines()
origin_names = [line.split("\t")[-1] for line in origin_changed if "\t" in line]
print("LOCAL_CHANGED_COUNT " + str(len(local_changed)))
print("ORIGIN_CHANGED_COUNT " + str(len(origin_names)))
print("INTERSECTION " + str(sorted(set(local_changed) & set(origin_names))))
print()

print("=== FETCH PRESERVATION REFS ===")
fetch_preserve(aq, J("AQARION", "AQARION-PUBLIC-IMPORT"), "public-import")
fetch_preserve(aq, J("AQARION_push"), "p2-integer-exactness")
fetch_preserve(lean, J("aq_lean_report_D6pH0Upo", "L"), "lean-report-d")
fetch_preserve(lean, J("aq_lean_report_X5q0xPu1", "L"), "lean-report-x-head")
fetch_preserve(lean, J("aq_facets_stc7snXK", "L"), "facets-head")
fetch_preserve(lean, J("aq_trace_BJIEILUi", "L"), "trace-head")
print()

def compare_ref(label, primary, ref):
    print("=== REF " + label + " ===")
    full = "refs/preservation/" + ref
    print("REF_HEAD " + gout(primary, ["rev-parse", full]))
    mb = gout(primary, ["merge-base", "origin/main", full])
    print("MERGE_BASE_WITH_ORIGIN " + mb)
    print("ORIGIN_BEHIND_AHEAD_VS_REF " + gout(primary, ["rev-list", "--left-right", "--count", "origin/main..." + full]))
    uniq = gout(primary, ["log", "--oneline", "origin/main.." + full]).splitlines()
    print("UNIQUE_COMMITS " + str(len(uniq)))
    for line in uniq[:20]:
        print(line)
    names = gout(primary, ["diff", "--name-only", mb + ".." + full]).splitlines()
    print("DIFF_FROM_MERGE_BASE_FILES " + str(len(names)))
    for line in gout(primary, ["diff", "--stat", mb + ".." + full]).splitlines()[-12:]:
        print(line)
    print()

compare_ref("public-import", aq, "public-import")
compare_ref("p2-integer-exactness", aq, "p2-integer-exactness")
compare_ref("lean-report-d", lean, "lean-report-d")
compare_ref("lean-report-x-head", lean, "lean-report-x-head")
compare_ref("facets-head", lean, "facets-head")
compare_ref("trace-head", lean, "trace-head")

def compare_staged(label, clone, primary):
    print("=== STAGED COMPARE " + label + " ===")
    raw = git(clone, ["diff", "--cached", "--name-only", "-z"]).stdout
    paths = [p for p in raw.split("\0") if p]
    same = []
    diff = []
    missing = []
    for p in paths:
        src = os.path.join(clone, p)
        dst = os.path.join(primary, p)
        if not os.path.isfile(dst):
            missing.append(p)
        elif os.path.isfile(src) and sha(src) == sha(dst):
            same.append(p)
        else:
            diff.append(p)
    print("staged=" + str(len(paths)) + " same=" + str(len(same)) + " diff=" + str(len(diff)) + " missing_in_primary=" + str(len(missing)))
    for p in diff[:40]:
        print("DIFF " + p)
    for p in missing[:40]:
        print("MISSING " + p)
    print()

compare_staged("release-control vs AQARION", J("AQARION-release-control-u7qcntie", "checkout"), aq)
compare_staged("tablet vs AQARION", J("AQARION-tablet"), aq)
compare_staged("lean-report-x vs AQARION-LEAN", J("aq_lean_report_X5q0xPu1", "L"), lean)
compare_staged("lean-report-x vs lean-report-d", J("aq_lean_report_X5q0xPu1", "L"), J("aq_lean_report_D6pH0Upo", "L"))

print("=== FACETS TRACKED CHECK ===")
facets_rel = "P2-SEMIGROUP/p2-core/Facets.lean"
print("LS_FILES_RC " + str(git(lean, ["ls-files", "--error-unmatch", facets_rel]).returncode))
print("CHECK_IGNORE " + gout(lean, ["check-ignore", "-v", facets_rel]))
print("REPORTS_TRACKED")
for line in gout(lean, ["ls-files", "REPORTS"]).splitlines()[:60]:
    print(line)
print()

print("=== TRACE DIFF CONTENT ===")
trace = J("aq_trace_BJIEILUi", "L")
for line in gout(trace, ["diff", "--", "P2-SEMIGROUP/p2-mathlib/P2Skeleton.lean"]).splitlines()[:80]:
    print(line)
print()

def head_lines(label, path, limit=15):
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

head_lines("tablet check_p2_generation.py", J("AQARION-tablet", "check_p2_generation.py"))
head_lines("tablet claim_ledger.py", J("AQARION-tablet", "claim_ledger.py"))
head_lines("tablet exact_pack.py", J("AQARION-tablet", "exact_pack.py"))
head_lines("YM c.py", J("yang-mills-audit", "YM", "submissions", "openai-20261028", "c.py"))
head_lines("YM h.py", J("yang-mills-audit", "YM", "submissions", "openai-20261028", "h.py"))

print("=== LEAN UNTRACKED LARGE FILES ===")
large = []
exts = Counter()
for code, path in entries(lean):
    if code != "??":
        continue
    full = os.path.join(lean, path)
    if os.path.isfile(full):
        exts[os.path.splitext(path)[1]] += 1
        if os.path.getsize(full) > 100000:
            large.append((os.path.getsize(full), path))
    elif os.path.isdir(full):
        for root, dirs, files in os.walk(full):
            dirs[:] = [d for d in dirs if d != ".git"]
            for name in files:
                fp = os.path.join(root, name)
                rel = os.path.relpath(fp, lean)
                exts[os.path.splitext(name)[1]] += 1
                if os.path.getsize(fp) > 100000:
                    large.append((os.path.getsize(fp), rel))
print("EXTENSIONS " + str(exts.most_common(30)))
for size, path in sorted(large, reverse=True)[:50]:
    print(str(size) + " " + path)
print()

print("=== REMOTE BRANCH CHECKS ===")
branch_checks = [
    ("release-control", J("AQARION-release-control-u7qcntie", "checkout"), "review/aqarion-evidence-u7qcntie"),
    ("sequence", J("AQARION", "sequence-investigation"), "master"),
    ("AQARION_push", J("AQARION_push"), "review/p2-integer-exactness-20261127"),
    ("lean-report-d", J("aq_lean_report_D6pH0Upo", "L"), "p2-semigroup-report-20261124T212555Z"),
    ("lean-report-x", J("aq_lean_report_X5q0xPu1", "L"), "p2-semigroup-report-20261124T212519Z"),
    ("git-publish", J("aqarion_git_publish_O7dQgVBV", "AQARION"), "research/exact-audit-20261124T013136Z"),
]
for label, repo, branch in branch_checks:
    r = git(repo, ["ls-remote", "origin", "refs/heads/" + branch])
    print(label + " " + branch + " -> " + (r.stdout.strip() if r.stdout.strip() else "NONE rc=" + str(r.returncode)))
print()

print("=== FAST-API REPO CHECKS ===")
for name in ["FAST-API", "FastAPI", "FASTAPI", "AQARION-FAST-API", "Quantarion-FAST-API", "quantarion-fast-api"]:
    url = "https://github.com/quantarion369-arch/" + name + ".git"
    r = subprocess.run(["git", "ls-remote", url, "HEAD"], text=True, capture_output=True, timeout=60, env=env)
    out = r.stdout.strip()
    print(name + " -> " + (out if out else "NONE rc=" + str(r.returncode)))
print()

print("=== TRACKED API FILENAMES ===")
for label, repo in [("AQARION", aq), ("AQARION-LEAN", lean)]:
    hits = [p for p in gout(repo, ["ls-files"]).splitlines() if "api" in p.lower() or "fast" in p.lower()]
    print(label + " hits=" + str(len(hits)))
    for p in hits[:80]:
        print(p)
print()

print("=== AQARION TRACKED AQ-FDDS PATHS ===")
hits = [p for p in gout(aq, ["ls-files"]).splitlines() if "AQ-FDDS" in p]
print("hits=" + str(len(hits)))
for p in hits[:80]:
    print(p)
print("DONE")
