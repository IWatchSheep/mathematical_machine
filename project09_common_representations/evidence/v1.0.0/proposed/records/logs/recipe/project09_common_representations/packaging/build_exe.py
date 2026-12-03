"""Build a CANDIDATE PROJECT-09 1.0.0 onedir executable, REUSING PROJECT-01's accepted build procedure.

    python project09_common_representations/packaging/build_exe.py --label <label> --source <git revision>

PROJECT-01's accepted, frozen project01_ordered_units/packaging/build_exe.py is loaded as a separate module
object and given PROJECT-09's names. Its accepted functions are reused unchanged. PROJECT-01's file is not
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
- its PROJECT-07 files must be byte-identical to the published commit aac9345, and its PROJECT-07
  stage-1 core and container must have the accepted fingerprints;
- its PROJECT-08 files must be byte-identical to the published commit be12bf0, and its PROJECT-08
  stage-1 core and container must have the accepted fingerprints;
- its PROJECT-09 stage-1 core and container must have the accepted fingerprints in the snapshot's cli.py.

Onedir only. Staging: build/stage/<label>/release/project09/v1.0.0/; never dist/. The interface version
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
    "p09_reuses_p01_build_exe",
    ROOT / "project01_ordered_units" / "packaging" / "build_exe.py")
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)
B.PACKAGES = ("machine_exchange", "machine_runner", "machine_sorter", "project01_ordered_units",
              "project02_uniform_fitting", "project03_subdivisions_cycles", "project04_row1_boundaries",
              "project05_trajectories", "project06_divisibility", "project07_main_terminal_journeys",
              "project08_outcomes_logic", "project09_common_representations")
B.ENTRY_SOURCE = "project09_common_representations/packaging/exe_entry.py"
B.ENTRY_NAME = "p09_exe_entry.py"
B.RECIPE_FILES = ("project09_common_representations/packaging/build_exe.py",
                  "project08_outcomes_logic/packaging/build_exe.py",
                  "project07_main_terminal_journeys/packaging/build_exe.py",
                  "project06_divisibility/packaging/build_exe.py",
                  "project05_trajectories/packaging/build_exe.py",
                  "project04_row1_boundaries/packaging/build_exe.py",
                  "project03_subdivisions_cycles/packaging/build_exe.py",
                  "project02_uniform_fitting/packaging/build_exe.py",
                  "project01_ordered_units/packaging/build_exe.py",
                  "project01_ordered_units/packaging/requirements-build.txt")

INTERFACE = "0.2.0"
VERSION = "1.0.0"
NAME = f"project09_v{VERSION}"
P01_ACCEPTED_COMMIT = "d0cb00cf7a6aabc2203356dfab418de02f16ecea"
P02_PUBLISHED_COMMIT = "6ce4845ca44002ee6d00d231d13ab3ce54bca9a6"
P03_PUBLISHED_COMMIT = "7c20667b8b69d644f817a9ac45f4b2ea555969ed"
P04_PUBLISHED_COMMIT = "5a633a5786ae18c9514d70ed0fb219e7864545e4"
P05_PUBLISHED_COMMIT = "87cd127ef39a3f21c4e8fa7e083dd1001bc36f82"
P06_PUBLISHED_COMMIT = "acc5478161fa3a494b54a1309809abfa7901840e"
P07_PUBLISHED_COMMIT = "aac93453424aef64c8cd1dad696f66c8f17c8704"
P08_PUBLISHED_COMMIT = "be12bf09032008a6127a2a2e80e3bbc44408318d"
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
P07_CORE = "71ba9968f25cd06393fd7ecc6d21d758e7eb822bc87bdacaec2d99a9c46cf392"
P07_CORE_FILES = {
    "project07_main_terminal_journeys/__init__.py":
        "1dbef55395f2f7ac7b89bc8470cc2335c2ffb3c556a8923e18a569037136068e",
    "project07_main_terminal_journeys/core.py":
        "71ba9968f25cd06393fd7ecc6d21d758e7eb822bc87bdacaec2d99a9c46cf392",
    "project07_main_terminal_journeys/demo.py":
        "e16e942331a6286ce351cd3074f83ecf494eba3774671b38a7b4bb44cfa0ccee",
}
P07_CONTAINER = ("5fff3f6cf896bffe75235f3b9baa35d96b19fe7e990966415aeebae68747df7b",
                 "c778b5cf345e6307e920dbebdf2229347355d19e53ad4b034f31fac13758a207")
P08_CORE = "7ec78e148ba5376374fc0260609d3f8a7b728ae56a038a233df9cc83a46c6a77"
P08_CORE_FILES = {
    "project08_outcomes_logic/__init__.py":
        "359f027e7f439b8e57881b86a9823201192a0a50ee5177ace876db13e772a5d3",
    "project08_outcomes_logic/core.py":
        "7ec78e148ba5376374fc0260609d3f8a7b728ae56a038a233df9cc83a46c6a77",
    "project08_outcomes_logic/demo.py":
        "636f9067c3e6cad04e6b82f44137c7436d5980b552b0b077111c377983957a4f",
}
P08_CONTAINER = ("4741fd612cbb4aa679771e95ed727d5e15f92f6e48a717954b4e9deeedf900ea",
                 "acede71cfe64e903e823a9d01aa3b797c63f1808f6aff4e0681b08c6de7832b8")
CORE_STAGE1 = "15475a8c08dc0762bb2720a03c82ddd6ad94a8755b6d0000ba6fdc5f4e78072d"
CORE_STAGE1_FILES = {
    "project09_common_representations/__init__.py":
        "108c6cce815cd99e5a0698cf5d9eace1dff6c4f9bf24cbdd30020f4a05ad2846",
    "project09_common_representations/core.py":
        "15475a8c08dc0762bb2720a03c82ddd6ad94a8755b6d0000ba6fdc5f4e78072d",
    "project09_common_representations/demo.py":
        "303da4782961d3ea68232ff5a847a99e616601850de4f430846705d75d7b1ee0",
}
P09_CONTAINER = ("81e42d24fd193e732d090254a3cd5033e3b9ddfb8a173da9bf0413ba42467837",
                 "2a8b8dec2a897fc1edc4d1a8334efbb6d674d08ebe7ccfa34d6143cad1c64bdb")
BUNDLED = (("machine_exchange", "1.0.0"), ("machine_runner", "1.0.0"),
           ("machine_sorter", f"0.7.0 (fingerprint {B.SORTER_FROZEN})"),
           ("project01_ordered_units", "core 1.0.0, CLI 1.1.0 helpers (accepted at d0cb00c)"),
           ("project02_uniform_fitting", f"1.0.0 (published {P02_PUBLISHED_COMMIT[:7]})"),
           ("project03_subdivisions_cycles", f"1.0.0 (published {P03_PUBLISHED_COMMIT[:7]})"),
           ("project04_row1_boundaries", f"1.0.0 (published {P04_PUBLISHED_COMMIT[:7]})"),
           ("project05_trajectories", f"1.0.0 (published {P05_PUBLISHED_COMMIT[:7]})"),
           ("project06_divisibility", f"1.0.0 (published {P06_PUBLISHED_COMMIT[:7]})"),
           ("project07_main_terminal_journeys", f"1.0.0 (published {P07_PUBLISHED_COMMIT[:7]})"),
           ("project08_outcomes_logic", f"1.0.0 (published {P08_PUBLISHED_COMMIT[:7]})"),
           ("project09_common_representations core", f"stage 1 (fingerprint {CORE_STAGE1})"))


class Refused(SystemExit):
    pass


def _equal_commit(by_path, prefix, commit):
    paths = sorted(p for p in by_path if p.startswith(prefix))
    return paths, [p for p in paths if B.sha(B.read_source_file(p, commit)) != by_path[p]]


def _container(src, package, cli, expected, core=None):
    folder = src / package / "container"
    got = (B.sha((folder / cli.RULES_FILE).read_bytes()), B.sha((folder / cli.REFERENCE_FILE).read_bytes()))
    record = {"rules_sha256": got[0], "reference_sha256": got[1]}
    if got != expected or got != (cli.RULES_SHA256, cli.REFERENCE_SHA256):
        raise Refused(f"refused: the {package} container files are not the accepted ones")
    if core is not None and cli.CORE_SHA256 != core:
        raise Refused(f"refused: the {package} container files are not the accepted ones")
    return record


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
    record = {"label": args.label, "mode": "onedir", "component": "P09", "interface_version": INTERFACE,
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
            ("p09_core_files", CORE_STAGE1_FILES),
            ("p08_core_files", P08_CORE_FILES),
            ("p07_core_files", P07_CORE_FILES),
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
            ("project06_divisibility/", P06_PUBLISHED_COMMIT, "p06"),
            ("project07_main_terminal_journeys/", P07_PUBLISHED_COMMIT, "p07"),
            ("project08_outcomes_logic/", P08_PUBLISHED_COMMIT, "p08")):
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
    from project07_main_terminal_journeys import cli as p07_cli
    from project08_outcomes_logic import cli as p08_cli
    from project09_common_representations import cli as snap_cli
    record["p02_container"] = _container(src, "project02_uniform_fitting", p02_cli, P02_CONTAINER)
    record["p03_container"] = _container(src, "project03_subdivisions_cycles", p03_cli, P03_CONTAINER, P03_CORE)
    record["p04_container"] = _container(src, "project04_row1_boundaries", p04_cli, P04_CONTAINER, P04_CORE)
    record["p05_container"] = _container(src, "project05_trajectories", p05_cli, P05_CONTAINER, P05_CORE)
    record["p06_container"] = _container(src, "project06_divisibility", p06_cli, P06_CONTAINER, P06_CORE)
    record["p07_container"] = _container(src, "project07_main_terminal_journeys", p07_cli, P07_CONTAINER, P07_CORE)
    record["p08_container"] = _container(src, "project08_outcomes_logic", p08_cli, P08_CONTAINER, P08_CORE)
    record["container"] = _container(src, "project09_common_representations", snap_cli, P09_CONTAINER, CORE_STAGE1)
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
    container = src / "project09_common_representations" / "container"
    for name in (snap_cli.RULES_FILE, snap_cli.REFERENCE_FILE):
        command += ["--add-data", f"{container / name}{os.pathsep}project09_common_representations/container"]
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

    release = stage / "release" / "project09" / f"v{VERSION}"
    folder = release / NAME
    shutil.copytree(out / NAME, folder)
    build = {"source_commit": record["source"] + f"; source fingerprint {fingerprint}",
             "recipe": shown + "; " + "; ".join(f"{r['path']} sha256 {r['sha256_at_source']}" for r in recipe),
             "python_version": f"CPython {record['build_python']}",
             "packaging_tool": f"PyInstaller {record['pyinstaller']} (onedir); pins "
                               "project01_ordered_units/packaging/requirements-build.txt"}
    manifest = build_artifact_manifest(folder, component="P09", interface_version=INTERFACE, artifact_version=VERSION,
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
