"""Build a CANDIDATE PROJECT-01 1.1.0 executable with PyInstaller (README §F.2.6 E-A, E-G.2, E-G.3).

    python project01_ordered_units/packaging/build_exe.py --mode onedir|onefile --label <label>
                                                          [--source worktree|<git revision>]

Run with any interpreter; PyInstaller itself runs in the separate, pinned build environment
build/env-pyinstaller (requirements-build.txt). Steps:

1. **Source snapshot**, all from ONE source (finding P01-R2): the four packages the program imports
   (machine_exchange, machine_runner, machine_sorter, project01_ordered_units, without tests/,
   evidence/ and packaging/) **and the entry script** packaging/exe_entry.py (written as
   p01_exe_entry.py), from the working tree, or as the selected revision's stored blobs read with
   `git cat-file` (the committed bytes, authoritative for the final build: P01-R3; not `git archive`,
   which applies the local line-ending conversion). The SHA-256
   of every snapshot file, the entry included, is recorded with their combined fingerprint.
2. **Refusals before building:**
   - the snapshot's sorter must have the frozen fingerprint e24a99c1...;
   - the container files must have the trusted digests in the snapshot's cli.py;
   - for a revision build, the running build script and requirements-build.txt must be byte-identical
     to that revision's, so the recipe cannot silently come from a different working tree;
   - the build environment's installed packages must be exactly the pinned ones.
3. **PyInstaller**, with the exact command recorded, from the snapshot only (never the repository).
4. **Staging:** build/stage/<label>/release/project01/v1.1.0/project01_v1.1.0/ (the artifact folder)
   and manifest.json beside it (INFRA-02 build_artifact_manifest: every file's size and SHA-256).
   Nothing is written to dist/: an artifact moves there only on acceptance, and an accepted
   version folder is never overwritten (E-A.2, E-A.3).
5. **Record:** build_record.json (source, the recipe's identities, versions, command, durations,
   file counts, digests).

Each build is a new candidate (E-A.5a): its identity is its own manifest, never an earlier one's.
An existing label is refused, so earlier builds and failed builds are kept.
"""

import argparse
import hashlib
import json
import os
import pathlib
import platform
import shutil
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from machine_runner import build_artifact_manifest, parse_artifact_manifest  # noqa: E402

VERSION = "1.1.0"
NAME = f"project01_v{VERSION}"
BUILD_PY = ROOT / "build" / "env-pyinstaller" / "Scripts" / "python.exe"
PACKAGES = ("machine_exchange", "machine_runner", "machine_sorter", "project01_ordered_units")
ENTRY_SOURCE = "project01_ordered_units/packaging/exe_entry.py"
ENTRY_NAME = "p01_exe_entry.py"
RECIPE_FILES = ("project01_ordered_units/packaging/build_exe.py",
                "project01_ordered_units/packaging/requirements-build.txt")
SORTER_MODULES = ["__init__", "bootstrap", "checker", "generator", "meta", "router", "sorter", "store", "tagged",
                  "tagger", "values"]
SORTER_FROZEN = "e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7"
BUNDLED = (("machine_exchange", "1.0.0"), ("machine_runner", "1.0.0"),
           ("machine_sorter", "0.7.0 (fingerprint e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7)"),
           ("project01_ordered_units core", "1.0.0"))


class Refused(SystemExit):
    pass


def sha(data):
    return hashlib.sha256(data).hexdigest()


def keep(rel):
    parts = pathlib.PurePosixPath(rel).parts
    return not ({"tests", "evidence", "__pycache__", "packaging"} & set(parts[1:])) \
        and pathlib.PurePosixPath(rel).suffix in (".py", ".json")


def _git(root, *args, text=False):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, check=True, text=text).stdout


def resolve(source, root=ROOT):
    """'worktree', or the full commit id of a git revision."""
    if source == "worktree":
        return source
    return _git(root, "rev-parse", "--verify", f"{source}^{{commit}}", text=True).strip()


def read_source_file(rel, source, root=ROOT):
    """The bytes of one repository file at the selected source: the working tree, or the commit's
    stored blob exactly (git cat-file applies no line-ending or other conversion)."""
    if source == "worktree":
        return (pathlib.Path(root) / rel).read_bytes()
    return _git(root, "cat-file", "blob", f"{source}:{rel}")


