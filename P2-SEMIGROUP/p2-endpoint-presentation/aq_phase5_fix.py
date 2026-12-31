import os
import re
import subprocess
import hashlib

home = os.path.expanduser("~")
env = dict(os.environ)
env["GIT_TERMINAL_PROMPT"] = "0"

def J(*parts):
    return os.path.join(home, *parts)

def run(args, timeout=180):
    return subprocess.run(args, text=True, capture_output=True, timeout=timeout, env=env)

def git(repo, args):
    return run(["git", "-C", repo] + args)

def gout(repo, args):
    return git(repo, args).stdout.strip()

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

secret_re = re.compile(r"(github_pat_[A-Za-z0-9_]+|ghp_[A-Za-z0-9]+|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY)")

def secret_scan(paths):
    hits = []
    for path in paths:
        if os.path.isfile(path):
            with open(path, "rb") as f:
                text = f.read().decode("utf-8", "ignore")
            if secret_re.search(text):
                hits.append(path)
    return hits

def tracked_clean(repo):
    return git(repo, ["status", "--porcelain=v1", "--untracked-files=no"]).stdout.strip() == ""

def staged_paths(repo):
    raw = git(repo, ["diff", "--cached", "--name-only", "-z"]).stdout
    return [p for p in raw.split("\0") if p]

def commit_push(repo, lines):
    staged = staged_paths(repo)
    print("STAGED_COUNT " + str(len(staged)))
    for p in staged:
        print("STAGED " + p)
    if not staged:
        print("NO_COMMIT")
        return
    args = ["commit"]
    for line in lines:
        args += ["-m", line]
    r = git(repo, args)
    print(r.stdout.strip())
    print(r.stderr.strip())
    print("HEAD_AFTER_COMMIT " + gout(repo, ["rev-parse", "HEAD"]))
    r = git(repo, ["push", "origin", "main"])
    print(r.stdout.strip())
    print(r.stderr.strip())
    print("PUSH_RC " + str(r.returncode))
    git(repo, ["fetch", "origin", "main"])
    print("HEAD " + gout(repo, ["rev-parse", "HEAD"]))
    print("ORIGIN_MAIN " + gout(repo, ["rev-parse", "origin/main"]))
    print("BEHIND_AHEAD " + gout(repo, ["rev-list", "--left-right", "--count", "origin/main...HEAD"]))
    print(gout(repo, ["status", "--short", "--branch", "--untracked-files=normal"]))

aq = J("AQARION")
lean = J("AQARION-LEAN")

print("=== AQARION PHASE5 CORRECTION ===")
git(aq, ["fetch", "origin", "main"])
print("HEAD " + gout(aq, ["rev-parse", "HEAD"]))
print("ORIGIN_MAIN " + gout(aq, ["rev-parse", "origin/main"]))
print("TRACKED_CLEAN " + str(tracked_clean(aq)))
print(gout(aq, ["status", "--short", "--branch", "--untracked-files=normal"]))

family_rel = "[STRIPPED 134 bytes]"
family_abs = os.path.join(aq, family_rel)
print("FAMILY_EXISTS " + str(os.path.exists(family_abs)))
print("FAMILY_ISDIR " + str(os.path.isdir(family_abs)))
if os.path.isdir(family_abs):
    print("FAMILY_ENTRIES " + str(sorted(os.listdir(family_abs))))
family_files = []
for cur, dirs, files in os.walk(family_abs):
    dirs[:] = [d for d in dirs if d != ".git"]
    for name in sorted(files):
        family_files.append(os.path.relpath(os.path.join(cur, name), aq))
print("FAMILY_WALK_FILES " + str(len(family_files)))
for rel in family_files:
    path = os.path.join(aq, rel)
    print(rel + " bytes=" + str(os.path.getsize(path)) + " sha256=" + sha(path))
