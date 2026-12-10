"""Assemble a candidate onedir snapshot by reusing PROJECT-01's accepted build functions.

The accepted ``packaging/build_exe.py`` and ``packaging/exe_entry.py`` files are not modified.
Upstream project packages are copied from the published commits those scripts already pin.
The candidate package keeps those committed bytes and adds only its candidate module and, where
the interface changed, its new container documents. Generator scripts are not part of the runtime
snapshot.

``assemble(..., source="worktree")`` is the development snapshot. It is not an authorized final
executable build. ``build()`` refuses that source. A revision build resolves the requested
revision to one commit and reads the candidate module, candidate containers, entry and recipe
from that commit with PROJECT-01's git-blob functions. A commit that lacks one of those files
is refused. Working-tree bytes are not substituted. The process that executes the build must
itself be running those committed recipe bytes, including the requirements pin. A modified
working-tree recipe cannot stamp that commit's source identity. Nothing here writes ``dist/``.
"""

import argparse
import importlib
import importlib.util
import json
import os
import pathlib
import platform
import shutil
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from machine_runner import build_artifact_manifest, parse_artifact_manifest  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "candidate_reuses_p01_build_exe",
    ROOT / "project01_ordered_units" / "packaging" / "build_exe.py")
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

INFRA = ("machine_exchange", "machine_runner", "machine_sorter")
P01 = "d0cb00cf7a6aabc2203356dfab418de02f16ecea"
P02 = "6ce4845ca44002ee6d00d231d13ab3ce54bca9a6"
P03 = "7c20667b8b69d644f817a9ac45f4b2ea555969ed"
P04 = "5a633a5786ae18c9514d70ed0fb219e7864545e4"
P05 = "87cd127ef39a3f21c4e8fa7e083dd1001bc36f82"
P06 = "acc5478161fa3a494b54a1309809abfa7901840e"
P07 = "aac93453424aef64c8cd1dad696f66c8f17c8704"
P08 = "be12bf09032008a6127a2a2e80e3bbc44408318d"
P09 = "932d5fa1fe1da0e58acd0202024d3455c256b6f8"
REQUIREMENTS = "project01_ordered_units/packaging/requirements-build.txt"
OMITTED_NAMES = ("make_container_0_3_0.py", "reference_source_0_3_0.py", "rules_source_0_3_0.py")


class Refused(SystemExit):
    pass


class Spec:
    def __init__(self, component, project, package, interface, version, candidate_module,
                 accepted_commit, core_files, accepted_container, candidate_container,
                 upstream, bundled):
        self.component = component
        self.project = project
        self.package = package
        self.interface = interface
        self.version = version
        self.candidate_module = candidate_module
        self.accepted_commit = accepted_commit
        self.core_files = core_files
        self.accepted_container = accepted_container
        self.candidate_container = candidate_container
        self.upstream = upstream
        self.bundled = bundled
        self.entry_source = f"{package}/packaging/exe_entry_{version.replace('.', '_')}.py"
        self.entry_name = f"p{component[1:]}_exe_entry_{version.replace('.', '_')}.py"
        self.recipe_files = (
            f"{package}/packaging/build_exe_{version.replace('.', '_')}.py",
            "tools/candidate_packaging.py",
            "project01_ordered_units/packaging/build_exe.py",
            REQUIREMENTS)
        self.name = f"{project}_v{version}"


def _upstream(*pairs):
    packages = {
        "project01_ordered_units": P01, "project02_uniform_fitting": P02,
        "project03_subdivisions_cycles": P03, "project04_row1_boundaries": P04,
        "project05_trajectories": P05, "project06_divisibility": P06,
        "project07_main_terminal_journeys": P07, "project08_outcomes_logic": P08,
    }
    return tuple((name, packages[name]) for name in pairs)


