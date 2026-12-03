"""Build a CANDIDATE PROJECT-07 1.0.0 onedir executable, REUSING PROJECT-01's accepted build procedure.

    python project07_main_terminal_journeys/packaging/build_exe.py --label <label> --source <git revision>

PROJECT-01's accepted, frozen project01_ordered_units/packaging/build_exe.py is loaded as a separate module
object and given PROJECT-07's names. Its accepted functions are reused unchanged. PROJECT-01's file is not
modified. The build environment and its pins are PROJECT-01's (build/env-pyinstaller,
project01_ordered_units/packaging/requirements-build.txt).

The final build uses a git revision, so the snapshot is that commit's stored blobs (git cat-file), not a
line-ending conversion of the working tree.

Refusals before building (in addition to PROJECT-01's):
- the snapshot's sorter must be the frozen one;
- its PROJECT-01 files must be byte-identical to PROJECT-01's accepted commit d0cb00c;
- its PROJECT-02 files must be byte-identical to the published commit 6ce4845, and its PROJECT-02
  stage-1 core and container must have the accepted fingerprints;
- its PROJECT-03 files must be byte-identical to the published commit 7c20667, and its PROJECT-03
  stage-1 core and container must have the accepted fingerprints;
- its PROJECT-04 files must be byte-identical to the published commit 5a633a5, and its PROJECT-04
  stage-1 core and container must have the accepted fingerprints;
- its PROJECT-05 files must be byte-identical to the published commit 87cd127, and its PROJECT-05
  stage-1 core and container must have the accepted fingerprints;
- its PROJECT-06 files must be byte-identical to the published commit acc5478, and its PROJECT-06
  stage-1 core and container must have the accepted fingerprints;
- its PROJECT-07 stage-1 core and container must have the accepted fingerprints in the snapshot's cli.py.

Onedir only. Staging: build/stage/<label>/release/project07/v1.0.0/; never dist/. The interface version
recorded in the manifest is 0.2.0. The artifact version is 1.0.0.
"""

import argparse
import importlib.util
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

_spec = importlib.util.spec_from_file_location(
    "p07_reuses_p01_build_exe",
    ROOT / "project01_ordered_units" / "packaging" / "build_exe.py")
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)
B.PACKAGES = ("machine_exchange", "machine_runner", "machine_sorter", "project01_ordered_units",
              "project02_uniform_fitting", "project03_subdivisions_cycles", "project04_row1_boundaries",
              "project05_trajectories", "project06_divisibility", "project07_main_terminal_journeys")
B.ENTRY_SOURCE = "project07_main_terminal_journeys/packaging/exe_entry.py"
B.ENTRY_NAME = "p07_exe_entry.py"
B.RECIPE_FILES = ("project07_main_terminal_journeys/packaging/build_exe.py",
                  "project06_divisibility/packaging/build_exe.py",
                  "project05_trajectories/packaging/build_exe.py",
                  "project04_row1_boundaries/packaging/build_exe.py",
                  "project03_subdivisions_cycles/packaging/build_exe.py",
                  "project02_uniform_fitting/packaging/build_exe.py",
                  "project01_ordered_units/packaging/build_exe.py",
                  "project01_ordered_units/packaging/requirements-build.txt")

INTERFACE = "0.2.0"
VERSION = "1.0.0"
NAME = f"project07_v{VERSION}"
P01_ACCEPTED_COMMIT = "d0cb00cf7a6aabc2203356dfab418de02f16ecea"
P02_PUBLISHED_COMMIT = "6ce4845ca44002ee6d00d231d13ab3ce54bca9a6"
P03_PUBLISHED_COMMIT = "7c20667b8b69d644f817a9ac45f4b2ea555969ed"
P04_PUBLISHED_COMMIT = "5a633a5786ae18c9514d70ed0fb219e7864545e4"
P05_PUBLISHED_COMMIT = "87cd127ef39a3f21c4e8fa7e083dd1001bc36f82"
P06_PUBLISHED_COMMIT = "acc5478161fa3a494b54a1309809abfa7901840e"
P02_CORE_FILES = {
    "project02_uniform_fitting/__init__.py": "2a3d6bfa5a9c2c6b92fd6c1e5b71fa781904f8888fa9047cdd93b4d42303bdb9",
    "project02_uniform_fitting/core.py": "a190935af608b0c629fc532f1c3e1ee17ee2d6eb15702d556dee1f1835669490",
    "project02_uniform_fitting/demo.py": "c6687ec4c7372f3be082f3a26e01bff5df8eaee5a3b1ceb42200b2d9b218df3b",
}
P02_CONTAINER = ("80aaea1790c83e2e830a5f3533770a6f03085728fbb7d2003828c572e7c535ca",
                 "e3a28d38e742f86ad4899c74763f13a1cdd26348e8152b802c80b083d087ed20")