print("FAMILY_STATUS")
print(gout(aq, ["status", "--porcelain=v1", "--untracked-files=all", "--", family_rel]))
print("FAMILY_CHECK_IGNORE")
r = git(aq, ["check-ignore", "-v", "--"] + family_files) if family_files else None
print(r.stdout.strip() if r else "NO_FAMILY_FILES")

ignored_logs = [
    "AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/01-fixed-resolution/01-rational-homology/macaulay2-homology.log",
    "AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/01-fixed-resolution/02-integer-homology/macaulay2-ZZ-homology.log",
    "AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/01-fixed-resolution/02-integer-homology/prior-macaulay2-char2.log",
    "AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/01-fixed-resolution/02-integer-homology/prior-macaulay2-char3.log",
    "AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/01-fixed-resolution/03-integral-endpoint/endpoint-elimination.log",
    "AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/02-semigroup-structure/01-normaliz/normaliz-run.log",
    "AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/02-semigroup-structure/02-gorenstein-hilbert/macaulay2-hilbert.log",
    "AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/02-semigroup-structure/02-gorenstein-hilbert/normaliz-gorenstein.log",
    "AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/03-family-finite-case/n4-QQ-corrected/syzgen_n4_QQ_triple_fixed.log",
    "[STRIPPED 87 bytes].943855Z/dependency-cache.log",
]
print("IGNORED_LOG_CHECK")
missing_logs = []
for rel in ignored_logs:
    path = os.path.join(aq, rel)
    if os.path.isfile(path):
        print(rel + " bytes=" + str(os.path.getsize(path)) + " sha256=" + sha(path))
    else:
        missing_logs.append(rel)
        print(rel + " MISSING")
print("MISSING_LOGS " + str(missing_logs))

candidates = family_files + ignored_logs
secrets = secret_scan([os.path.join(aq, rel) for rel in candidates])
print("SECRET_SCAN_HITS " + str(secrets))

if tracked_clean(aq) and len(family_files) == 16 and not missing_logs and not secrets:
    manifest_rel = "AQARION-QUANTARION-AI/research/preservation-imports/2026-12-31-phase5/MANIFEST.md"
    manifest_abs = os.path.join(aq, manifest_rel)
    os.makedirs(os.path.dirname(manifest_abs), exist_ok=True)
    with open(manifest_abs, "w") as f:
        f.write("# Phase 5 correction import 2026-12-31\n\n")
        f.write("Governance: FROZEN / EXACT / NO PROMOTION. C4 BLOCKED. Publication BLOCKED. Lean OPEN. promotable=false.\n\n")
        f.write("Correction: phase 4 AQARION commit 4b87da811eddc94779ca6064f7d668be47d4e014 did not stage the Family 3 serialization-fix directory or 10 ignored evidence log files. This import commits those explicit files.\n\n")
        f.write("| destination | bytes | sha256 |\n")
        f.write("| --- | ---: | --- |\n")
        for rel in candidates:
            path = os.path.join(aq, rel)
            f.write("| " + rel + " | " + str(os.path.getsize(path)) + " | " + sha(path) + " |\n")
    r = git(aq, ["add", "-f", "--"] + candidates + [manifest_rel])
    print(r.stdout.strip())
    print(r.stderr.strip())
    commit_push(aq, [
        "Preserve Family3 serialization fix and ignored evidence logs",
        "Governance: FROZEN / EXACT / NO PROMOTION. C4 BLOCKED. Publication BLOCKED. Lean OPEN. promotable=false. Correction import only; no claim upgrade."
    ])
else:
    print("AQARION_PHASE5_COMMIT_SKIPPED")
print()

