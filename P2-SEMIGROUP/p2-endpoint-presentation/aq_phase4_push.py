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
        if not os.path.isfile(path):
            continue
        with open(path, "rb") as f:
            data = f.read()
        text = data.decode("utf-8", "ignore")
        if secret_re.search(text):
            hits.append(path)
    return hits

def tracked_clean(repo):
    raw = git(repo, ["status", "--porcelain=v1", "--untracked-files=no"]).stdout.strip()
    return raw == ""

def copy_candidate(rows, conflicts, primary, source, dest_rel, label):
    dest = os.path.join(primary, dest_rel)
    if not os.path.isfile(source):
        conflicts.append(label + " source missing " + source)
        return
    if os.path.exists(dest):
        if os.path.isfile(dest) and sha(source) == sha(dest):
            rows.append((label, source, dest_rel, os.path.getsize(source), sha(source), "already_same"))
        else:
            conflicts.append(label + " destination conflict " + dest_rel)
        return
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    shutil.copy2(source, dest)
    rows.append((label, source, dest_rel, os.path.getsize(source), sha(source), "copied"))

def in_place_candidate(rows, primary, dest_rel, label):
    dest = os.path.join(primary, dest_rel)
    if os.path.isfile(dest):
        rows.append((label, dest, dest_rel, os.path.getsize(dest), sha(dest), "in_place"))
    else:
        rows.append((label, dest, dest_rel, 0, "MISSING", "missing"))

def staged_paths(repo):
    raw = git(repo, ["diff", "--cached", "--name-only", "-z"]).stdout
    return [p for p in raw.split("\0") if p]

def commit_push(repo, message_lines):
    staged = staged_paths(repo)
    print("STAGED_COUNT " + str(len(staged)))
    print(gout(repo, ["diff", "--cached", "--stat"]).splitlines()[-1] if staged else "NO_STAGED")
    if not staged:
        print("NO_COMMIT")
        return
    args = ["commit"]
    for line in message_lines:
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

print("=== FASTAPI RECEIPT COMMIT ===")
print(gout(aq, ["show", "--stat", "--oneline", "dbce306"]))
print(gout(aq, ["show", "--name-only", "--format=", "dbce306"]))
r = git(aq, ["grep", "-I", "-n", "-i", "fastapi", "HEAD", "--", "."])
lines = r.stdout.strip().splitlines() if r.stdout.strip() else []
print("TRACKED_FASTAPI_HITS " + str(len(lines)))
for line in lines[:40]:
    print(line)
print()

print("=== AQARION PRESERVATION IMPORT ===")
git(aq, ["fetch", "origin", "main"])
print("HEAD " + gout(aq, ["rev-parse", "HEAD"]))
print("ORIGIN_MAIN " + gout(aq, ["rev-parse", "origin/main"]))
print("TRACKED_CLEAN " + str(tracked_clean(aq)))
rows = []
conflicts = []

family_rel = "[STRIPPED 134 bytes]"
family_abs = os.path.join(aq, family_rel)
for cur, dirs, files in os.walk(family_abs):
    dirs[:] = [d for d in dirs if d != ".git"]
    for name in sorted(files):
        path = os.path.join(cur, name)
        rel = os.path.relpath(path, aq)
        in_place_candidate(rows, aq, rel, "family3-serialization-fix")

probe_rel = "AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/imports/2026-12-18/AQARION_FAMILY3_N7_N8_soh5NuxI/serialization_probe.m2"
in_place_candidate(rows, aq, probe_rel, "family3-serialization-probe")

release = J("AQARION-release-control-u7qcntie", "checkout")
for rel in staged_paths(release):
    copy_candidate(rows, conflicts, aq, os.path.join(release, rel), rel, "release-control-staged")
copy_candidate(rows, conflicts, aq, os.path.join(release, "RUN_ONE.sh"),
               "AQARION-QUANTARION-AI/research/resolution-evidence/review-20261117T042722Z/RUN_ONE.sh",
               "release-control-run-one")

tablet = J("AQARION-tablet")
for rel in staged_paths(tablet):
    copy_candidate(rows, conflicts, aq, os.path.join(tablet, rel), rel, "tablet-staged")
copy_candidate(rows, conflicts, aq, os.path.join(tablet, "check_p2_generation.py"),
               "AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/tools/check_p2_generation.py",
               "tablet-script")
copy_candidate(rows, conflicts, aq, os.path.join(tablet, "claim_ledger.py"),
               "AQARION-QUANTARION-AI/research/claim-ledger/claim_ledger.py",
               "tablet-script")
copy_candidate(rows, conflicts, aq, os.path.join(tablet, "exact_pack.py"),
               "AQARION-QUANTARION-AI/research/exact-tools/exact_pack.py",
               "tablet-script")