P03_CORE = "2aa598d0a50d98f7e2a2f6ef61b0ff37590472e842b4499fced850a2412ddc1e"
P03_CORE_FILES = {
    "project03_subdivisions_cycles/__init__.py": "ca937d52902429ef6ee7460f79623bab8569213ae62bad000883ef9e4de98186",
    "project03_subdivisions_cycles/core.py": "2aa598d0a50d98f7e2a2f6ef61b0ff37590472e842b4499fced850a2412ddc1e",
    "project03_subdivisions_cycles/demo.py": "011b8db6bf11f4df1e7d82126ff44b0992cc8a9a3934b420ae3ceead32233444",
}
P03_CONTAINER = ("42bd301b6f189b69d78e557169b47c06d747c12bf252b742c26763bc4a9cf18d",
                 "bc6713492dcb7fff598fe1c85b4bf8a58005b47dd02e9cd38c9d7c5584a8c59a")
P04_CORE = "05738407ab86570d3d279baaa6e1c2b6ab37b46f5c0a9e576183b2d272180392"
P04_CORE_FILES = {
    "project04_row1_boundaries/__init__.py": "63b6f34060a4e047f872b75d03ca36cf6e2b5b80efd780d4439ae57c07164365",
    "project04_row1_boundaries/core.py": "05738407ab86570d3d279baaa6e1c2b6ab37b46f5c0a9e576183b2d272180392",
    "project04_row1_boundaries/demo.py": "fdcdc4b9c69ecc0d473a116538aa2213c74725ec35bd1879657d5947efa4c2ac",
}
P04_CONTAINER = ("31db4d91ae4b7eb40a94139b40265e700e30171c604cd2102df9b27a884207df",
                 "a6b33f9a5a018f2f6315527efe28683feb83ad48bb862b816871e4757a86cd5f")
P05_CORE = "e3b1006e9f8a1a6666992b64d1d59a605af4beffdf634f0e5e5ec451454bb2d7"
P05_CORE_FILES = {
    "project05_trajectories/__init__.py": "fb0f62ad7271db044735d0ac4f7622161ce07f96647e3842c2ec4f04a8a3ecab",
    "project05_trajectories/core.py": "e3b1006e9f8a1a6666992b64d1d59a605af4beffdf634f0e5e5ec451454bb2d7",
    "project05_trajectories/demo.py": "8fae74e2c9b8fa7d1ea3770962629a5dd49f37d4633a314026b41900be855898",
}
P05_CONTAINER = ("01d6422a9cd0d7a6dbec1ae5fe60e408336e7c943aa8fceabf4b25313a257dbf",
                 "202e300ca914a37a5e9283f77d8706405473269ef9bc4c494a2d947ea6a04e68")
P06_CORE = "aebf0d1d4e95f0ff8ad26303334bfef8c95e9acef16c967bd1ebf0d15e84fa2e"
P06_CORE_FILES = {
    "project06_divisibility/__init__.py": "d37f3f2432210f744e2df489c87eb18ad22862318552242c4b92b401ea5b9e43",
    "project06_divisibility/core.py": "aebf0d1d4e95f0ff8ad26303334bfef8c95e9acef16c967bd1ebf0d15e84fa2e",
    "project06_divisibility/demo.py": "40ae171f226fd3522ad41b9843543618ae52e18aeb10fd1f884b4924e58fb209",
}
P06_CONTAINER = ("28fbdd72b3138cc59dc0ae6c7041eafe6442bd2db4902d41070403e1dab8364f",
                 "81b9ac75b8943b08366bbf9f2dd881014311e885a559cdfe27f649b9915ccecf")