SPECS = {
    "P02": Spec(
        "P02", "project02", "project02_uniform_fitting", "1.0.0", "1.0.1", "cli_1_0_1", P02,
        {"project02_uniform_fitting/__init__.py": "2a3d6bfa5a9c2c6b92fd6c1e5b71fa781904f8888fa9047cdd93b4d42303bdb9",
         "project02_uniform_fitting/core.py": "a190935af608b0c629fc532f1c3e1ee17ee2d6eb15702d556dee1f1835669490",
         "project02_uniform_fitting/demo.py": "c6687ec4c7372f3be082f3a26e01bff5df8eaee5a3b1ceb42200b2d9b218df3b"},
        ("80aaea1790c83e2e830a5f3533770a6f03085728fbb7d2003828c572e7c535ca",
         "e3a28d38e742f86ad4899c74763f13a1cdd26348e8152b802c80b083d087ed20"),
        ("80aaea1790c83e2e830a5f3533770a6f03085728fbb7d2003828c572e7c535ca",
         "e3a28d38e742f86ad4899c74763f13a1cdd26348e8152b802c80b083d087ed20"),
        _upstream("project01_ordered_units"),
        (("machine_exchange", "1.0.0"), ("machine_runner", "1.0.0"),
         ("machine_sorter", f"0.7.0 (fingerprint {B.SORTER_FROZEN})"),
         ("project01_ordered_units", "core 1.0.0, CLI 1.1.0 helpers (accepted at d0cb00c)"),
         ("project02_uniform_fitting core", "stage 1 (fingerprint 2a92e8f711db5582c6f596a935b8fcb920864ed1fef6973e355caa59767f386f)"),
         ("project02_uniform_fitting candidate CLI", "1.0.1 (interface 1.0.0)"))),
    "P04": Spec(
        "P04", "project04", "project04_row1_boundaries", "0.3.0", "1.0.1", "cli_1_0_1", P04,
        {"project04_row1_boundaries/__init__.py": "63b6f34060a4e047f872b75d03ca36cf6e2b5b80efd780d4439ae57c07164365",
         "project04_row1_boundaries/core.py": "05738407ab86570d3d279baaa6e1c2b6ab37b46f5c0a9e576183b2d272180392",
         "project04_row1_boundaries/demo.py": "fdcdc4b9c69ecc0d473a116538aa2213c74725ec35bd1879657d5947efa4c2ac"},
        ("31db4d91ae4b7eb40a94139b40265e700e30171c604cd2102df9b27a884207df",
         "a6b33f9a5a018f2f6315527efe28683feb83ad48bb862b816871e4757a86cd5f"),
        ("9368e2e9292e3d107984064872e7eb7f3cc90ca14125a28c2618cb76ee6f8d03",
         "65d7d943426c4cb128a9fb593a3a816f5abb63b304d226b0d715122a0b01703b"),
        _upstream("project01_ordered_units", "project02_uniform_fitting", "project03_subdivisions_cycles"),
        (("machine_exchange", "1.0.0"), ("machine_runner", "1.0.0"),
         ("machine_sorter", f"0.7.0 (fingerprint {B.SORTER_FROZEN})"),
         ("project01_ordered_units", "core 1.0.0, CLI 1.1.0 helpers (accepted at d0cb00c)"),
         ("project02_uniform_fitting", "1.0.0 (published 6ce4845)"),
         ("project03_subdivisions_cycles", "1.0.0 (published 7c20667)"),
         ("project04_row1_boundaries core", "stage 1 (fingerprint 05738407ab86570d3d279baaa6e1c2b6ab37b46f5c0a9e576183b2d272180392)"),
         ("project04_row1_boundaries candidate CLI", "1.0.1 (interface 0.3.0)"))),
    "P07": Spec(
        "P07", "project07", "project07_main_terminal_journeys", "0.2.0", "1.0.1", "cli_1_0_1", P07,
        {"project07_main_terminal_journeys/__init__.py": "1dbef55395f2f7ac7b89bc8470cc2335c2ffb3c556a8923e18a569037136068e",
         "project07_main_terminal_journeys/core.py": "71ba9968f25cd06393fd7ecc6d21d758e7eb822bc87bdacaec2d99a9c46cf392",
         "project07_main_terminal_journeys/demo.py": "e16e942331a6286ce351cd3074f83ecf494eba3774671b38a7b4bb44cfa0ccee"},
        ("5fff3f6cf896bffe75235f3b9baa35d96b19fe7e990966415aeebae68747df7b",
         "c778b5cf345e6307e920dbebdf2229347355d19e53ad4b034f31fac13758a207"),
        ("5fff3f6cf896bffe75235f3b9baa35d96b19fe7e990966415aeebae68747df7b",
         "c778b5cf345e6307e920dbebdf2229347355d19e53ad4b034f31fac13758a207"),
        _upstream("project01_ordered_units", "project02_uniform_fitting", "project03_subdivisions_cycles",
                  "project04_row1_boundaries", "project05_trajectories", "project06_divisibility"),
        (("machine_exchange", "1.0.0"), ("machine_runner", "1.0.0"),
         ("machine_sorter", f"0.7.0 (fingerprint {B.SORTER_FROZEN})"),
         ("project01_ordered_units", "core 1.0.0, CLI 1.1.0 helpers (accepted at d0cb00c)"),
         ("project02_uniform_fitting", "1.0.0 (published 6ce4845)"),
         ("project03_subdivisions_cycles", "1.0.0 (published 7c20667)"),
         ("project04_row1_boundaries", "1.0.0 (published 5a633a5)"),
         ("project05_trajectories", "1.0.0 (published 87cd127)"),
         ("project06_divisibility", "1.0.0 (published acc5478)"),
         ("project07_main_terminal_journeys core", "stage 1 (fingerprint 71ba9968f25cd06393fd7ecc6d21d758e7eb822bc87bdacaec2d99a9c46cf392)"),
         ("project07_main_terminal_journeys candidate CLI", "1.0.1 (interface 0.2.0)"))),
    "P08": Spec(
        "P08", "project08", "project08_outcomes_logic", "0.2.0", "1.0.1", "cli_1_0_1", P08,
        {"project08_outcomes_logic/__init__.py": "359f027e7f439b8e57881b86a9823201192a0a50ee5177ace876db13e772a5d3",
         "project08_outcomes_logic/core.py": "7ec78e148ba5376374fc0260609d3f8a7b728ae56a038a233df9cc83a46c6a77",
         "project08_outcomes_logic/demo.py": "636f9067c3e6cad04e6b82f44137c7436d5980b552b0b077111c377983957a4f"},
        ("4741fd612cbb4aa679771e95ed727d5e15f92f6e48a717954b4e9deeedf900ea",
         "acede71cfe64e903e823a9d01aa3b797c63f1808f6aff4e0681b08c6de7832b8"),
        ("4741fd612cbb4aa679771e95ed727d5e15f92f6e48a717954b4e9deeedf900ea",
         "acede71cfe64e903e823a9d01aa3b797c63f1808f6aff4e0681b08c6de7832b8"),
        _upstream("project01_ordered_units", "project02_uniform_fitting", "project03_subdivisions_cycles",
                  "project04_row1_boundaries", "project05_trajectories", "project06_divisibility",
                  "project07_main_terminal_journeys"),
        (("machine_exchange", "1.0.0"), ("machine_runner", "1.0.0"),
         ("machine_sorter", f"0.7.0 (fingerprint {B.SORTER_FROZEN})"),
         ("project01_ordered_units", "core 1.0.0, CLI 1.1.0 helpers (accepted at d0cb00c)"),
         ("project02_uniform_fitting", "1.0.0 (published 6ce4845)"),
         ("project03_subdivisions_cycles", "1.0.0 (published 7c20667)"),
         ("project04_row1_boundaries", "1.0.0 (published 5a633a5)"),
         ("project05_trajectories", "1.0.0 (published 87cd127)"),
         ("project06_divisibility", "1.0.0 (published acc5478)"),
         ("project07_main_terminal_journeys", "1.0.0 (published aac9345)"),
         ("project08_outcomes_logic core", "stage 1 (fingerprint 7ec78e148ba5376374fc0260609d3f8a7b728ae56a038a233df9cc83a46c6a77)"),
         ("project08_outcomes_logic candidate CLI", "1.0.1 (interface 0.2.0)"))),
    "P09": Spec(
        "P09", "project09", "project09_common_representations", "0.3.0", "1.1.0", "cli_1_1_0", P09,
        {"project09_common_representations/__init__.py": "108c6cce815cd99e5a0698cf5d9eace1dff6c4f9bf24cbdd30020f4a05ad2846",
         "project09_common_representations/core.py": "15475a8c08dc0762bb2720a03c82ddd6ad94a8755b6d0000ba6fdc5f4e78072d",
         "project09_common_representations/demo.py": "303da4782961d3ea68232ff5a847a99e616601850de4f430846705d75d7b1ee0"},
        ("81e42d24fd193e732d090254a3cd5033e3b9ddfb8a173da9bf0413ba42467837",
         "2a8b8dec2a897fc1edc4d1a8334efbb6d674d08ebe7ccfa34d6143cad1c64bdb"),
        ("81989c2177e873c45ffde3817a04347f2c403104e547bfbec3435560ed0ea83a",
         "ef2adccc20fd1f90e8ab5a776fa117845533dc7d1582a95c773fcfcb51c2c059"),
        _upstream("project01_ordered_units", "project02_uniform_fitting", "project03_subdivisions_cycles",
                  "project04_row1_boundaries", "project05_trajectories", "project06_divisibility",
                  "project07_main_terminal_journeys", "project08_outcomes_logic"),
        (("machine_exchange", "1.0.0"), ("machine_runner", "1.0.0"),
         ("machine_sorter", f"0.7.0 (fingerprint {B.SORTER_FROZEN})"),
         ("project01_ordered_units", "core 1.0.0, CLI 1.1.0 helpers (accepted at d0cb00c)"),
         ("project02_uniform_fitting", "1.0.0 (published 6ce4845)"),
         ("project03_subdivisions_cycles", "1.0.0 (published 7c20667)"),
         ("project04_row1_boundaries", "1.0.0 (published 5a633a5)"),
         ("project05_trajectories", "1.0.0 (published 87cd127)"),
         ("project06_divisibility", "1.0.0 (published acc5478)"),
         ("project07_main_terminal_journeys", "1.0.0 (published aac9345)"),
         ("project08_outcomes_logic", "1.0.0 (published be12bf0)"),
         ("project09_common_representations core", "stage 1 (fingerprint 15475a8c08dc0762bb2720a03c82ddd6ad94a8755b6d0000ba6fdc5f4e78072d)"),
         ("project09_common_representations candidate CLI", "1.1.0 (interface 0.3.0)"))),
}


