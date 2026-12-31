import os
import re
import subprocess
import hashlib

home = os.path.expanduser("~")
env = dict(os.environ)
env["GIT_TERMINAL_PROMPT"] = "0"

def J(*parts):
    return os.path.join(home, *parts)

def git(repo, args):
    return subprocess.run(["git", "-C", repo] + args, text=True, capture_output=True, timeout=180, env=env)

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
        print("STAGED " + repr(p))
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
fastapi = J("Aqarion-Fastapi")

print("=== AQARION PHASE7 EXACT PATH DISCOVERY ===")
git(aq, ["fetch", "origin", "main"])
print("HEAD " + gout(aq, ["rev-parse", "HEAD"]))
print("ORIGIN_MAIN " + gout(aq, ["rev-parse", "origin/main"]))
print("TRACKED_CLEAN " + str(tracked_clean(aq)))

raw = git(aq, ["status", "--porcelain=v1", "-z", "--untracked-files=all"]).stdout
untracked = []
for item in raw.split("\0"):
    if len(item) >= 4 and item[:2] == "??":
        untracked.append(item[3:])
family_untracked = [p for p in untracked if "SERIALIZATION_FIX" in p]
print("FAMILY_UNTRACKED_COUNT " + str(len(family_untracked)))
for p in family_untracked:
    print(repr(p))

family_files = []
if family_untracked:
    family_dir_rel = os.path.dirname(family_untracked[0])
    print("FAMILY_DIR_REL " + repr(family_dir_rel))
    for seg in family_dir_rel.split("/"):
        print("SEGMENT " + repr(seg) + " escape=" + seg.encode("unicode_escape").decode() + " codepoints=" + str([hex(ord(c)) for c in seg if ord(c) > 127]))
    family_dir_abs = os.path.join(aq, family_dir_rel)
    print("FAMILY_DIR_EXISTS " + str(os.path.exists(family_dir_abs)))
    print("FAMILY_DIR_ISDIR " + str(os.path.isdir(family_dir_abs)))
    if os.path.isdir(family_dir_abs):
        print("FAMILY_ENTRIES " + str(sorted(os.listdir(family_dir_abs))))
        for cur, dirs, files in os.walk(family_dir_abs):
            dirs[:] = [d for d in dirs if d != ".git"]
            for name in sorted(files):
                family_files.append(os.path.relpath(os.path.join(cur, name), aq))
family_files = sorted(family_files)
print("FAMILY_FILES " + str(len(family_files)))
for rel in family_files:
    path = os.path.join(aq, rel)
    print(repr(rel) + " bytes=" + str(os.path.getsize(path)) + " sha256=" + sha(path))

tracked = set(p for p in git(aq, ["ls-files", "-z"]).stdout.split("\0") if p)
log_files = []
for root_rel in [
    "AQARION-QUANTARION-AI/research/resolution-evidence",
    "AQARION-QUANTARION-AI/research/yang-mills-audit",
]:
    root_abs = os.path.join(aq, root_rel)
    for cur, dirs, files in os.walk(root_abs):
        dirs[:] = [d for d in dirs if d != ".git"]
        for name in sorted(files):
            if name.endswith(".log"):
                rel = os.path.relpath(os.path.join(cur, name), aq)
                if rel not in tracked and rel not in log_files:
                    log_files.append(rel)
log_files = sorted(log_files)
print("LOG_FILES " + str(len(log_files)))
for rel in log_files:
    path = os.path.join(aq, rel)
    print(repr(rel) + " bytes=" + str(os.path.getsize(path)) + " sha256=" + sha(path))

candidates = family_files + log_files
secrets = secret_scan([os.path.join(aq, rel) for rel in candidates])
print("SECRET_SCAN_HITS " + str(secrets))

if tracked_clean(aq) and len(family_files) == 16 and len(log_files) == 10 and not secrets:
    manifest_rel = "AQARION-QUANTARION-AI/research/preservation-imports/2026-12-31-phase7/MANIFEST.md"
    manifest_abs = os.path.join(aq, manifest_rel)
    os.makedirs(os.path.dirname(manifest_abs), exist_ok=True)
    with open(manifest_abs, "w") as f:
        f.write("# Phase 7 correction import 2026-12-31\n\n")
        f.write("Governance: FROZEN / EXACT / NO PROMOTION. C4 BLOCKED. Publication BLOCKED. Lean OPEN. promotable=false.\n\n")
        f.write("Correction: earlier hardcoded paths did not match the Family 3 serialization-fix directory exactly. Phase 7 used exact git porcelain path strings, walked that exact directory including ignored generation.log, rediscovered 10 untracked evidence logs, and force-added only those explicit files.\n\n")
        f.write("Excluded: less-help junk file at AQARION root; nested AQ-FDDS-003 and AQARION-PUBLIC-IMPORT clones whose heads are already ancestors of AQARION main.\n\n")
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
    print("AQARION_PHASE7_COMMIT_SKIPPED")
print()

print("=== FASTAPI VERIFY ===")
git(fastapi, ["fetch", "origin", "main"])
print("HEAD " + gout(fastapi, ["rev-parse", "HEAD"]))
print("ORIGIN_MAIN " + gout(fastapi, ["rev-parse", "origin/main"]))
print(gout(fastapi, ["status", "--short", "--branch", "--untracked-files=normal"]))
print()

print("=== LEAN PRESERVE PHASE7 SCRIPT ===")
git(lean, ["fetch", "origin", "main"])
print("HEAD " + gout(lean, ["rev-parse", "HEAD"]))
print("ORIGIN_MAIN " + gout(lean, ["rev-parse", "origin/main"]))
script_rel = "P2-SEMIGROUP/p2-endpoint-presentation/aq_phase7_fix.py"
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
        "Preserve phase7 correction script",
        "Governance: FROZEN / EXACT / NO PROMOTION. Preservation script only; no claim upgrade."
    ])
else:
    print("LEAN_PHASE7_COMMIT_SKIPPED")
print()

print("=== FINAL THREE REPO STATE ===")
for label, repo in [("AQARION", aq), ("AQARION-LEAN", lean), ("Aqarion-Fastapi", fastapi)]:
    git(repo, ["fetch", "origin", "main"])
    print(label + " HEAD " + gout(repo, ["rev-parse", "HEAD"]))
    print(label + " ORIGIN_MAIN " + gout(repo, ["rev-parse", "origin/main"]))
    print(label + " BEHIND_AHEAD " + gout(repo, ["rev-list", "--left-right", "--count", "origin/main...HEAD"]))
    print(gout(repo, ["status", "--short", "--branch", "--untracked-files=normal"]))
print("DONE")
