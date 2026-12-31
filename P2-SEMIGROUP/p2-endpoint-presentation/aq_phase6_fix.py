import os
import re
import shutil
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
tablet = J("AQARION-tablet")

print("=== AQARION PHASE6 DISCOVERY ===")
git(aq, ["fetch", "origin", "main"])
print("HEAD " + gout(aq, ["rev-parse", "HEAD"]))
print("ORIGIN_MAIN " + gout(aq, ["rev-parse", "origin/main"]))
print("TRACKED_CLEAN " + str(tracked_clean(aq)))

raw = git(aq, ["status", "--porcelain=v1", "-z", "--untracked-files=all"]).stdout
print("UNTRACKED_EXACT")
for item in raw.split("\0"):
    if len(item) >= 4 and item[:2] == "??":
        print(repr(item[3:]))

parent_rel = "[STRIPPED 83 bytes]"
parent_abs = os.path.join(aq, parent_rel)
print("PARENT_EXISTS " + str(os.path.exists(parent_abs)))
family_files = []
if os.path.isdir(parent_abs):
    entries = sorted(os.listdir(parent_abs))
    print("PARENT_ENTRIES_REPR")
    for e in entries:
        print(repr(e))
    for e in entries:
        if "SERIALIZATION_FIX" in e:
            base = os.path.join(parent_abs, e)
            print("FAMILY_DIR_REPR " + repr(e) + " isdir=" + str(os.path.isdir(base)))
            for cur, dirs, files in os.walk(base):
                dirs[:] = [d for d in dirs if d != ".git"]
                for name in sorted(files):
                    family_files.append(os.path.relpath(os.path.join(cur, name), aq))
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

print("TABLET_STAGED_LOGS")
for rel in staged_paths(tablet):
    if rel.endswith(".log"):
        src = os.path.join(tablet, rel)
        dest = os.path.join(aq, rel)
        print(repr(rel) + " src_exists=" + str(os.path.isfile(src)) + " dest_exists=" + str(os.path.isfile(dest)))
        if os.path.isfile(src) and not os.path.isfile(dest):
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copy2(src, dest)
            print("COPIED_MISSING_LOG " + repr(rel))
        if os.path.isfile(dest) and rel not in tracked and rel not in log_files:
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
    manifest_rel = "AQARION-QUANTARION-AI/research/preservation-imports/2026-12-31-phase6/MANIFEST.md"
    manifest_abs = os.path.join(aq, manifest_rel)
    os.makedirs(os.path.dirname(manifest_abs), exist_ok=True)
    with open(manifest_abs, "w") as f:
        f.write("# Phase 6 correction import 2026-12-31\n\n")
        f.write("Governance: FROZEN / EXACT / NO PROMOTION. C4 BLOCKED. Publication BLOCKED. Lean OPEN. promotable=false.\n\n")
        f.write("Correction: phase 4 and phase 5 hardcoded paths did not match the Family 3 serialization-fix directory or one evidence log exactly. Phase 6 discovered exact paths from the parent directory listing and filesystem walk against tracked files, then force-added only those explicit files.\n\n")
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
    print("AQARION_PHASE6_COMMIT_SKIPPED")
print()

print("=== FASTAPI VERIFY ===")
git(fastapi, ["fetch", "origin", "main"])
print("HEAD " + gout(fastapi, ["rev-parse", "HEAD"]))
print("ORIGIN_MAIN " + gout(fastapi, ["rev-parse", "origin/main"]))
print(gout(fastapi, ["status", "--short", "--branch", "--untracked-files=normal"]))
print()

print("=== LEAN PRESERVE PHASE6 SCRIPT ===")
git(lean, ["fetch", "origin", "main"])
print("HEAD " + gout(lean, ["rev-parse", "HEAD"]))
print("ORIGIN_MAIN " + gout(lean, ["rev-parse", "origin/main"]))
script_rel = "P2-SEMIGROUP/p2-endpoint-presentation/aq_phase6_fix.py"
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
        "Preserve phase6 correction script",
        "Governance: FROZEN / EXACT / NO PROMOTION. Preservation script only; no claim upgrade."
    ])
else:
    print("LEAN_PHASE6_COMMIT_SKIPPED")
print()

print("=== FINAL THREE REPO STATE ===")
for label, repo in [("AQARION", aq), ("AQARION-LEAN", lean), ("Aqarion-Fastapi", fastapi)]:
    git(repo, ["fetch", "origin", "main"])
    print(label + " HEAD " + gout(repo, ["rev-parse", "HEAD"]))
    print(label + " ORIGIN_MAIN " + gout(repo, ["rev-parse", "origin/main"]))
    print(label + " BEHIND_AHEAD " + gout(repo, ["rev-list", "--left-right", "--count", "origin/main...HEAD"]))
    print(gout(repo, ["status", "--short", "--branch", "--untracked-files=normal"]))
print("DONE")