def _blobs(package, commit, root=ROOT):
    saved = B.PACKAGES
    B.PACKAGES = (package,)
    try:
        return B.committed_files(commit, root)
    finally:
        B.PACKAGES = saved


def _kept_worktree(package):
    found = {}
    for path in sorted((ROOT / package).rglob("*")):
        rel = path.relative_to(ROOT).as_posix()
        if path.is_file() and B.keep(rel):
            found[rel] = path.read_bytes()
    return found


def _newline_equal(blob, work):
    """Checkout line endings are not a source change. The stored blob is what gets frozen."""
    return blob.replace(b"\r\n", b"\n").replace(b"\r", b"\n") == work.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def _write(src, rel, data):
    dest = src / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)


def _omitted(spec):
    return {f"{spec.package}/container/{name}" for name in OMITTED_NAMES}


def required_paths(spec):
    """Candidate module, candidate containers, entry and recipe. Upstream pins are not in this list."""
    paths = [f"{spec.package}/{spec.candidate_module}.py"]
    if spec.candidate_container != spec.accepted_container:
        paths.extend(f"{spec.package}/container/{spec.project}_{kind}_{spec.interface}.json"
                     for kind in ("rules", "reference"))
    paths.append(spec.entry_source)
    paths.extend(spec.recipe_files)
    return tuple(paths)