CORE_STAGE1 = "71ba9968f25cd06393fd7ecc6d21d758e7eb822bc87bdacaec2d99a9c46cf392"
CORE_STAGE1_FILES = {
    "project07_main_terminal_journeys/__init__.py":
        "1dbef55395f2f7ac7b89bc8470cc2335c2ffb3c556a8923e18a569037136068e",
    "project07_main_terminal_journeys/core.py":
        "71ba9968f25cd06393fd7ecc6d21d758e7eb822bc87bdacaec2d99a9c46cf392",
    "project07_main_terminal_journeys/demo.py":
        "e16e942331a6286ce351cd3074f83ecf494eba3774671b38a7b4bb44cfa0ccee",
}
P07_CONTAINER = ("5fff3f6cf896bffe75235f3b9baa35d96b19fe7e990966415aeebae68747df7b",
                 "c778b5cf345e6307e920dbebdf2229347355d19e53ad4b034f31fac13758a207")
BUNDLED = (("machine_exchange", "1.0.0"), ("machine_runner", "1.0.0"),
           ("machine_sorter", f"0.7.0 (fingerprint {B.SORTER_FROZEN})"),
           ("project01_ordered_units", "core 1.0.0, CLI 1.1.0 helpers (accepted at d0cb00c)"),
           ("project02_uniform_fitting", f"1.0.0 (published {P02_PUBLISHED_COMMIT[:7]})"),
           ("project03_subdivisions_cycles", f"1.0.0 (published {P03_PUBLISHED_COMMIT[:7]})"),
           ("project04_row1_boundaries", f"1.0.0 (published {P04_PUBLISHED_COMMIT[:7]})"),
           ("project05_trajectories", f"1.0.0 (published {P05_PUBLISHED_COMMIT[:7]})"),
           ("project06_divisibility", f"1.0.0 (published {P06_PUBLISHED_COMMIT[:7]})"),
           ("project07_main_terminal_journeys core", f"stage 1 (fingerprint {CORE_STAGE1})"))


class Refused(SystemExit):
    pass


