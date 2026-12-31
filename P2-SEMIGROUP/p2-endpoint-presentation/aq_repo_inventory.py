import os
import subprocess

home = os.path.expanduser("~")
skip = {
    ".cache", ".local", ".npm", ".elan", ".cargo", ".rustup",
    ".gradle", ".termux", "node_modules", "__pycache__"
}
repos = []

for root, dirs, files in os.walk(home):
    depth = root[len(home):].count(os.sep)
    if depth >= 5:
        dirs[:] = []
    dirs[:] = [d for d in dirs if d not in skip]
    if ".git" in dirs or ".git" in files:
        repos.append(root)
        if ".git" in dirs:
            dirs.remove(".git")

def git(repo, args):
    return subprocess.run(
        ["git", "-C", repo] + args,
        text=True,
        capture_output=True,
        timeout=30
    )

for repo in sorted(repos):
    rel = os.path.relpath(repo, home)
    print("=== REPO ===")
    print("PATH ~/" + rel)
    remote = git(repo, ["remote", "-v"]).stdout.strip()
    print(remote if remote else "NO REMOTE")
    branch = git(repo, ["branch", "--show-current"]).stdout.strip()
    head = git(repo, ["rev-parse", "--short=12", "HEAD"]).stdout.strip()
    print("BRANCH " + (branch if branch else "DETACHED"))
    print("HEAD " + head)
    upstream = git(repo, ["rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}"])
    if upstream.returncode == 0:
        up = upstream.stdout.strip()
        counts = git(repo, ["rev-list", "--left-right", "--count", up + "...HEAD"])
        print("UPSTREAM " + up)
        print("BEHIND_AHEAD " + counts.stdout.strip())
    else:
        print("UPSTREAM NONE")
    status = git(repo, ["status", "--porcelain=v1", "--untracked-files=normal"]).stdout.splitlines()
    tracked = [line for line in status if not line.startswith("??")]
    untracked = [line for line in status if line.startswith("??")]
    print("TRACKED_CHANGES " + str(len(tracked)))
    for line in tracked[:30]:
        print(line)
    print("UNTRACKED_ENTRIES " + str(len(untracked)))
    for line in untracked[:40]:
        print(line)
    last = git(repo, ["log", "-1", "--oneline"]).stdout.strip()
    print("LAST " + last)
    print()

print("REPO_COUNT " + str(len(repos)))
print("DONE")
