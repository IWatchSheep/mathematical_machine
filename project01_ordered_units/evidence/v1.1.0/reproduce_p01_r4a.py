"""Reproduce ChatGPT's round-3 finding P01-R4a (backup independence) on the OLD backup tool, and run the
same cases on the corrected one.

    python project01_ordered_units/evidence/v1.1.0/reproduce_p01_r4a.py <round-3 review zip>

The old backup_artifact.py is read from the round-3 archive (SHA-256 82eb2b73...). Each case makes a
genuine backup, then replaces one backed-up item with a link to IDENTICAL bytes outside the backup:
- symlink:  records/build_record.json -> a symbolic link (ChatGPT's experiment; needs the privilege);
- hardlink: records/build_record.json -> a hard link to an identical file;
- junction: records/logs/ -> a Windows junction (a directory symlink elsewhere) to an identical folder.
"""

import hashlib
import importlib.util
import os
import pathlib
import shutil
import sys
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from machine_exchange import sha256_hex  # noqa: E402
from machine_runner import build_artifact_manifest  # noqa: E402

RECORDS = {"source_commit.txt": "0123abcd\n", "build_record.json": '{"source": "commit"}',
           "build_env_packages.csv": "p,v\n", "requirements-build.txt": "pyinstaller==6.22.3\n",
           "verification_results.csv": "suite,passed\n", "container_fingerprints.csv": "rules,cb315d04\n",
           "sorter_fingerprint.csv": "sorter,e24a99c1\n", "logs/run.txt": "OK\n"}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def lab(tmp):
    release = tmp / "dist/project01/v1.1.0"
    folder = release / "project01_v1.1.0"
    (folder / "_internal").mkdir(parents=True)
    (folder / "project01_v1.1.0.exe").write_bytes(b"MZ exe bytes")
    (folder / "_internal/python315.dll").write_bytes(b"library bytes")
    manifest = build_artifact_manifest(folder, component="P01", interface_version="1.1.0", artifact_version="1.1.0",
                                       entry="project01_v1.1.0.exe", launcher="native",
                                       build={"source_commit": "t", "recipe": "t", "python_version": "t",
                                              "packaging_tool": "t"})
    (release / "manifest.json").write_bytes(manifest)
    records = tmp / "records"
    for rel, text in RECORDS.items():
        (records / rel).parent.mkdir(parents=True, exist_ok=True)
        (records / rel).write_text(text, encoding="utf-8")
    outside = tmp / "outside"
    shutil.copytree(records, outside)
    return release, records, outside, sha256_hex(manifest)


def link(kind, target_dir, outside):
    if kind == "symlink":
        p = target_dir / "records/build_record.json"
        p.unlink()
        os.symlink(outside / "build_record.json", p)
    elif kind == "hardlink":
        p = target_dir / "records/build_record.json"
        p.unlink()
        os.link(outside / "build_record.json", p)
    else:
        p = target_dir / "records/logs"
        shutil.rmtree(p)
        if sys.platform == "win32":
            import _winapi
            _winapi.CreateJunction(str(outside / "logs"), str(p))
        else:
            os.symlink(outside / "logs", p, target_is_directory=True)


def main(zip_path):
    print("round-3 archive SHA-256", hashlib.sha256(pathlib.Path(zip_path).read_bytes()).hexdigest())
    rows, failed = [], False
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        old_file = t / "old_backup_artifact.py"
        old_file.write_bytes(zipfile.ZipFile(zip_path).read("project01_ordered_units/packaging/backup_artifact.py"))
        tools = {"old": load(old_file, "old_backup"),
                 "new": load(ROOT / "project01_ordered_units/packaging/backup_artifact.py", "new_backup")}
        for kind in ("symlink", "hardlink", "junction"):
            for version, tool in tools.items():
                tmp = t / f"{kind}-{version}"
                tmp.mkdir()
                release, records, outside, digest = lab(tmp)
                index = tool.build_index(release, records, digest)
                ok, _ = tool.backup(release, records, index, sha256_hex(index), digest, tmp / "dest")
                assert ok
                try:
                    link(kind, tmp / "dest/project01/v1.1.0", outside)
                except OSError as exc:
                    rows.append((kind, version, "SKIPPED", f"cannot create it here: {exc.strerror or exc}"))
                    continue
                ok, report = tool.verify(tmp / "dest", "1.1.0", digest, sha256_hex(index))
                kinds = sorted({f["kind"] for f in report["findings"]})
                rows.append((kind, version, f"verified={ok}", f"findings={kinds}"))
                if (version == "old") != ok:                   # old must pass wrongly, new must fail
                    failed = True
    for r in rows:
        print(*r, sep="  |  ")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
