"""The boundary between the permanent sorter and its plug-in containers (the Author's proposal).

The permanent sorter is the code of machine_sorter (every module outside tests/ and evidence/).
A container is a rule document plus its approved architecture reference: data, not code.

This test reads the sorter's code (with the ast module, so documentation is excluded: docstrings
and comments may give examples) and refuses any knowledge of a particular machine in it:
project identifiers, mathematical table, column or operation names, fixture identities, musical
or journey concepts, and the names of the test containers.
"""

import ast
import hashlib
import pathlib
import re
import unittest

PACKAGE = pathlib.Path(__file__).resolve().parents[1]
SORTER_MODULES = sorted(p for p in PACKAGE.glob("*.py"))

FORBIDDEN_WORDS = {
    # projects and their components
    "P01", "P02", "P03", "P04", "P05", "P06", "P07", "P08", "P09", "P10", "PROJECT",
    # mathematical tables and concepts of README §G.5
    "Chain", "Block", "Composition", "ChainPair", "Refinement", "JoinMeet", "CountResult", "Lattice", "Sound",
    "Fit", "Boundary", "BoundarySet", "Group", "GroupSpan", "Membership", "Gap", "Skeleton", "M1", "M2", "Union",
    "Row1", "TerminalSpan", "Curve", "Knot", "Sample", "Census", "Divisor", "Journey", "Episode", "Phase", "Goal",
    "PathStep", "Outcome", "Catalogue", "Correspondence", "Loss", "StagePlan", "MachineReport",
    "partition", "partitions", "lattice", "lattices", "sound", "sounds", "journey", "episode", "phase",
    "fit", "fits", "width", "offset", "cuts", "divisors", "cycle", "merge", "trajectory",
    # music
    "music", "musical", "note", "notes", "beat", "rhythm", "melody", "chord", "tempo", "bar",
    # fixtures and the test containers
    "Twin", "FitRowsRequest", "MakeResult", "UseRequest", "PairRequest",
}
FORBIDDEN_PATTERNS = [re.compile(p) for p in (
    r"\bproject\d\d\b", r"\bP\d\d\.(T|OP|R|V|E|F)\.", r"\btest\.(ra|rb|rc|rd|fitting|merge|journey|terminal|keys|"
    r"optional|links)\b", r"\b(RA|RB|RC|RD|TF|TM|TJ|TT|TK|TO|TL|T1|T2)\b", r"\bI-\d\d\b", r"\bE-(USE|ALL|ANY|Q|PA|PD)\b")]


# Reviewed uses of listed words that are NOT machine knowledge (module, exact text): each is allowed
# by name, so any new occurrence still fails the scan.
ALLOWED = {
    ("checker.py", "_has_cycle"): "a cycle in a dependency graph (S.K5 conditions, S.K8 edges)",
    ("checker.py", "cycle"): "the S.K5 / S.K8 finding code for a dependency cycle",
    ("checker.py", "a cycle"): "the actual value of that finding",
    ("checker.py", "conditions depend on each other in a cycle"): "the S.K5 finding's reason",
    ("checker.py", "the edges form a cycle between commands"): "the S.K8 finding's reason",
    ("checker.py", "field-condition-cycle"): "the S.K6 finding code for a cycle of field conditions (CR-07)",
    ("checker.py", "field conditions depend on each other in a cycle"): "that finding's reason",
    ("checker.py", "_literal_fits"): "whether a routing literal fits a column's type",
    ("checker.py", "the literal does not fit the column's type or values"): "the reason of that finding",
    ("router.py", "partition"): "Python's str.partition",
    ("sorter.py", "partition"): "Python's str.partition",
}


def _docstring_nodes(tree):
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                out.add(id(first.value))
    return out


def code_words(path):
    """(kind, text) of every identifier and non-documentation string constant in a module."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    docs = _docstring_nodes(tree)
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            yield "name", node.id
        elif isinstance(node, ast.Attribute):
            yield "attribute", node.attr
        elif isinstance(node, ast.arg):
            yield "argument", node.arg
        elif isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
            yield "definition", node.name
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs:
            yield "string", node.value


def machine_knowledge(path):
    found = []
    for kind, text in code_words(path):
        words = set(re.findall(r"[A-Za-z][A-Za-z0-9]*", text))
        hits = sorted(words & FORBIDDEN_WORDS)
        hits += [p.pattern for p in FORBIDDEN_PATTERNS if p.search(text)]
        if hits and (path.name, text) not in ALLOWED:
            found.append((path.name, kind, text[:60], hits))
    return found


def sorter_fingerprint():
    """SHA-256 of each sorter module, and of their sorted list: the permanent sorter's identity."""
    files = [(p.name, hashlib.sha256(p.read_bytes()).hexdigest()) for p in SORTER_MODULES]
    whole = hashlib.sha256("".join(f"{n}:{h}\n" for n, h in files).encode("ascii")).hexdigest()
    return files, whole


class Boundary(unittest.TestCase):
    def test_the_sorter_modules(self):
        names = [p.name for p in SORTER_MODULES]
        self.assertEqual(names, ["__init__.py", "bootstrap.py", "checker.py", "generator.py", "meta.py", "router.py",
                                 "sorter.py",
                                 "store.py", "tagged.py", "tagger.py", "values.py"])

    def test_no_knowledge_of_a_particular_machine_in_the_sorter_code(self):
        found = [hit for p in SORTER_MODULES for hit in machine_knowledge(p)]
        self.assertEqual(found, [])

    def test_the_scan_finds_machine_knowledge_where_it_is(self):
        """A control: the scan does find such knowledge in the test containers and fixtures."""
        tests = PACKAGE / "tests"
        found = [hit for name in ("fixtures.py", "route_fixtures.py", "sort_fixtures.py")
                 for hit in machine_knowledge(tests / name)]
        self.assertGreater(len(found), 50)

    def test_every_allowed_use_still_exists(self):
        """An allowance whose text is gone must be removed, so that the list never hides anything."""
        present = {(p.name, text) for p in SORTER_MODULES for _, text in code_words(p)}
        self.assertEqual(set(ALLOWED) - present, set())

    def test_the_scan_reads_code_not_documentation(self):
        sample = PACKAGE / "sorter.py"
        words = {text for kind, text in code_words(sample) if kind == "string"}
        self.assertNotIn(ast.get_docstring(ast.parse(sample.read_text(encoding="utf-8"))), words)


if __name__ == "__main__":
    unittest.main()