def committed_files(source, root=ROOT):
    """{path: stored blob bytes} of every file of PACKAGES at a commit. NOT git archive: archive applies
    the local line-ending conversion (core.autocrlf), so its bytes are not the committed ones."""
    listing = _git(root, "ls-tree", "-r", "-z", source, "--", *PACKAGES).split(b"\x00")
    entries = []
    for item in filter(None, listing):
        meta, path = item.split(b"\t", 1)
        mode, kind, obj = meta.split()
        if kind == b"blob":
            entries.append((path.decode("utf-8"), obj.decode("ascii")))
    batch = subprocess.run(["git", "cat-file", "--batch"], cwd=root, check=True, capture_output=True,
                           input="".join(f"{obj}\n" for _, obj in entries).encode("ascii")).stdout
    out, pos = {}, 0
    for path, obj in entries:
        header_end = batch.index(b"\n", pos)
        got, kind, size = batch[pos:header_end].split()
        if got.decode("ascii") != obj or kind != b"blob":
            raise RuntimeError(f"git cat-file returned {got!r} for {path}")
        start = header_end + 1
        data = batch[start:start + int(size)]
        if hashlib.sha1(b"blob %d\x00" % len(data) + data).hexdigest() != obj:     # exactly the stored object
            raise RuntimeError(f"the bytes read for {path} are not git object {obj}")
        out[path] = data
        pos = start + int(size) + 1
    return out


def snapshot(src, source, root=ROOT):
    """Copy the packages AND the entry script from one source into src; returns a description.
    source is 'worktree' or a full commit id (from resolve)."""
    src, root = pathlib.Path(src), pathlib.Path(root)
    if source == "worktree":
        for pkg in PACKAGES:
            for p in sorted((root / pkg).rglob("*")):
                rel = p.relative_to(root).as_posix()
                if p.is_file() and keep(rel):
                    (src / rel).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(p, src / rel)
        head = _git(root, "rev-parse", "HEAD", text=True).strip()
        description = f"uncommitted working tree (parent commit {head})"
    else:
        for rel, data in committed_files(source, root).items():
            if keep(rel):
                (src / rel).parent.mkdir(parents=True, exist_ok=True)
                (src / rel).write_bytes(data)
        description = source
    (src / ENTRY_NAME).write_bytes(read_source_file(ENTRY_SOURCE, source, root))     # the same source (P01-R2)
    return description


def source_identity(src):
    """Every snapshot file (entry included) with its SHA-256, and their combined fingerprint."""
    src = pathlib.Path(src)
    files = sorted((p.relative_to(src).as_posix(), sha(p.read_bytes())) for p in src.rglob("*") if p.is_file())
    return files, sha("".join(f"{p}:{h}\n" for p, h in files).encode("ascii"))


def recipe_identity(source, root=ROOT):
    """The build recipe's files at the selected source and as they are running now. For a revision
    build they must agree, so a changed working tree cannot alter a selected-commit build."""
    rows = []
    for rel in RECIPE_FILES:
        at_source = sha(read_source_file(rel, source, root))
        running = sha((pathlib.Path(root) / rel).read_bytes())
        rows.append({"path": rel, "sha256_at_source": at_source, "sha256_running": running})
    mismatched = [r["path"] for r in rows if r["sha256_at_source"] != r["sha256_running"]]
    if source != "worktree" and mismatched:
        raise Refused(f"refused: {', '.join(mismatched)} in the working tree differ from {source}; "
                      "build a revision only with that revision's recipe")
    return rows


