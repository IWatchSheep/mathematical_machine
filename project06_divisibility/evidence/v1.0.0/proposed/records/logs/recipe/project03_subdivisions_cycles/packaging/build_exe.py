"""Build a CANDIDATE PROJECT-03 1.0.0 onedir executable, REUSING PROJECT-01's accepted build procedure.

    python project03_subdivisions_cycles/packaging/build_exe.py --label <label> [--source worktree|<git revision>]

PROJECT-01's accepted, frozen project01_ordered_units/packaging/build_exe.py is loaded as a separate module
object and given PROJECT-03's names. Its accepted functions are reused unchanged. PROJECT-01's file is not
modified. The build environment and its pins are PROJECT-01's (build/env-pyinstaller,
project01_ordered_units/packaging/requirements-build.txt).

The final build uses a git revision, so the snapshot is that commit's stored blobs (git cat-file), not a
line-ending conversion of the working tree.

Refusals before building (in addition to PROJECT-01's):
- the snapshot's sorter must be the frozen one;
- its PROJECT-01 files must be byte-identical to PROJECT-01's accepted commit d0cb00c;
- its PROJECT-02 files must be byte-identical to the published commit 6ce4845, and its PROJECT-02
  stage-1 core and container must have the accepted fingerprints;
- its PROJECT-03 stage-1 core and container must have the accepted fingerprints in the snapshot's cli.py.

Onedir only. Staging: build/stage/<label>/release/project03/v1.0.0/; never dist/. The interface version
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

_spec = importlib.util.spec_from_file_location("p03_reuses_p01_build_exe",
                                               ROOT / "project01_ordered_units" / "packaging" / "build_exe.py")
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)
B.PACKAGES = ("machine_exchange", "machine_runner", "machine_sorter", "project01_ordered_units",
              "project02_uniform_fitting", "project03_subdivisions_cycles")
B.ENTRY_SOURCE = "project03_subdivisions_cycles/packaging/exe_entry.py"
B.ENTRY_NAME = "p03_exe_entry.py"
B.RECIPE_FILES = ("project03_subdivisions_cycles/packaging/build_exe.py",
                  "project02_uniform_fitting/packaging/build_exe.py",
                  "project01_ordered_units/packaging/build_exe.py",
                  "project01_ordered_units/packaging/requirements-build.txt")

INTERFACE = "0.2.0"
VERSION = "1.0.0"
NAME = f"project03_v{VERSION}"
P01_ACCEPTED_COMMIT = "d0cb00cf7a6aabc2203356dfab418de02f16ecea"
P02_PUBLISHED_COMMIT = "6ce4845ca44002ee6d00d231d13ab3ce54bca9a6"
P02_CORE_FILES = {
    "project02_uniform_fitting/__init__.py": "2a3d6bfa5a9c2c6b92fd6c1e5b71fa781904f8888fa9047cdd93b4d42303bdb9",
    "project02_uniform_fitting/core.py": "a190935af608b0c629fc532f1c3e1ee17ee2d6eb15702d556dee1f1835669490",
    "project02_uniform_fitting/demo.py": "c6687ec4c7372f3be082f3a26e01bff5df8eaee5a3b1ceb42200b2d9b218df3b",
}
P02_CONTAINER = ("80aaea1790c83e2e830a5f3533770a6f03085728fbb7d2003828c572e7c535ca",
                 "e3a28d38e742f86ad4899c74763f13a1cdd26348e8152b802c80b083d087ed20")
CORE_STAGE1 = "2aa598d0a50d98f7e2a2f6ef61b0ff37590472e842b4499fced850a2412ddc1e"
CORE_STAGE1_FILES = {
    "project03_subdivisions_cycles/__init__.py": "ca937d52902429ef6ee7460f79623bab8569213ae62bad000883ef9e4de98186",
    "project03_subdivisions_cycles/core.py": "2aa598d0a50d98f7e2a2f6ef61b0ff37590472e842b4499fced850a2412ddc1e",
    "project03_subdivisions_cycles/demo.py": "011b8db6bf11f4df1e7d82126ff44b0992cc8a9a3934b420ae3ceead32233444",
}
BUNDLED = (("machine_exchange", "1.0.0"), ("machine_runner", "1.0.0"),
           ("machine_sorter", f"0.7.0 (fingerprint {B.SORTER_FROZEN})"),
           ("project01_ordered_units", "core 1.0.0, CLI 1.1.0 helpers (accepted at d0cb00c)"),
           ("project02_uniform_fitting", f"1.0.0 (published {P02_PUBLISHED_COMMIT[:7]})"),
           ("project03_subdivisions_cycles core", f"stage 1 (fingerprint {CORE_STAGE1})"))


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
    record = {"label": args.label, "mode": "onedir", "component": "P03", "interface_version": INTERFACE,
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
    core = {p: by_path.get(p) for p in CORE_STAGE1_FILES}
    record["p03_core_files"] = core
    if core != CORE_STAGE1_FILES:
        raise Refused("refused: the snapshot's PROJECT-03 stage-1 core is not the accepted one")
    p02_core = {p: by_path.get(p) for p in P02_CORE_FILES}
    record["p02_core_files"] = p02_core
    if p02_core != P02_CORE_FILES:
        raise Refused("refused: the snapshot's PROJECT-02 stage-1 core is not the accepted one")
    p01 = sorted(p for p in by_path if p.startswith("project01_ordered_units/"))
    p01_diff = [p for p in p01 if B.sha(B.read_source_file(p, P01_ACCEPTED_COMMIT)) != by_path[p]]
    record["p01_files_equal_accepted_commit"] = {"commit": P01_ACCEPTED_COMMIT, "files": len(p01), "differing": p01_diff}
    if p01_diff:
        raise Refused(f"refused: PROJECT-01 files differ from its accepted commit: {p01_diff}")
    p02 = sorted(p for p in by_path if p.startswith("project02_uniform_fitting/"))
    p02_diff = [p for p in p02 if B.sha(B.read_source_file(p, P02_PUBLISHED_COMMIT)) != by_path[p]]
    record["p02_files_equal_published_commit"] = {"commit": P02_PUBLISHED_COMMIT, "files": len(p02), "differing": p02_diff}
    if p02_diff:
        raise Refused(f"refused: PROJECT-02 files differ from its published commit: {p02_diff}")
    sys.path.insert(0, str(src))
    from project02_uniform_fitting import cli as p02_cli
    from project03_subdivisions_cycles import cli as snap_cli
    p02_container = src / "project02_uniform_fitting" / "container"
    p02_got = (B.sha((p02_container / p02_cli.RULES_FILE).read_bytes()),
               B.sha((p02_container / p02_cli.REFERENCE_FILE).read_bytes()))
    record["p02_container"] = {"rules_sha256": p02_got[0], "reference_sha256": p02_got[1]}
    if p02_got != P02_CONTAINER or p02_got != (p02_cli.RULES_SHA256, p02_cli.REFERENCE_SHA256):
        raise Refused("refused: the PROJECT-02 container files are not the accepted ones")
    container = src / "project03_subdivisions_cycles" / "container"
    got = (B.sha((container / snap_cli.RULES_FILE).read_bytes()),
           B.sha((container / snap_cli.REFERENCE_FILE).read_bytes()))
    record["container"] = {"rules_sha256": got[0], "reference_sha256": got[1]}
    if got != (snap_cli.RULES_SHA256, snap_cli.REFERENCE_SHA256) or snap_cli.CORE_SHA256 != CORE_STAGE1:
        raise Refused("refused: the PROJECT-03 container files are not the accepted ones")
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
        command += ["--add-data", f"{container / name}{os.pathsep}project03_subdivisions_cycles/container"]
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

    release = stage / "release" / "project03" / f"v{VERSION}"
    folder = release / NAME
    shutil.copytree(out / NAME, folder)
    build = {"source_commit": record["source"] + f"; source fingerprint {fingerprint}",
             "recipe": shown + "; " + "; ".join(f"{r['path']} sha256 {r['sha256_at_source']}" for r in recipe),
             "python_version": f"CPython {record['build_python']}",
             "packaging_tool": f"PyInstaller {record['pyinstaller']} (onedir); pins "
                               "project01_ordered_units/packaging/requirements-build.txt"}
    manifest = build_artifact_manifest(folder, component="P03", interface_version=INTERFACE, artifact_version=VERSION,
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
