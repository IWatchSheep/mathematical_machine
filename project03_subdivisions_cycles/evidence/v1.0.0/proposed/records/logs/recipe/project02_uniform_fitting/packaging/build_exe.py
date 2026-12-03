"""Build a CANDIDATE PROJECT-02 1.0.0 onedir executable, REUSING PROJECT-01's accepted build procedure.

    python project02_uniform_fitting/packaging/build_exe.py --label <label> [--source worktree|<git revision>]

PROJECT-01's accepted, frozen project01_ordered_units/packaging/build_exe.py is loaded as a separate module
object and given PROJECT-02's names (packages, entry script, recipe files); its accepted functions are reused
unchanged: committed-blob snapshots checked against git object ids (resolve, committed_files, snapshot), the
source identity with the entry included (source_identity), the recipe check (recipe_identity) and the pins
(pinned_packages). PROJECT-01's file is not modified. The build environment and its pins are PROJECT-01's
(build/env-pyinstaller, project01_ordered_units/packaging/requirements-build.txt).

Refusals before building (in addition to PROJECT-01's):
- the snapshot's PROJECT-02 stage-1 core must have the accepted fingerprint 2a92e8f7...;
- its PROJECT-01 files must be byte-identical to PROJECT-01's accepted commit d0cb00c;
- its PROJECT-02 container files must have the trusted digests in the snapshot's cli.py.

Onedir only (accepted for PROJECT-01). Staging: build/stage/<label>/release/project02/v1.0.0/; never dist/.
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

_spec = importlib.util.spec_from_file_location("p02_reuses_p01_build_exe",
                                               ROOT / "project01_ordered_units" / "packaging" / "build_exe.py")
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)                       # PROJECT-01's accepted functions, in their own module object
B.PACKAGES = ("machine_exchange", "machine_runner", "machine_sorter", "project01_ordered_units",
              "project02_uniform_fitting")
B.ENTRY_SOURCE = "project02_uniform_fitting/packaging/exe_entry.py"
B.ENTRY_NAME = "p02_exe_entry.py"
B.RECIPE_FILES = ("project02_uniform_fitting/packaging/build_exe.py",
                  "project01_ordered_units/packaging/build_exe.py",
                  "project01_ordered_units/packaging/requirements-build.txt")

VERSION = "1.0.0"
NAME = f"project02_v{VERSION}"
P01_ACCEPTED_COMMIT = "d0cb00cf7a6aabc2203356dfab418de02f16ecea"
CORE_FILES = ("project02_uniform_fitting/__init__.py", "project02_uniform_fitting/core.py",
              "project02_uniform_fitting/demo.py")
CORE_STAGE1 = "2a92e8f711db5582c6f596a935b8fcb920864ed1fef6973e355caa59767f386f"   # 5 files incl. tests
CORE_STAGE1_FILES = {   # the five protected files (COMPLETION_RECORD §6); the snapshot holds the first three
    "project02_uniform_fitting/__init__.py": "2a3d6bfa5a9c2c6b92fd6c1e5b71fa781904f8888fa9047cdd93b4d42303bdb9",
    "project02_uniform_fitting/core.py": "a190935af608b0c629fc532f1c3e1ee17ee2d6eb15702d556dee1f1835669490",
    "project02_uniform_fitting/demo.py": "c6687ec4c7372f3be082f3a26e01bff5df8eaee5a3b1ceb42200b2d9b218df3b",
}
BUNDLED = (("machine_exchange", "1.0.0"), ("machine_runner", "1.0.0"),
           ("machine_sorter", f"0.7.0 (fingerprint {B.SORTER_FROZEN})"),
           ("project01_ordered_units", "core 1.0.0, CLI 1.1.0 helpers (accepted at d0cb00c)"),
           ("project02_uniform_fitting core", f"stage 1 (fingerprint {CORE_STAGE1})"))


class Refused(SystemExit):
    pass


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
    record = {"label": args.label, "mode": "onedir", "component": "P02", "artifact_version": VERSION,
              "started": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "recipe_files": recipe,
              "reused_procedure": "project01_ordered_units/packaging/build_exe.py (accepted, unmodified)"}

    # 1. snapshot: packages and entry from one source (PROJECT-01's accepted snapshot function)
    record["source"] = B.snapshot(src, source)
    files, fingerprint = B.source_identity(src)
    record["source_files"] = [{"path": p, "sha256": h} for p, h in files]
    record["source_fingerprint"] = fingerprint
    record["entry_sha256"] = dict(files)[B.ENTRY_NAME]
    by_path = dict(files)

    # 2. refusals
    mods = [(f"{m}.py", by_path[f"machine_sorter/{m}.py"]) for m in B.SORTER_MODULES]
    record["sorter_fingerprint"] = B.sha("".join(f"{n}:{h}\n" for n, h in mods).encode("ascii"))
    if record["sorter_fingerprint"] != B.SORTER_FROZEN:
        raise Refused(f"refused: the snapshot's sorter is {record['sorter_fingerprint']}, not the frozen one")
    core = {p: by_path.get(p) for p in CORE_STAGE1_FILES}
    record["p02_core_files"] = core
    if core != CORE_STAGE1_FILES:
        raise Refused("refused: the snapshot's PROJECT-02 stage-1 core is not the accepted one")
    p01 = sorted(p for p in by_path if p.startswith("project01_ordered_units/"))
    p01_diff = [p for p in p01 if B.sha(B.read_source_file(p, P01_ACCEPTED_COMMIT)) != by_path[p]]
    record["p01_files_equal_accepted_commit"] = {"commit": P01_ACCEPTED_COMMIT, "files": len(p01), "differing": p01_diff}
    if p01_diff:
        raise Refused(f"refused: PROJECT-01 files differ from its accepted commit: {p01_diff}")
    sys.path.insert(0, str(src))
    from project02_uniform_fitting import cli as snap_cli
    container = src / "project02_uniform_fitting" / "container"
    got = (B.sha((container / snap_cli.RULES_FILE).read_bytes()), B.sha((container / snap_cli.REFERENCE_FILE).read_bytes()))
    record["container"] = {"rules_sha256": got[0], "reference_sha256": got[1]}
    if got != (snap_cli.RULES_SHA256, snap_cli.REFERENCE_SHA256):
        raise Refused("refused: the PROJECT-02 container files are not the trusted ones")
    pins = B.pinned_packages(B.read_source_file(B.RECIPE_FILES[2], source).decode("utf-8"))
    frozen = subprocess.run([str(B.BUILD_PY), "-m", "pip", "freeze", "--all", "--disable-pip-version-check"],
                            capture_output=True, text=True, check=True).stdout
    installed = {n.lower(): v for n, v in (line.split("==") for line in frozen.split() if "==" in line)}
    installed.pop("pip", None)
    record["build_env_packages"] = installed
    if installed != pins:
        raise Refused(f"refused: the build environment {installed} is not exactly the pinned {pins}")

    # 3. PyInstaller (the accepted onedir command, PROJECT-02's names)
    versions = subprocess.run([str(B.BUILD_PY), "-c", "import sys, PyInstaller; print(sys.version); "
                               "print(PyInstaller.__version__)"], capture_output=True, text=True, check=True)
    record["build_python"], record["pyinstaller"] = versions.stdout.strip().splitlines()
    command = [str(B.BUILD_PY), "-m", "PyInstaller", "--noconfirm", "--clean", "--onedir", "--console",
               "--name", NAME, "--distpath", str(out), "--workpath", str(work), "--specpath", str(stage),
               "--paths", str(src)]
    for name in (snap_cli.RULES_FILE, snap_cli.REFERENCE_FILE):       # only the two documents (candidate 1 copied
        command += ["--add-data", f"{container / name}{os.pathsep}project02_uniform_fitting/container"]   # the folder)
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

    # 4. staging and the artifact manifest
    release = stage / "release" / "project02" / f"v{VERSION}"
    folder = release / NAME
    shutil.copytree(out / NAME, folder)
    build = {"source_commit": record["source"] + f"; source fingerprint {fingerprint}",
             "recipe": shown + "; " + "; ".join(f"{r['path']} sha256 {r['sha256_at_source']}" for r in recipe),
             "python_version": f"CPython {record['build_python']}",
             "packaging_tool": f"PyInstaller {record['pyinstaller']} (onedir); pins "
                               "project01_ordered_units/packaging/requirements-build.txt"}
    manifest = build_artifact_manifest(folder, component="P02", interface_version=VERSION, artifact_version=VERSION,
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