def _resolved_commit(source, root):
    resolved = B.resolve(source, root)
    if resolved == "worktree":
        raise Refused("refused: a committed read requires a revision, not the working tree")
    return resolved


def read_committed_file(rel, source, root=ROOT):
    """Bytes of one path at a resolved commit. A missing blob is a refusal, never a worktree read."""
    root = pathlib.Path(root)
    resolved = _resolved_commit(source, root)
    try:
        return B.read_source_file(rel, resolved, root)
    except subprocess.CalledProcessError as exc:
        raise Refused(f"refused: {resolved} does not contain {rel}") from exc


def committed_selection(spec, source, root=ROOT):
    """Resolve ``source`` and read every required candidate path from that commit."""
    root = pathlib.Path(root)
    resolved = _resolved_commit(source, root)
    found, missing = {}, []
    for rel in required_paths(spec):
        try:
            found[rel] = B.read_source_file(rel, resolved, root)
        except subprocess.CalledProcessError:
            missing.append(rel)
    if missing:
        raise Refused(f"refused: {resolved} is missing required candidate files: {', '.join(missing)}")
    return resolved, found


def isolated_recipe_checkout(spec, source, dest, root=ROOT):
    """Write the selected commit's recipe files into an empty directory.

    The bytes come from that commit. A dirty working tree is not read and cannot
    become the recipe that a final build executes.
    """
    root = pathlib.Path(root)
    dest = pathlib.Path(dest)
    resolved = _resolved_commit(source, root)
    if dest.exists() and any(dest.iterdir()):
        raise Refused(f"refused: {dest} is not empty")
    written = {}
    for rel in spec.recipe_files:
        data = read_committed_file(rel, resolved, root)
        _write(dest, rel, data)
        written[rel] = data
    return resolved, written


