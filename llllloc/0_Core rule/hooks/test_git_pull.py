"""Test the git-pull hook (8 Nov 2026): 4 sessions starting at once all fast-forward, an up-to-date
brain says 0 new commits, a dead remote prints the failure line. Run: python3 test_git_pull.py"""
import os, subprocess, sys, tempfile

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "llllloc_hooks.py")


def sh(*a, cwd=None):
    subprocess.run(a, cwd=cwd, check=True, capture_output=True)


def head(path):
    return subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def hook(brain):
    return subprocess.Popen([sys.executable, HOOK, "git-pull"], env={**os.environ, "LLLLLOC_BRAIN": brain},
                            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def commit(seed):
    with open(os.path.join(seed, "AGENTS.md"), "a") as f:
        f.write("x\n")
    sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qam", "next", cwd=seed)
    sh("git", "push", "-q", "origin", "main", cwd=seed)


t = tempfile.mkdtemp()
remote, seed, brain = (os.path.join(t, n) for n in ("remote.git", "seed", "brain"))
sh("git", "init", "-q", "--bare", "-b", "main", remote)
sh("git", "clone", "-q", remote, seed)
os.makedirs(os.path.join(seed, ".claude-plugin"))
open(os.path.join(seed, ".claude-plugin", "marketplace.json"), "w").write("{}")
open(os.path.join(seed, "AGENTS.md"), "w").write("a\n")
sh("git", "add", "-A", cwd=seed)
commit(seed)
sh("git", "clone", "-q", remote, brain)

for _ in range(3):  # the race: 4 hooks at the same moment
    commit(seed)
    outs = [p.communicate()[0] for p in [hook(brain) for _ in range(4)]]
    assert head(brain) == head(seed), outs
    assert all("up to date with GitHub" in o for o in outs), outs

o = hook(brain).communicate()[0]
assert "(0 new commits pulled)" in o, o

sh("git", "remote", "set-url", "origin", os.path.join(t, "missing.git"), cwd=brain)
o = hook(brain).communicate()[0]
assert "the pull failed" in o, o
print("ok: race x3, up to date, dead remote")