copy_candidate(rows, conflicts, aq, J("yang-mills-audit", "YM", "submissions", "openai-20261028", "c.py"),
               "AQARION-QUANTARION-AI/research/yang-mills-audit/submissions/openai-20261028/c.py",
               "ym-submission")
copy_candidate(rows, conflicts, aq, J("yang-mills-audit", "YM", "submissions", "openai-20261028", "h.py"),
               "AQARION-QUANTARION-AI/research/yang-mills-audit/submissions/openai-20261028/h.py",
               "ym-submission")

archive_home = J("AQARION-resolution-evidence-20261114T171514834259Z.tar.gz")
archive_tracked = J("AQARION", "AQARION-QUANTARION-AI", "research", "extended-cover-algebra", "checkpoints", "2026-11-15", "evidence", "home-intake", "AQARION-resolution-evidence-20261114T171514834259Z.tar.gz")
print("YM_ARCHIVE_HOME_SHA256 " + sha(archive_home))
print("YM_ARCHIVE_TRACKED_SHA256 " + (sha(archive_tracked) if os.path.isfile(archive_tracked) else "MISSING"))
print("CANDIDATE_ROWS " + str(len(rows)))
print("CONFLICTS " + str(conflicts))
secrets = secret_scan([row[1] for row in rows])
print("SECRET_SCAN_HITS " + str(secrets))

if tracked_clean(aq) and not conflicts and not secrets:
    manifest_rel = "AQARION-QUANTARION-AI/research/preservation-imports/2026-12-31-phase4/MANIFEST.md"
    manifest_abs = os.path.join(aq, manifest_rel)
    os.makedirs(os.path.dirname(manifest_abs), exist_ok=True)
    with open(manifest_abs, "w") as f:
        f.write("# Phase 4 preservation import 2026-12-31\n\n")
        f.write("Governance: FROZEN / EXACT / NO PROMOTION. C4 BLOCKED. Publication BLOCKED. Lean OPEN. promotable=false.\n\n")
        f.write("Imported files are preserved at the destinations below. Recorded statuses inside imported files are not rechecked and are not promoted by this import.\n\n")
        f.write("Source heads:\n")
        f.write("- release-control branch " + gout(release, ["branch", "--show-current"]) + " head " + gout(release, ["rev-parse", "HEAD"]) + "\n")
        f.write("- tablet branch " + gout(tablet, ["branch", "--show-current"]) + " head " + gout(tablet, ["rev-parse", "HEAD"]) + "\n")
        f.write("- AQARION base " + gout(aq, ["rev-parse", "HEAD"]) + "\n\n")
        f.write("Excluded: less-help junk file at AQARION root; nested AQ-FDDS-003 and AQARION-PUBLIC-IMPORT clones whose heads are already ancestors of AQARION main.\n\n")
        f.write("| label | destination | bytes | sha256 | status |\n")
        f.write("| --- | --- | ---: | --- | --- |\n")
        for label, source, dest_rel, size, digest, status in rows:
            f.write("| " + label + " | " + dest_rel + " | " + str(size) + " | " + digest + " | " + status + " |\n")
    stage = [row[2] for row in rows] + [manifest_rel]
    r = git(aq, ["add", "--"] + stage)
    print(r.stdout.strip())
    print(r.stderr.strip())
    commit_push(aq, [
        "Preserve Family3, resolution, tablet, and YM research imports",
        "Governance: FROZEN / EXACT / NO PROMOTION. C4 BLOCKED. Publication BLOCKED. Lean OPEN. promotable=false. Imported recorded statuses are not rechecked or promoted."
    ])
else:
    print("AQARION_COMMIT_SKIPPED")
print()

print("=== AQARION-LEAN PRESERVATION IMPORT ===")
git(lean, ["fetch", "origin", "main"])
print("HEAD " + gout(lean, ["rev-parse", "HEAD"]))
print("ORIGIN_MAIN " + gout(lean, ["rev-parse", "origin/main"]))
print("TRACKED_CLEAN " + str(tracked_clean(lean)))

raw = git(lean, ["status", "--porcelain=v1", "-z", "--untracked-files=all"]).stdout
untracked_before = []
for item in raw.split("\0"):
    if len(item) >= 4 and item[:2] == "??":
        untracked_before.append(item[3:])
print("UNTRACKED_BEFORE " + str(len(untracked_before)))
allowed = []
outside = []
for rel in untracked_before:
    if rel == "P2-SEMIGROUP/p2-core/lake-manifest.json" or rel.startswith("P2-SEMIGROUP/p2-endpoint-presentation/") or rel.startswith("REPORTS/"):
        allowed.append(rel)
    else:
        outside.append(rel)
print("OUTSIDE_ALLOWED " + str(outside))