print("=== FASTAPI REPO LOCATE AND AUDIT ===")
for name in sorted(os.listdir(home)):
    low = name.lower()
    if "fastapi" in low or low in ["api", "aqarion-api", "fast-api"]:
        path = J(name)
        print("HOME_CANDIDATE " + name + " isdir=" + str(os.path.isdir(path)) + " isgit=" + str(os.path.isdir(os.path.join(path, ".git"))))
        if os.path.isdir(os.path.join(path, ".git")):
            print(" head " + gout(path, ["rev-parse", "HEAD"]))
            print(" branch " + gout(path, ["branch", "--show-current"]))
            print(" origin " + gout(path, ["remote", "get-url", "origin"]))
            print(gout(path, ["status", "--short", "--branch", "--untracked-files=normal"]))

url = "https://github.com/quantarion369-arch/Aqarion-Fastapi.git"
r = run(["git", "ls-remote", url, "HEAD", "refs/heads/main"], timeout=120)
print("LS_REMOTE_RC " + str(r.returncode))
print(r.stdout.strip())
print(r.stderr.strip())

fastapi = J("Aqarion-Fastapi")
if not os.path.exists(fastapi):
    r = run(["git", "clone", url, fastapi], timeout=300)
    print("CLONE_RC " + str(r.returncode))
    print(r.stdout.strip())
    print(r.stderr.strip())
if os.path.isdir(os.path.join(fastapi, ".git")):
    git(fastapi, ["fetch", "origin", "main"])
    print("FASTAPI_HEAD " + gout(fastapi, ["rev-parse", "HEAD"]))
    print("FASTAPI_ORIGIN_MAIN " + gout(fastapi, ["rev-parse", "origin/main"]))
    print("FASTAPI_BEHIND_AHEAD " + gout(fastapi, ["rev-list", "--left-right", "--count", "origin/main...HEAD"]))
    print("FASTAPI_FE94294_IS_ANCESTOR " + str(git(fastapi, ["merge-base", "--is-ancestor", "fe94294", "HEAD"]).returncode == 0))
    print(gout(fastapi, ["log", "--oneline", "-5"]))
    print(gout(fastapi, ["status", "--short", "--branch", "--untracked-files=normal"]))
    r = git(fastapi, ["grep", "-I", "-n", "FastAPI", "HEAD", "--", "."])
    lines = r.stdout.strip().splitlines() if r.stdout.strip() else []
    print("FASTAPI_TRACKED_HITS " + str(len(lines)))
    for line in lines[:30]:
        print(line)
    tracked = gout(fastapi, ["ls-files"]).splitlines()
    print("FASTAPI_TRACKED_FILES " + str(len(tracked)))
    for p in tracked:
        low = p.lower()
        if low.endswith(".py") and ("app" in low or "main" in low or "test" in low):
            print("PY " + p)
else:
    print("FASTAPI_LOCAL_REPO_NOT_AVAILABLE")
print()

print("=== LEAN PRESERVE PHASE5 SCRIPT ===")
git(lean, ["fetch", "origin", "main"])
print("HEAD " + gout(lean, ["rev-parse", "HEAD"]))
print("ORIGIN_MAIN " + gout(lean, ["rev-parse", "origin/main"]))
print(gout(lean, ["status", "--short", "--branch", "--untracked-files=normal"]))
script_rel = "P2-SEMIGROUP/p2-endpoint-presentation/aq_phase5_fix.py"
raw = git(lean, ["status", "--porcelain=v1", "-z", "--untracked-files=all"]).stdout
untracked = []
for item in raw.split("\0"):
    if len(item) >= 4 and item[:2] == "??":
        untracked.append(item[3:])
print("LEAN_UNTRACKED " + str(untracked))
if tracked_clean(lean) and untracked == [script_rel]:
    r = git(lean, ["add", "--", script_rel])
    print(r.stdout.strip())
    print(r.stderr.strip())
    commit_push(lean, [
        "Preserve phase5 correction script",
        "Governance: FROZEN / EXACT / NO PROMOTION. Preservation script only; no claim upgrade."
    ])
else:
    print("LEAN_PHASE5_COMMIT_SKIPPED")
print("DONE")