def _executing_recipe_files(spec, root):
    """The files this process is actually running, keyed by repository path."""
    files = {
        "tools/candidate_packaging.py": pathlib.Path(__file__).resolve(),
        "project01_ordered_units/packaging/build_exe.py": pathlib.Path(B.__file__).resolve(),
        REQUIREMENTS: (pathlib.Path(root) / REQUIREMENTS).resolve(),
        spec.recipe_files[0]: (pathlib.Path(root) / spec.recipe_files[0]).resolve(),
    }
    argv0 = pathlib.Path(sys.argv[0]).resolve() if sys.argv and sys.argv[0] else None
    if argv0 is not None and argv0.name == pathlib.Path(spec.recipe_files[0]).name:
        files[spec.recipe_files[0]] = argv0
    return files


def verify_executing_recipe(spec, source, root=ROOT, executing=None):
    """Refuse unless every executing recipe file is byte-identical to the selected commit.

    The returned requirements text is the commit blob. A later read of the working tree
    is not used to pin the build, and a modified recipe cannot stamp that commit's identity.
    """
    root = pathlib.Path(root)
    resolved = _resolved_commit(source, root)
    blobs = {rel: read_committed_file(rel, resolved, root) for rel in spec.recipe_files}
    paths = dict(executing or _executing_recipe_files(spec, root))
    mismatched = []
    rows = []
    for rel, blob in blobs.items():
        path = paths.get(rel)
        if path is None or not pathlib.Path(path).is_file() or pathlib.Path(path).read_bytes() != blob:
            mismatched.append(rel)
            continue
        rows.append({"path": rel, "sha256_at_source": B.sha(blob), "sha256_running": B.sha(blob)})
    if mismatched:
        raise Refused(f"refused: executing recipe bytes differ from {resolved}: {', '.join(mismatched)}; "
                      "a working-tree recipe cannot claim this committed source identity")
    return rows, blobs


def source_commit_text(commit, fingerprint):
    """The manifest source identity of an authorized build: the exact commit and snapshot fingerprint."""
    if not (isinstance(commit, str) and len(commit) == 40 and all(c in "0123456789abcdef" for c in commit)):
        raise Refused("refused: an authorized build records an exact commit")
    return f"{commit}; source fingerprint {fingerprint}"


def _allowed(spec):
    allowed = {f"{spec.package}/{spec.candidate_module}.py"}
    if spec.candidate_container != spec.accepted_container:
        allowed.update(f"{spec.package}/container/{spec.project}_{kind}_{spec.interface}.json"
                       for kind in ("rules", "reference"))
    return allowed


