"""Preserve the runtime investigation beside a PROJECT-02 backup.

    python project02_uniform_fitting/evidence/v1.0.0/final/preserve_supplemental.py <backup root>

This does not call or modify the frozen backup tool. It writes a sibling folder,
project02/v1.0.0-runtime-investigation/, and checks that copy against the supplemental
index. A backup must be an independent copy: symbolic links, Windows junctions, other
reparse points and hard links are refused on their original paths, before those paths
are resolved or read. The backup root is given on the command line and is not written
into the report.
"""

import hashlib
import json
import os
import pathlib
import shutil
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EVIDENCE = HERE.parent
SOURCE = EVIDENCE / "runtime_investigation"
INDEX_PATH = EVIDENCE / "runtime_investigation_index.json"
INDEX_SHA = "a54e9f4217ff596e92a6813e5766dc6a290620a49e6b10e83c639b88fec80d92"
EXE_SHA = "fa9799fab0038078d956b339a003b61ec7e480b39422e6c47b758ca681ba1010"
MANIFEST_SHA = "52ee92bad2c9fb9de5f4661db65ff9344632713fb53a0b09cf0af8424969b9e4"
RECORDS_SHA = "e1da95da7bfcfdf86c5696be3ed6f7e2a6f029beb7f72da0bf260bcbbebb5992"
FOLDER = "v1.0.0-runtime-investigation"
INDEX_NAME = INDEX_PATH.name


def sha(data):
    return hashlib.sha256(data).hexdigest()


def _links():
    from machine_runner import find_link, is_link_like
    return find_link, is_link_like


def _accepted_entries():
    """The file list of the accepted supplemental index, read from its own path."""
    data = INDEX_PATH.read_bytes()
    if sha(data) != INDEX_SHA:
        return []
    return json.loads(data).get("files", [])


def _index_findings(index_file):
    """(findings, entries or None). A link is not opened. entries is None when the file is not the accepted index."""
    _, is_link_like = _links()
    if is_link_like(index_file):
        return [{"kind": "linked-path", "path": index_file.name}], None
    try:
        st = os.lstat(index_file)
    except FileNotFoundError:
        return [{"kind": "supplemental-index-missing", "path": index_file.name}], None
    rows = []
    if st.st_nlink > 1:
        rows.append({"kind": "supplemental-index-shared", "path": index_file.name})
    data = index_file.read_bytes()
    if sha(data) != INDEX_SHA:
        rows.append({"kind": "supplemental-index-mismatch", "path": index_file.name})
        return rows, None
    index = json.loads(data)
    expected = (index.get("format"), index.get("component"), index.get("artifact_version"),
                index.get("executable_sha256"), index.get("manifest_sha256"), index.get("records_index_sha256"))
    if expected != ("project02.runtime-investigation-index/1.0.0", "P02", "1.0.0", EXE_SHA, MANIFEST_SHA, RECORDS_SHA):
        rows.append({"kind": "supplemental-index-identity", "path": index_file.name})
        return rows, None
    return rows, index.get("files", [])


def _folder_findings(folder, entries):
    """Findings for one investigation folder. Linked directories are not descended into."""
    _, is_link_like = _links()
    rows, present = [], {}
    if is_link_like(folder):
        return [{"kind": "linked-path", "path": folder.name}]
    if folder.is_dir():
        for dirpath, dirnames, filenames in os.walk(folder, followlinks=False):
            here = pathlib.Path(dirpath)
            for name in sorted(dirnames):
                path = here / name
                if is_link_like(path):
                    rows.append({"kind": "investigation-link", "path": path.relative_to(folder).as_posix()})
                    dirnames.remove(name)
            for name in sorted(filenames):
                path = here / name
                rel = path.relative_to(folder).as_posix()
                if is_link_like(path):
                    rows.append({"kind": "investigation-link", "path": rel})
                    continue
                if os.lstat(path).st_nlink > 1:
                    rows.append({"kind": "investigation-shared", "path": rel})
                present[rel] = path
    listed = {entry["path"]: entry for entry in entries}
    for rel, entry in sorted(listed.items()):
        path = present.get(rel)
        if path is None:
            rows.append({"kind": "investigation-missing", "path": rel})
            continue
        body = path.read_bytes()
        if len(body) != entry["size"] or sha(body) != entry["sha256"]:
            rows.append({"kind": "investigation-modified", "path": rel})
    for rel in sorted(set(present) - set(listed)):
        rows.append({"kind": "investigation-unexpected", "path": rel})
    return rows


def check_tree(root, folder_rel, index_rel):
    """Findings for folder_rel and index_rel under root. Parent links are judged before either is opened."""
    find_link, _ = _links()
    root = pathlib.Path(root)
    rows = []
    folder_link = find_link(root, folder_rel)
    index_link = find_link(root, index_rel)
    if folder_link is not None:
        rows.append({"kind": "linked-path", "path": folder_link})
    if index_link is not None and index_link != folder_link:
        rows.append({"kind": "linked-path", "path": index_link})
    entries = None
    if index_link is None:
        index_rows, entries = _index_findings(root.joinpath(*index_rel.split("/")))
        rows += index_rows
    if entries is None:
        entries = _accepted_entries()
    if folder_link is None:
        rows += _folder_findings(root.joinpath(*folder_rel.split("/")), entries)
    return rows


def report_from(rows):
    return {"component": "P02", "artifact_version": "1.0.0", "executable_sha256": EXE_SHA,
            "manifest_sha256": MANIFEST_SHA, "records_index_sha256": RECORDS_SHA,
            "supplemental_index_sha256": INDEX_SHA, "investigation_files": 3,
            "findings": rows, "verified": not rows, "checked": time.strftime("%Y-%m-%dT%H:%M:%S%z")}


def verify(backup_root):
    root = pathlib.Path(backup_root)
    base = f"project02/{FOLDER}"
    find_link, _ = _links()
    top = find_link(root, base)
    if top is not None:
        return report_from([{"kind": "linked-path", "path": top}])
    return report_from(check_tree(root, f"{base}/runtime_investigation", f"{base}/{INDEX_NAME}"))


def preserve(backup_root):
    target = pathlib.Path(backup_root) / "project02" / FOLDER
    _, is_link_like = _links()
    if is_link_like(target) or target.exists():
        raise SystemExit("the supplemental folder already exists; it is not overwritten")
    original = check_tree(EVIDENCE, "runtime_investigation", INDEX_NAME)
    if original:
        raise SystemExit(f"the original investigation does not match its index: {original}")
    target.mkdir(parents=True)
    shutil.copytree(SOURCE, target / "runtime_investigation")
    shutil.copyfile(INDEX_PATH, target / INDEX_NAME)
    report = report_from(check_tree(pathlib.Path(backup_root), f"project02/{FOLDER}/runtime_investigation",
                                    f"project02/{FOLDER}/{INDEX_NAME}"))
    (target / "supplemental_verification.json").write_text(json.dumps(report, indent=1) + "\n",
                                                           encoding="utf-8", newline="\n")
    return report


def main(backup_root):
    report = preserve(backup_root)
    print(json.dumps(report, indent=1))
    return 0 if report["verified"] else 1


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    sys.exit(main(sys.argv[1]))
