"""Reproduce ChatGPT's round-2 finding P01-R4 on the OLD backup tool, then run the same two experiments
on the corrected one.

    python project01_ordered_units/evidence/v1.1.0/reproduce_p01_r4.py <round-2 review zip>

The old backup_artifact.py is read from the round-2 review archive (SHA-256 799b370d...), never from
the working tree. Each experiment builds its own constructed artifact in a new temporary folder.
"""

import hashlib
import importlib.util
import json
import pathlib
import sys
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from machine_exchange import dumps_canonical, sha256_hex  # noqa: E402
from machine_runner import build_artifact_manifest  # noqa: E402

RECORDS = {"source_commit.txt": "0123abcd\n", "build_record.json": '{"source": "commit"}',
           "build_env_packages.csv": "p,v\n", "requirements-build.txt": "pyinstaller==6.22.3\n",
           "verification_results.csv": "suite,passed\n", "container_fingerprints.csv": "rules,cb315d04\n",
           "sorter_fingerprint.csv": "sorter,e24a99c1\n"}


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
    records.mkdir()
    for rel, text in RECORDS.items():
        (records / rel).write_text(text, encoding="utf-8")
    return release, records, sha256_hex(manifest)


def main(zip_path):
    data = pathlib.Path(zip_path).read_bytes()
    print("round-2 archive SHA-256", hashlib.sha256(data).hexdigest())
    rows = []
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        old_file = t / "old_backup_artifact.py"
        old_file.write_bytes(zipfile.ZipFile(zip_path).read("project01_ordered_units/packaging/backup_artifact.py"))
        old = load(old_file, "old_backup")
        new = load(ROOT / "project01_ordered_units/packaging/backup_artifact.py", "new_backup")

        # Experiment A (old): empty records folder
        a = t / "oldA"; a.mkdir()
        release, records, digest = lab(a)
        for p in records.iterdir():
            p.unlink()
        ok, report = old.backup(release, records, a / "dest", digest)
        rows.append(("A", "old", f"verified={ok}", f"findings={report['findings']}"))
        # Experiment A (new)
        a = t / "newA"; a.mkdir()
        release, records, digest = lab(a)
        index = new.build_index(release, records, digest)
        for p in records.iterdir():
            p.unlink()
        try:
            new.build_index(release, records, digest)
            rows.append(("A", "new", "index built", "UNEXPECTED"))
        except new.BackupRefused as exc:
            rows.append(("A", "new", "index refused", str(exc)[:90]))
        try:
            new.backup(release, records, index, sha256_hex(index), digest, a / "dest")
            rows.append(("A", "new", "backup made", "UNEXPECTED"))
        except new.BackupRefused as exc:
            rows.append(("A", "new", "backup refused", str(exc)[:90]))

        # Experiment B (old): delete a record and remove it from the backup's own index
        b = t / "oldB"; b.mkdir()
        release, records, digest = lab(b)
        old.backup(release, records, b / "dest", digest)
        target = b / "dest/project01/v1.1.0"
        (target / "records/build_record.json").unlink()
        idx = json.loads((target / "records_index.json").read_text(encoding="utf-8"))
        idx.pop("build_record.json")
        (target / "records_index.json").write_text(json.dumps(idx, indent=1, sort_keys=True), encoding="utf-8")
        ok, report = old.verify(b / "dest", "1.1.0", digest)
        rows.append(("B", "old", f"verified={ok}", f"findings={report['findings']}"))
        # Experiment B (new)
        b = t / "newB"; b.mkdir()
        release, records, digest = lab(b)
        index = new.build_index(release, records, digest)
        new.backup(release, records, index, sha256_hex(index), digest, b / "dest")
        target = b / "dest/project01/v1.1.0"
        (target / "records/build_record.json").unlink()
        idx = json.loads((target / "records_index.json").read_bytes())
        idx["records"] = [e for e in idx["records"] if e["path"] != "build_record.json"]
        (target / "records_index.json").write_bytes(dumps_canonical(idx))
        ok, report = new.verify(b / "dest", "1.1.0", digest, sha256_hex(index))
        rows.append(("B", "new", f"verified={ok}", f"findings={[f['kind'] for f in report['findings']]}"))
    for r in rows:
        print(*r, sep="  |  ")
    expected = [("A", "old", "verified=True"), ("A", "new", "index refused"), ("A", "new", "backup refused"),
                ("B", "old", "verified=True"), ("B", "new", "verified=False")]
    return 0 if [r[:3] for r in rows] == expected else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