lean_rows = []
lean_conflicts = []
report_src = J("aq_lean_report_D6pH0Upo", "L", "REPORTS")
for cur, dirs, files in os.walk(report_src):
    dirs[:] = [d for d in dirs if d != ".git"]
    for name in sorted(files):
        path = os.path.join(cur, name)
        rel = os.path.join("REPORTS", os.path.relpath(path, report_src))
        copy_candidate(lean_rows, lean_conflicts, lean, path, rel, "lean-report-d")
print("REPORT_ROWS " + str(len(lean_rows)))
print("LEAN_CONFLICTS " + str(lean_conflicts))

trace = J("aq_trace_BJIEILUi", "L")
trace_diff = gout(trace, ["diff", "--", "P2-SEMIGROUP/p2-mathlib/P2Skeleton.lean"])
trace_rel = "P2-SEMIGROUP/p2-endpoint-presentation/evidence/trace-p2skeleton-unit-trace.diff"
trace_abs = os.path.join(lean, trace_rel)
trace_text = "Source clone: aq_trace_BJIEILUi/L\nSource head: " + gout(trace, ["rev-parse", "HEAD"]) + "\nGovernance: preserved diff only; not applied to primary P2Skeleton.lean.\n\n" + trace_diff + "\n"
if os.path.exists(trace_abs):
    if open(trace_abs).read() != trace_text:
        lean_conflicts.append("trace diff destination conflict")
else:
    os.makedirs(os.path.dirname(trace_abs), exist_ok=True)
    with open(trace_abs, "w") as f:
        f.write(trace_text)

token_re = re.compile(r"\b(sorry|admit|axiom|native_decide)\b")
token_hits = []
for rel in untracked_before:
    if rel.endswith(".lean"):
        path = os.path.join(lean, rel)
        with open(path, "r", errors="ignore") as f:
            for i, line in enumerate(f, 1):
                if token_re.search(line):
                    token_hits.append(rel + ":" + str(i) + ":" + line.rstrip())
for label, source, dest_rel, size, digest, status in lean_rows:
    if dest_rel.endswith(".lean"):
        with open(source, "r", errors="ignore") as f:
            for i, line in enumerate(f, 1):
                if token_re.search(line):
                    token_hits.append(dest_rel + ":" + str(i) + ":" + line.rstrip())
print("LEAN_TOKEN_HITS " + str(len(token_hits)))
for hit in token_hits[:40]:
    print(hit)

candidate_paths = [os.path.join(lean, rel) for rel in allowed] + [row[1] for row in lean_rows] + [trace_abs]
secrets = secret_scan(candidate_paths)
print("SECRET_SCAN_HITS " + str(secrets))

if tracked_clean(lean) and not outside and not lean_conflicts and not secrets:
    manifest_rel = "P2-SEMIGROUP/p2-endpoint-presentation/evidence/preservation-import-2026-12-31/MANIFEST.md"
    manifest_abs = os.path.join(lean, manifest_rel)
    os.makedirs(os.path.dirname(manifest_abs), exist_ok=True)
    with open(manifest_abs, "w") as f:
        f.write("# Lean preservation import 2026-12-31\n\n")
        f.write("Governance: FROZEN / EXACT / NO PROMOTION. C4 BLOCKED. Publication BLOCKED. Lean OPEN. promotable=false.\n\n")
        f.write("Base AQARION-LEAN head: " + gout(lean, ["rev-parse", "HEAD"]) + "\n\n")
        f.write("Untracked files before import: " + str(len(untracked_before)) + "\n\n")
        f.write("Report source: aq_lean_report_D6pH0Upo/L head " + gout(J("aq_lean_report_D6pH0Upo", "L"), ["rev-parse", "HEAD"]) + ", copied REPORTS files: " + str(len(lean_rows)) + "\n\n")
        f.write("Trace source: aq_trace_BJIEILUi/L head " + gout(trace, ["rev-parse", "HEAD"]) + ", diff preserved at evidence/trace-p2skeleton-unit-trace.diff and not applied.\n\n")
        f.write("Lean token scan hits in candidate .lean files: " + str(len(token_hits)) + "\n\n")
        f.write("Ignored .olean build artifacts are not staged by this import.\n")
    r = git(lean, ["add", "-A", "--", "P2-SEMIGROUP/p2-core/lake-manifest.json", "P2-SEMIGROUP/p2-endpoint-presentation", "REPORTS"])
    print(r.stdout.strip())
    print(r.stderr.strip())
    commit_push(lean, [
        "Preserve P2 endpoint audit evidence and semigroup report",
        "Governance: FROZEN / EXACT / NO PROMOTION. C4 BLOCKED. Publication BLOCKED. Lean OPEN. promotable=false. Preservation import only; no claim upgrade."
    ])
else:
    print("LEAN_COMMIT_SKIPPED")
print("DONE")