def pinned_packages(requirements_text):
    pins = {}
    for line in requirements_text.splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            name, version = line.split()[0].split("==")
            pins[name.lower()] = version
    return pins


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("onedir", "onefile"), required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--source", default="worktree")
    args = ap.parse_args(argv)
    stage = ROOT / "build" / "stage" / args.label
    if stage.exists():
        raise Refused(f"{stage} exists: earlier builds are kept; choose a new label")
    source = resolve(args.source)
    recipe = recipe_identity(source)                     # before anything is written
    src, work, out = stage / "src", stage / "work", stage / "pyinstaller-dist"
    src.mkdir(parents=True)
    record = {"label": args.label, "mode": args.mode, "artifact_version": VERSION,
              "started": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "recipe_files": recipe}

    # 1. snapshot (packages and entry from the same source)
    record["source"] = snapshot(src, source)
    files, fingerprint = source_identity(src)
    record["source_files"] = [{"path": p, "sha256": h} for p, h in files]
    record["source_fingerprint"] = fingerprint
    record["entry_sha256"] = dict(files)[ENTRY_NAME]

    # 2. refusals
    mods = [(f"{m}.py", sha((src / "machine_sorter" / f"{m}.py").read_bytes())) for m in SORTER_MODULES]
    sorter = sha("".join(f"{n}:{h}\n" for n, h in mods).encode("ascii"))
    record["sorter_fingerprint"] = sorter
    if sorter != SORTER_FROZEN:
        raise Refused(f"refused: the snapshot's sorter fingerprint is {sorter}, not the frozen {SORTER_FROZEN}")
    sys.path.insert(0, str(src))
    from project01_ordered_units import cli as snap_cli          # the snapshot's own trusted digests
    container = src / "project01_ordered_units" / "container"
    got = (sha((container / snap_cli.RULES_FILE).read_bytes()), sha((container / snap_cli.REFERENCE_FILE).read_bytes()))
    record["container"] = {"rules_sha256": got[0], "reference_sha256": got[1]}
    if got != (snap_cli.RULES_SHA256, snap_cli.REFERENCE_SHA256):
        raise Refused("refused: the container files are not the trusted ones")
    pins = pinned_packages(read_source_file(RECIPE_FILES[1], source).decode("utf-8"))
    frozen = subprocess.run([str(BUILD_PY), "-m", "pip", "freeze", "--all", "--disable-pip-version-check"],
                            capture_output=True, text=True, check=True).stdout
    installed = {n.lower(): v for n, v in (line.split("==") for line in frozen.split() if "==" in line)}
    installed.pop("pip", None)
    record["build_env_packages"] = installed
    if installed != pins:
        raise Refused(f"refused: the build environment {installed} is not exactly the pinned {pins}")

    # 3. PyInstaller
    versions = subprocess.run([str(BUILD_PY), "-c", "import sys, PyInstaller; print(sys.version); "
                               "print(PyInstaller.__version__)"], capture_output=True, text=True, check=True)
    py_version, pi_version = versions.stdout.strip().splitlines()
    record["build_python"] = py_version
    record["pyinstaller"] = pi_version
    command = [str(BUILD_PY), "-m", "PyInstaller", "--noconfirm", "--clean", f"--{args.mode}", "--console",
               "--name", NAME, "--distpath", str(out), "--workpath", str(work), "--specpath", str(stage),
               "--paths", str(src),
               "--add-data", f"{container}{os.pathsep}project01_ordered_units/container",
               str(src / ENTRY_NAME)]
    shown = " ".join(c.replace(str(ROOT), "<repo>") for c in command)
    record["command"] = shown
    t0 = time.monotonic()
    proc = subprocess.run(command, cwd=src, capture_output=True, text=True)
    record["build_seconds"] = round(time.monotonic() - t0, 1)
    (stage / "pyinstaller_log.txt").write_text(proc.stdout + proc.stderr, encoding="utf-8")
    record["pyinstaller_exit"] = proc.returncode
    if proc.returncode != 0:
        (stage / "build_record.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
        raise Refused(f"PyInstaller failed (exit {proc.returncode}); see {stage / 'pyinstaller_log.txt'}")

    # 4. staging
    release = stage / "release" / "project01" / f"v{VERSION}"
    folder = release / NAME
    if args.mode == "onedir":
        shutil.copytree(out / NAME, folder)
    else:
        folder.mkdir(parents=True)
        shutil.copyfile(out / f"{NAME}.exe", folder / f"{NAME}.exe")
    build = {"source_commit": record["source"] + f"; source fingerprint {fingerprint}",
             "recipe": shown + "; build_exe.py sha256 " + recipe[0]["sha256_at_source"]
             + "; requirements-build.txt sha256 " + recipe[1]["sha256_at_source"],
             "python_version": f"CPython {py_version}",
             "packaging_tool": f"PyInstaller {pi_version} ({args.mode}); build env requirements-build.txt"}
    manifest = build_artifact_manifest(folder, component="P01", interface_version=VERSION, artifact_version=VERSION,
                                       entry=f"{NAME}.exe", launcher="native", build=build, bundled=BUNDLED)
    (release / "manifest.json").write_bytes(manifest)
    m = parse_artifact_manifest(manifest)
    record["artifact"] = {"files": len(m["files"]), "bytes": sum(f["size"] for f in m["files"]),
                          "manifest_sha256": sha(manifest),
                          "exe_sha256": next(f["sha256"] for f in m["files"] if f["path"] == f"{NAME}.exe"),
                          "release_folder": release.relative_to(ROOT).as_posix()}
    record["platform"] = platform.platform()
    (stage / "build_record.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in record.items() if k != "source_files"}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