def _finish(spec, src, entry, authorized_commit):
    text = entry.decode("utf-8")
    if f"from {spec.package}.{spec.candidate_module} import main" not in text or f'ARTIFACT_VERSION = "{spec.version}"' not in text:
        raise Refused("refused: the candidate entry does not call the candidate CLI")
    if f"from {spec.package}.cli import main" in text:
        raise Refused("refused: the candidate entry still calls the accepted CLI")
    _write(src, spec.entry_name, entry)
    files, fingerprint = B.source_identity(src)
    by_path = dict(files)
    mods = [(f"{name}.py", by_path[f"machine_sorter/{name}.py"]) for name in B.SORTER_MODULES]
    sorter = B.sha("".join(f"{name}:{digest}\n" for name, digest in mods).encode("ascii"))
    if sorter != B.SORTER_FROZEN:
        raise Refused(f"refused: the snapshot's sorter is {sorter}, not the frozen one")
    core = {rel: by_path.get(rel) for rel in spec.core_files}
    if core != spec.core_files:
        raise Refused(f"refused: {spec.component} stage-1 core is not the accepted one")
    prefixes = (spec.package, *(package for package, _commit in spec.upstream), *INFRA)
    for name in list(sys.modules):
        if any(name == prefix or name.startswith(prefix + ".") for prefix in prefixes):
            del sys.modules[name]
    saved = sys.path[:]
    sys.path.insert(0, str(src))
    try:
        accepted = importlib.import_module(f"{spec.package}.cli")
        candidate = importlib.import_module(f"{spec.package}.{spec.candidate_module}")
    finally:
        sys.path[:] = saved
    container = src / spec.package / "container"
    accepted_got = (B.sha((container / accepted.RULES_FILE).read_bytes()),
                    B.sha((container / accepted.REFERENCE_FILE).read_bytes()))
    candidate_got = (B.sha((container / candidate.RULES_FILE).read_bytes()),
                     B.sha((container / candidate.REFERENCE_FILE).read_bytes()))
    if accepted_got != spec.accepted_container or accepted_got != (accepted.RULES_SHA256, accepted.REFERENCE_SHA256):
        raise Refused(f"refused: the accepted {spec.component} container is not the pinned one")
    if candidate_got != spec.candidate_container or candidate_got != (candidate.RULES_SHA256, candidate.REFERENCE_SHA256):
        raise Refused(f"refused: the candidate {spec.component} container is not the pinned one")
    if candidate.INTERFACE_VERSION != spec.interface or candidate.CANDIDATE_ARTIFACT_VERSION != spec.version:
        raise Refused("refused: the candidate module version does not match this packaging entry")
    record = {"source_fingerprint": fingerprint, "files": len(files), "sorter_fingerprint": sorter,
              "entry": spec.entry_name, "candidate_present": f"{spec.package}/{spec.candidate_module}.py" in by_path,
              "paths": sorted(by_path), "development_only": authorized_commit is None}
    record["source_commit"] = None if authorized_commit is None else source_commit_text(authorized_commit, fingerprint)
    return record


def _assemble_worktree(spec, src):
    """Development snapshot. Candidate extras and the entry come from the working tree."""
    head = B.resolve("HEAD")
    for package in INFRA:
        committed = {rel: data for rel, data in _blobs(package, head).items() if B.keep(rel)}
        work = _kept_worktree(package)
        if work.keys() != committed.keys() or any(not _newline_equal(data, work[rel]) for rel, data in committed.items()):
            raise Refused(f"refused: {package} in the working tree differs from {head}")
        for rel, data in committed.items():
            _write(src, rel, data)
    for package, commit in spec.upstream:
        for rel, data in _blobs(package, commit).items():
            if B.keep(rel):
                _write(src, rel, data)
    committed = {rel: data for rel, data in _blobs(spec.package, spec.accepted_commit).items() if B.keep(rel)}
    work = _kept_worktree(spec.package)
    allowed = _allowed(spec)
    extras = sorted(set(work) - set(committed) - _omitted(spec))
    differing = sorted(rel for rel in committed if rel not in work or not _newline_equal(committed[rel], work[rel]))
    if extras != sorted(allowed) or differing:
        raise Refused(f"refused: {spec.package} extras {extras} differing {differing}; allowed {sorted(allowed)}")
    for rel, data in committed.items():
        _write(src, rel, data)
    for rel in sorted(allowed):
        _write(src, rel, work[rel])


