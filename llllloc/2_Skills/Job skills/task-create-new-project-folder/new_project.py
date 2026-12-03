#!/usr/bin/env python3
"""Make one new project folder from his master. Never overwrites, never deletes.
Run: new_project.py "<place>" "<Client_Project>" [--date YYMMDD] [--dry-run]
     new_project.py --find "<words>"     list folders that may be the same job
     new_project.py --refresh            bring the brain copy of the master up to date
     new_project.py --self-test"""
import argparse, datetime, filecmp, gzip, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HOME = Path.home()
MASTER = HOME / "Desktop/MY TEMPLATE/Video"
NOTES = HOME / "Desktop/Claude/llllloc/7_Templates/PROJECT-TEMPLATE/*_PROJECT FILES/*_CLAUDE"
COPY = HOME / "Desktop/Claude/llllloc/7_Templates/MASTER PROJECT FOLDER/Video.zip"  # a zip: the Drive backup drops empty folders and color tags
TOP_NOTES = ["STATE.md", "PROJECT.md", "DECISIONS.md", "FEEDBACK-LOG.md"]
PLACES = [Path("/Volumes/CREATIVE #1")] + [HOME / "Desktop/PERSONAL PROJECT" / k
          for k in ("AI", "Motion design", "Video", "Design", "2D", "3D", "Photos")]


def tree(root):
    return {p.relative_to(root) for p in root.rglob("*") if p.name != ".DS_Store"}


def differences(a, b):
    bad = [str(p) for p in tree(a) ^ tree(b)]
    for p in tree(a) & tree(b):
        if (a / p).is_file() and not filecmp.cmp(a / p, b / p, shallow=False):
            bad.append(str(p))
    tag = "com.apple.metadata:_kMDItemUserTags"
    for p in tree(a):
        read = lambda r: subprocess.run(["xattr", "-px", tag, str(r / p)], capture_output=True).stdout
        if read(a) != read(b):
            bad.append(f"color tag: {p}")
    return bad


def unzip(copy):
    t = Path(tempfile.mkdtemp())
    subprocess.run(["ditto", "-x", "-k", str(copy), str(t)], check=True)
    return next(d for d in t.iterdir() if d.is_dir())


def get_master(master, copy):
    """His master, or the brain copy when the master is not on this Mac."""
    if master.is_dir() or not copy.is_file():
        return master
    print("NOTE: no master on this Mac, used the brain copy:", copy)
    return unzip(copy)


def refresh(master, copy):
    """Keep the brain copy equal to his master. The old zip goes to Old/."""
    if copy.is_file() and not differences(master, unzip(copy)):
        return False
    new = Path(tempfile.mkdtemp()) / copy.name
    subprocess.run(["ditto", "-c", "-k", "--sequesterRsrc", "--keepParent", str(master), str(new)], check=True)
    if differences(master, unzip(new)):
        print("WARN: the brain copy was not refreshed, the new zip differs from the master")
        return False
    copy.parent.mkdir(parents=True, exist_ok=True)
    if copy.is_file():
        old = copy.parent / "Old" / datetime.datetime.now().strftime("%y%m%d_%H%M%S")
        old.mkdir(parents=True)
        shutil.move(copy, old / copy.name)
    shutil.copyfile(new, copy)
    return True


def old_versions(master):
    """Warn when an empty app project in the master is older than the installed app."""
    out = []
    def installed(name):
        hits = [int(m.group(1)) for d in Path("/Applications").glob(f"Adobe {name} 20*")
                if (m := re.search(r"20(\d\d)$", d.name))]
        return max(hits, default=0)
    for f in master.rglob("*.prproj"):
        m = re.search(rb"MZ\.BuildVersion\.Modified>(\d+)\.", gzip.decompress(f.read_bytes()))
        if m and int(m.group(1)) < installed("Premiere Pro"):
            out.append(f"{f.name} is from Premiere {m.group(1).decode()}, installed is {installed('Premiere Pro')}")
    for f in master.rglob("*.aep"):
        # shortcut: header byte 33 is the AE major version + 71, read on AE 25 and 27 only
        v = f.read_bytes()[33] - 71
        if v < installed("After Effects"):
            out.append(f"{f.name} is from After Effects {v}, installed is {installed('After Effects')}")
    return out


def find(words):
    want = [w for w in re.split(r"[\W_]+", words.lower()) if len(w) > 2]
    for place in PLACES:
        for d in sorted(place.iterdir()) if place.is_dir() else []:
            hit = [w for w in want if w in d.name.lower()]
            if d.is_dir() and hit:
                yield len(hit), d