def _equal_commit(by_path, prefix, commit):
    paths = sorted(p for p in by_path if p.startswith(prefix))
    return paths, [p for p in paths if B.sha(B.read_source_file(p, commit)) != by_path[p]]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--source", default="worktree")
    args = ap.parse_args(argv)
    stage = ROOT / "build" / "stage" / args.label
    if stage.exists():
        raise Refused(f"{stage} exists: earlier builds are kept; choose a new label")
    source = B.resolve(args.source)
    recipe = B.recipe_identity(source)
    src, work, out = stage / "src", stage / "work", stage / "pyinstaller-dist"
    src.mkdir(parents=True)
    record = {"label": args.label, "mode": "onedir", "component": "P07", "interface_version": INTERFACE,
              "artifact_version": VERSION, "started": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "recipe_files": recipe,
              "reused_procedure": "project01_ordered_units/packaging/build_exe.py (accepted, unmodified)"}

    record["source"] = B.snapshot(src, source)
    files, fingerprint = B.source_identity(src)
    record["source_files"] = [{"path": p, "sha256": h} for p, h in files]
    record["source_fingerprint"] = fingerprint
    record["entry_sha256"] = dict(files)[B.ENTRY_NAME]
    by_path = dict(files)

    mods = [(f"{m}.py", by_path[f"machine_sorter/{m}.py"]) for m in B.SORTER_MODULES]
    record["sorter_fingerprint"] = B.sha("".join(f"{n}:{h}\n" for n, h in mods).encode("ascii"))
    if record["sorter_fingerprint"] != B.SORTER_FROZEN:
        raise Refused(f"refused: the snapshot's sorter is {record['sorter_fingerprint']}, not the frozen one")
    for label, expected in (
            ("p07_core_files", CORE_STAGE1_FILES),
            ("p06_core_files", P06_CORE_FILES),
            ("p05_core_files", P05_CORE_FILES),
            ("p04_core_files", P04_CORE_FILES),
            ("p03_core_files", P03_CORE_FILES),
            ("p02_core_files", P02_CORE_FILES)):
        got = {p: by_path.get(p) for p in expected}
        record[label] = got
        if got != expected:
            raise Refused(f"refused: the snapshot's {label} are not the accepted ones")
    for prefix, commit, key in (
            ("project01_ordered_units/", P01_ACCEPTED_COMMIT, "p01"),
            ("project02_uniform_fitting/", P02_PUBLISHED_COMMIT, "p02"),
            ("project03_subdivisions_cycles/", P03_PUBLISHED_COMMIT, "p03"),
            ("project04_row1_boundaries/", P04_PUBLISHED_COMMIT, "p04"),
            ("project05_trajectories/", P05_PUBLISHED_COMMIT, "p05"),
            ("project06_divisibility/", P06_PUBLISHED_COMMIT, "p06")):
        paths, diff = _equal_commit(by_path, prefix, commit)
        record[f"{key}_files_equal_accepted_commit"] = {"commit": commit, "files": len(paths), "differing": diff}
        if diff:
            raise Refused(f"refused: {prefix[:-1]} files differ from {commit}: {diff}")
    sys.path.insert(0, str(src))
    from project02_uniform_fitting import cli as p02_cli
    from project03_subdivisions_cycles import cli as p03_cli
    from project04_row1_boundaries import cli as p04_cli
    from project05_trajectories import cli as p05_cli
    from project06_divisibility import cli as p06_cli
    from project07_main_terminal_journeys import cli as snap_cli
    p02_container = src / "project02_uniform_fitting" / "container"
    p02_got = (B.sha((p02_container / p02_cli.RULES_FILE).read_bytes()),
               B.sha((p02_container / p02_cli.REFERENCE_FILE).read_bytes()))
    record["p02_container"] = {"rules_sha256": p02_got[0], "reference_sha256": p02_got[1]}
    if p02_got != P02_CONTAINER or p02_got != (p02_cli.RULES_SHA256, p02_cli.REFERENCE_SHA256):
        raise Refused("refused: the PROJECT-02 container files are not the accepted ones")
    p03_container = src / "project03_subdivisions_cycles" / "container"
    p03_got = (B.sha((p03_container / p03_cli.RULES_FILE).read_bytes()),
               B.sha((p03_container / p03_cli.REFERENCE_FILE).read_bytes()))
    record["p03_container"] = {"rules_sha256": p03_got[0], "reference_sha256": p03_got[1]}
    if p03_got != P03_CONTAINER or p03_got != (p03_cli.RULES_SHA256, p03_cli.REFERENCE_SHA256) or p03_cli.CORE_SHA256 != P03_CORE:
        raise Refused("refused: the PROJECT-03 container files are not the accepted ones")
    p04_container = src / "project04_row1_boundaries" / "container"
    p04_got = (B.sha((p04_container / p04_cli.RULES_FILE).read_bytes()),
               B.sha((p04_container / p04_cli.REFERENCE_FILE).read_bytes()))
    record["p04_container"] = {"rules_sha256": p04_got[0], "reference_sha256": p04_got[1]}
    if p04_got != P04_CONTAINER or p04_got != (p04_cli.RULES_SHA256, p04_cli.REFERENCE_SHA256) or p04_cli.CORE_SHA256 != P04_CORE:
        raise Refused("refused: the PROJECT-04 container files are not the accepted ones")
    p05_container = src / "project05_trajectories" / "container"
    p05_got = (B.sha((p05_container / p05_cli.RULES_FILE).read_bytes()),
               B.sha((p05_container / p05_cli.REFERENCE_FILE).read_bytes()))
    record["p05_container"] = {"rules_sha256": p05_got[0], "reference_sha256": p05_got[1]}
    if p05_got != P05_CONTAINER or p05_got != (p05_cli.RULES_SHA256, p05_cli.REFERENCE_SHA256) or p05_cli.CORE_SHA256 != P05_CORE:
        raise Refused("refused: the PROJECT-05 container files are not the accepted ones")
    p06_container = src / "project06_divisibility" / "container"
    p06_got = (B.sha((p06_container / p06_cli.RULES_FILE).read_bytes()),
               B.sha((p06_container / p06_cli.REFERENCE_FILE).read_bytes()))
    record["p06_container"] = {"rules_sha256": p06_got[0], "reference_sha256": p06_got[1]}
    if p06_got != P06_CONTAINER or p06_got != (p06_cli.RULES_SHA256, p06_cli.REFERENCE_SHA256) or p06_cli.CORE_SHA256 != P06_CORE:
        raise Refused("refused: the PROJECT-06 container files are not the accepted ones")
    container = src / "project07_main_terminal_journeys" / "container"
    got = (B.sha((container / snap_cli.RULES_FILE).read_bytes()),
           B.sha((container / snap_cli.REFERENCE_FILE).read_bytes()))
    record["container"] = {"rules_sha256": got[0], "reference_sha256": got[1]}
    if got != P07_CONTAINER or got != (snap_cli.RULES_SHA256, snap_cli.REFERENCE_SHA256) or snap_cli.CORE_SHA256 != CORE_STAGE1:
        raise Refused("refused: the PROJECT-07 container files are not the accepted ones")
    pins = B.pinned_packages(B.read_source_file(B.RECIPE_FILES[-1], source).decode("utf-8"))
    frozen = subprocess.run([str(B.BUILD_PY), "-m", "pip", "freeze", "--all", "--disable-pip-version-check"],
                            capture_output=True, text=True, check=True).stdout
    installed = {n.lower(): v for n, v in (line.split("==") for line in frozen.split() if "==" in line)}
    installed.pop("pip", None)
    record["build_env_packages"] = installed
    if installed != pins:
        raise Refused(f"refused: the build environment {installed} is not exactly the pinned {pins}")

    versions = subprocess.run([str(B.BUILD_PY), "-c", "import sys, PyInstaller; print(sys.version); "
                               "print(PyInstaller.__version__)"], capture_output=True, text=True, check=True)
    record["build_python"], record["pyinstaller"] = versions.stdout.strip().splitlines()
    command = [str(B.BUILD_PY), "-m", "PyInstaller", "--noconfirm", "--clean", "--onedir", "--console",
               "--name", NAME, "--distpath", str(out), "--workpath", str(work), "--specpath", str(stage),
               "--paths", str(src)]
    for name in (snap_cli.RULES_FILE, snap_cli.REFERENCE_FILE):
        command += ["--add-data", f"{container / name}{os.pathsep}project07_main_terminal_journeys/container"]
    command.append(str(src / B.ENTRY_NAME))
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

    release = stage / "release" / "project07" / f"v{VERSION}"
    folder = release / NAME
    shutil.copytree(out / NAME, folder)
    build = {"source_commit": record["source"] + f"; source fingerprint {fingerprint}",
             "recipe": shown + "; " + "; ".join(f"{r['path']} sha256 {r['sha256_at_source']}" for r in recipe),
             "python_version": f"CPython {record['build_python']}",
             "packaging_tool": f"PyInstaller {record['pyinstaller']} (onedir); pins "
                               "project01_ordered_units/packaging/requirements-build.txt"}
    manifest = build_artifact_manifest(folder, component="P07", interface_version=INTERFACE, artifact_version=VERSION,
                                       entry=f"{NAME}.exe", launcher="native", build=build, bundled=BUNDLED)
    (release / "manifest.json").write_bytes(manifest)
    m = parse_artifact_manifest(manifest)
    record["artifact"] = {"files": len(m["files"]), "bytes": sum(f["size"] for f in m["files"]),
                          "manifest_sha256": B.sha(manifest),
                          "exe_sha256": next(f["sha256"] for f in m["files"] if f["path"] == f"{NAME}.exe"),
                          "release_folder": release.relative_to(ROOT).as_posix()}
    record["platform"] = platform.platform()
    (stage / "build_record.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in record.items() if k != "source_files"}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