def _assemble_committed(spec, src, resolved, selected, root):
    """Revision snapshot. Candidate files come from ``resolved``; upstream stays on the published pins."""
    for package in INFRA:
        committed = {rel: data for rel, data in _blobs(package, resolved, root).items() if B.keep(rel)}
        if not any(rel.startswith(package + "/") for rel in committed):
            raise Refused(f"refused: {resolved} does not contain {package}")
        for rel, data in committed.items():
            _write(src, rel, data)
    for package, commit in spec.upstream:
        for rel, data in _blobs(package, commit, root).items():
            if B.keep(rel):
                _write(src, rel, data)
    accepted = {rel: data for rel, data in _blobs(spec.package, spec.accepted_commit, root).items() if B.keep(rel)}
    at_rev = {rel: data for rel, data in _blobs(spec.package, resolved, root).items() if B.keep(rel)}
    allowed = _allowed(spec)
    extras = sorted(set(at_rev) - set(accepted) - _omitted(spec))
    differing = sorted(rel for rel in accepted if rel not in at_rev or at_rev[rel] != accepted[rel])
    if extras != sorted(allowed) or differing:
        raise Refused(f"refused: {resolved} {spec.package} extras {extras} differing {differing}; "
                      f"allowed {sorted(allowed)}")
    for rel in sorted(allowed):
        if selected.get(rel) != at_rev.get(rel):
            raise Refused(f"refused: {rel} was not taken from {resolved}")
    for rel, data in accepted.items():
        _write(src, rel, data)
    for rel in sorted(allowed):
        _write(src, rel, at_rev[rel])


def assemble(spec, src, source="worktree", root=None):
    """Write one mixed snapshot into an empty directory and check its pins. No compiler is started.

    ``source="worktree"`` reads candidate extras from the working tree and is development-only.
    Any other source is resolved to a commit. Required candidate files are read from that commit
    before anything is written. A missing path is refused and is not filled from the working tree.
    """
    root = ROOT if root is None else pathlib.Path(root)
    src = pathlib.Path(src)
    selected = None
    resolved = "worktree"
    if source != "worktree":
        resolved, selected = committed_selection(spec, source, root)
    if src.exists() and any(src.iterdir()):
        raise Refused(f"refused: {src} is not empty")
    src.mkdir(parents=True, exist_ok=True)
    if pathlib.Path(os.path.commonpath((src.resolve(), (ROOT / "dist").resolve()))) == (ROOT / "dist").resolve():
        raise Refused("refused: a snapshot must not be written under dist/")
    if selected is None:
        _assemble_worktree(spec, src)
        return _finish(spec, src, (ROOT / spec.entry_source).read_bytes(), None)
    _assemble_committed(spec, src, resolved, selected, root)
    return _finish(spec, src, selected[spec.entry_source], resolved)


