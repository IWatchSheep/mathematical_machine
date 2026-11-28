"""Small controlled test programs and artifacts for machine_runner tests.

Each artifact is a folder holding prog.py (the entry) and helper.py (a
bundled dependency). prog.py's BEHAVIOUR is fixed when the artifact is
built, so each artifact is one well-defined program. The programs do not
import machine_exchange: they write documents themselves, as an
independent producer would.
"""

import pathlib

from machine_exchange import RATIONAL, ObjectSchema, Registry, encode_document

from machine_runner import ApprovedArtifact, build_artifact_manifest, build_call_manifest, load_call_manifest
from machine_exchange import sha256_hex

ECHO = Registry("test.echo", "1.0.0", [ObjectSchema("Echo", {"value": RATIONAL})])

PROGRAM = r'''
import hashlib, json, os, sys, time
import helper  # bundled dependency

BEHAVIOUR = "@BEHAVIOUR@"
COMPONENT, INTERFACE, ARTIFACT = "@COMPONENT@", "@INTERFACE@", "@VERSION@"


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def write(path, data):
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)


def document(schema, payload, input_sha=None):
    d = {"type": "Document", "format": "machine-exchange", "format_version": "1.0.0",
         "schema": schema, "schema_version": "1.0.0", "payload": payload}
    if input_sha is not None:
        version = "9.9.9" if BEHAVIOUR == "wrong_version" else ARTIFACT
        d["provenance"] = {"type": "Provenance",
                           "producer": {"type": "Producer", "component": COMPONENT,
                                        "interface_version": INTERFACE, "artifact_version": version},
                           "inputs": [{"type": "InputFile", "name": "input", "sha256": input_sha}]}
    return d


def main():
    args = sys.argv[1:]
    assert args[0] == "run"
    inp, out = args[args.index("--input") + 1], args[args.index("--output") + 1]
    data = open(inp, "rb").read()
    sha = "0" * 64 if BEHAVIOUR == "wrong_input_hash" else hashlib.sha256(data).hexdigest()
    value = json.loads(data)["payload"]["value"]
    b = BEHAVIOUR
    if b == "crash":
        os._exit(7)
    if b == "sleep":
        time.sleep(60)
    if b == "no_output":
        return 0
    if b == "output_dir":
        os.makedirs(out)  # "output" that is a folder, not a regular file
        return 0
    if b == "modify_self":
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "added.txt"), "w") as f:
            f.write("written by the program into its own artifact")
    if b in ("reject", "internal"):
        category, kind = ("InputError", "rational") if b == "reject" else ("InternalError", "internal")
        write(out, canonical(document("machine-exchange.error",
                                      {"type": "Error", "category": category, "kind": kind,
                                       "message": "test " + b, "location": "$.payload.value"})))
        if b == "reject":
            write(out + ".problems.csv",
                  b"role,kind,line,column,path,text,message\nrejection,rational,1,1,$.payload.value,,test\n")
        return 2 if b == "reject" else 1
    if b == "internal_no_doc":
        return 1
    if b == "bad_error_doc":
        write(out, b"not json")
        return 2
    payload = {"type": "Echo", "value": helper.same(value)}
    if b == "float":
        payload["value"] = 0.5
    d = document("test.echo", payload, input_sha=sha)
    body = json.dumps(d, indent=1).encode("utf-8") if b == "noncanonical" else canonical(d)
    if b == "no_provenance":
        del d["provenance"]
        body = canonical(d)
    write(out, body)
    return 3 if b == "exit3" else 0


sys.exit(main())
'''

HELPER = "def same(value):\n    return value\n"


def echo_input(value="3/2"):
    from fractions import Fraction
    return encode_document({"type": "Echo", "value": Fraction(value)}, ECHO)


def make_artifact(root, behaviour="ok", component="echo", interface="1.0.0", version="1.0.0",
                  manifest_version=None):
    """Create dist/<component>/v<version>/{<component>_v<version>/, manifest.json}.

    Returns an ApprovedArtifact describing it (paths relative to root).
    manifest_version lets a test write a manifest whose artifact_version
    differs from the approved one.
    """
    base = f"dist/{component}/v{version}"
    folder = pathlib.Path(root) / base / f"{component}_v{version}"
    folder.mkdir(parents=True)
    program = (PROGRAM.replace("@BEHAVIOUR@", behaviour).replace("@COMPONENT@", component)
               .replace("@INTERFACE@", interface).replace("@VERSION@", version))
    (folder / "prog.py").write_text(program, encoding="utf-8")
    (folder / "helper.py").write_text(HELPER, encoding="utf-8")
    manifest = build_artifact_manifest(
        folder, component=component, interface_version=interface,
        artifact_version=manifest_version or version, entry="prog.py", launcher="python",
        build={"source_commit": "test", "recipe": "tests/fixtures.py make_artifact",
               "python_version": "test", "packaging_tool": "none (source launcher)"},
        bundled=[("helper", "test")])
    (pathlib.Path(root) / base / "manifest.json").write_bytes(manifest)
    return ApprovedArtifact(component, interface, version, f"{base}/manifest.json",
                            f"{base}/{component}_v{version}", sha256_hex(manifest))


def make_call(root, approved, name="call_manifest.json"):
    """Write a call manifest for the approved artifacts; return the loaded CallManifest."""
    data = build_call_manifest("tests", "1.0.0", approved)
    path = pathlib.Path(root) / name
    path.write_bytes(data)
    return load_call_manifest(path, sha256_hex(data))