def make(place, name, date, master, notes, dry=False):
    if not place.is_dir():
        sys.exit(f"STOP: this place does not exist (drive not plugged in?): {place}")
    if not master.is_dir():
        sys.exit(f"STOP: his master folder is missing: {master}")
    if (not re.fullmatch(r"\d{6}", date) or not name.isascii() or not name.strip()
            or name != name.strip() or name.startswith(".") or re.search(r'[/:\\\n]', name)):
        sys.exit("STOP: bad date or name (plain letters only, no / or :)")
    job = place / f"{date}_{name}"
    same = [d for d in place.iterdir() if d.name.lower() == job.name.lower()]
    if same:
        sys.exit(f"STOP: it exists already: {same[0]}")
    if not all((notes / n).is_file() for n in TOP_NOTES):
        sys.exit(f"STOP: Claude's note files are missing in {notes}")
    if dry:
        return job
    job.mkdir()  # a fresh folder dates today; a copied one keeps the master's date
    for item in master.iterdir():
        if item.name != ".DS_Store":
            subprocess.run(["cp", "-Rp", str(item), str(job)], check=True)
    bad = differences(master, job)
    if bad:
        sys.exit(f"FAIL: the copy differs from the master, left in place: {job}\n" + "\n".join(bad))
    for n in TOP_NOTES:
        shutil.copyfile(notes / n, job / "*_PROJECT FILES/*_CLAUDE" / n)
    return job


def self_test():
    t = Path(tempfile.mkdtemp())
    (t / "place").mkdir()
    job = make(t / "place", "Client_Test Job", "261201", MASTER, NOTES)
    assert job.name == "261201_Client_Test Job"
    assert datetime.date.fromtimestamp(os.stat(job).st_birthtime) == datetime.date.today()
    assert all((job / "*_PROJECT FILES/*_CLAUDE" / n).is_file() for n in TOP_NOTES)
    assert len(tree(job) - tree(MASTER)) == len(TOP_NOTES)
    for args in [(t / "place", "client_test job"), (t / "gone", "X"), (t / "place", "a/b"),
                 (t / "place", "Tape à"), (t / "place", " x")]:
        try:
            make(*args, "261201", MASTER, NOTES)
        except SystemExit as e:
            assert str(e).startswith("STOP"), e
        else:
            raise AssertionError(f"not refused: {args}")
    m, c = t / "Video", t / "brain/Video.zip"
    subprocess.run(["cp", "-Rp", str(MASTER), str(m)], check=True)
    assert refresh(m, c) and not refresh(m, c)
    (m / "6_NEW EMPTY").mkdir()
    assert refresh(m, c) and len(list((c.parent / "Old").iterdir())) == 1
    back = get_master(t / "no master here", c)
    assert not differences(m, back) and (back / "6_NEW EMPTY").is_dir()
    (job / "1_VISUAL ASSET/extra").mkdir()
    subprocess.run(["xattr", "-d", "com.apple.metadata:_kMDItemUserTags", str(job / "1_VISUAL ASSET/**_Ref")], check=True)
    bad = differences(MASTER, job)
    assert any("extra" in b for b in bad) and any("color tag" in b for b in bad), bad
    print("self-test passed:", t)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("place", nargs="?"), a.add_argument("name", nargs="?")
    a.add_argument("--date", default=datetime.date.today().strftime("%y%m%d"))
    a.add_argument("--dry-run", action="store_true")
    a.add_argument("--find")
    a.add_argument("--refresh", action="store_true")
    a.add_argument("--self-test", action="store_true")
    o = a.parse_args()
    if o.self_test:
        self_test()
    elif o.refresh:
        print("BRAIN COPY REFRESHED:" if refresh(MASTER, COPY) else "BRAIN COPY IS CURRENT:", COPY)
    elif o.find:
        for n, d in sorted(find(o.find), key=lambda x: (x[0], x[1].name), reverse=True)[:10]:
            print(n, d)
        for p in PLACES[:1]:
            if not p.is_dir():
                print("NOTE: drive not plugged in, not searched:", p)
    elif o.place and o.name:
        master = get_master(MASTER, COPY)
        job = make(Path(o.place).expanduser(), o.name, o.date, master, NOTES, o.dry_run)
        print("WOULD MAKE:" if o.dry_run else "MADE:", job)
        for w in old_versions(master):
            print("OLD FILE IN MASTER:", w)
        if master == MASTER and not o.dry_run and refresh(MASTER, COPY):
            print("BRAIN COPY REFRESHED:", COPY)
    else:
        a.error("place and name are needed")