def build(spec, argv=None):
    """Stage one candidate onedir under build/stage/<label>/. Never writes dist/.

    A working-tree source is refused before a stage directory is created. A revision is resolved
    to an exact commit, and a commit missing required candidate files is refused the same way,
    before pip or PyInstaller.
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--source", default="worktree")
    args = ap.parse_args(argv)
    if args.label in ("", ".", "..") or "/" in args.label or "\\" in args.label:
        raise Refused("refused: the stage label must be one path segment")
    if spec.version == "1.0.0":
        raise Refused("refused: 1.0.0 is an accepted artifact version and is not a build target")
    if args.source == "worktree":
        raise Refused("refused: a working-tree snapshot is a development assembly only and is not "
                      "an authorized final executable build")
    resolved, _selected = committed_selection(spec, args.source)
    stage = ROOT / "build" / "stage" / args.label
    if stage.exists():
        raise Refused(f"{stage} exists: earlier builds are kept; choose a new label")
    release = stage / "release" / spec.project / f"v{spec.version}"
    if (ROOT / "dist") in release.resolve().parents:
        raise Refused("refused: staging must stay under build/")
    recipe, recipe_blobs = verify_executing_recipe(spec, resolved)
    if os.environ.get("CANDIDATE_PACKAGING_NO_BUILD") == "1":
        raise Refused("refused: this process is not allowed to start PyInstaller")
    src = stage / "src"
    src.mkdir(parents=True)
    record = assemble(spec, src, source=resolved)
    if record["development_only"] or not record["source_commit"]:
        raise Refused("refused: a working-tree snapshot is not an authorized final executable build")
    record.update({"label": args.label, "mode": "onedir", "component": spec.component,
                   "interface_version": spec.interface, "artifact_version": spec.version,
                   "recipe_files": recipe, "reused_procedure":
                   "project01_ordered_units/packaging/build_exe.py (accepted, unmodified)",
                   "source_revision": resolved})
    pins = B.pinned_packages(recipe_blobs[REQUIREMENTS].decode("utf-8"))
    frozen = subprocess.run([str(B.BUILD_PY), "-m", "pip", "freeze", "--all", "--disable-pip-version-check"],
                            capture_output=True, text=True, check=True).stdout
    installed = {name.lower(): version for name, version in (line.split("==") for line in frozen.split() if "==" in line)}
    installed.pop("pip", None)
    if installed != pins:
        raise Refused(f"refused: the build environment {installed} is not exactly the pinned {pins}")
    versions = subprocess.run([str(B.BUILD_PY), "-c", "import sys, PyInstaller; print(sys.version); "
                               "print(PyInstaller.__version__)"], capture_output=True, text=True, check=True)
    record["build_python"], record["pyinstaller"] = versions.stdout.strip().splitlines()
    out, work = stage / "pyinstaller-dist", stage / "work"
    sys.path.insert(0, str(src))
    candidate = importlib.import_module(f"{spec.package}.{spec.candidate_module}")
    container = src / spec.package / "container"
    command = [str(B.BUILD_PY), "-m", "PyInstaller", "--noconfirm", "--clean", "--onedir", "--console",
               "--name", spec.name, "--distpath", str(out), "--workpath", str(work), "--specpath", str(stage),
               "--paths", str(src)]
    for name in (candidate.RULES_FILE, candidate.REFERENCE_FILE):
        command += ["--add-data", f"{container / name}{os.pathsep}{spec.package}/container"]
    command.append(str(src / spec.entry_name))
    shown = " ".join(part.replace(str(ROOT), "<repo>") for part in command)
    record["command"] = shown
    started = time.monotonic()
    proc = subprocess.run(command, cwd=src, capture_output=True, text=True)
    record["build_seconds"] = round(time.monotonic() - started, 1)
    (stage / "pyinstaller_log.txt").write_text(proc.stdout + proc.stderr, encoding="utf-8")
    record["pyinstaller_exit"] = proc.returncode
    if proc.returncode != 0:
        (stage / "build_record.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
        raise Refused(f"PyInstaller failed (exit {proc.returncode}); see {stage / 'pyinstaller_log.txt'}")
    folder = release / spec.name
    shutil.copytree(out / spec.name, folder)
    manifest = build_artifact_manifest(
        folder, component=spec.component, interface_version=spec.interface, artifact_version=spec.version,
        entry=f"{spec.name}.exe", launcher="native", bundled=spec.bundled,
        build={"source_commit": record["source_commit"],
               "recipe": shown, "python_version": f"CPython {record['build_python']}",
               "packaging_tool": f"PyInstaller {record['pyinstaller']} (onedir); pins {REQUIREMENTS}"})
    (release / "manifest.json").write_bytes(manifest)
    parsed = parse_artifact_manifest(manifest)
    record["artifact"] = {"files": len(parsed["files"]), "manifest_sha256": B.sha(manifest),
                          "release_folder": release.relative_to(ROOT).as_posix()}
    record["platform"] = platform.platform()
    (stage / "build_record.json").write_text(json.dumps({k: v for k, v in record.items() if k != "paths"}, indent=1),
                                             encoding="utf-8")
    print(json.dumps(record["artifact"], indent=1))
    return 0
