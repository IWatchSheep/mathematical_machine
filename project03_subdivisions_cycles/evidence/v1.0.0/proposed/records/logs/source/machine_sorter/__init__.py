"""INFRA-03 machine_sorter: the universal tagged-data sorter (README §G.4.4).

Stages built so far:
- S-1: the bootstrap schema and S.OP.READ (accepted);
- S-2: the rule checker S.OP.CHECK, checks S.K1-S.K11 (accepted within its scope);
- S-3: the schema generator S.OP.GENERATE;
- S-4: approval of rule sets and S.OP.SORT;
- S-5: S.OP.TAG and normalize;
- S-6: S.OP.ROUTE, S.OP.ASSEMBLE (router.py), S.OP.STORE and S.OP.LOAD (store.py);
- S-7: the meta rule set (meta.py), the sorter describing its own rules (S.V10).
Rule language 1.1.0 (with conditional bundle fields, CR-07). Python standard library, INFRA-01, and
INFRA-02 (only for publishing outputs into the section store, and its path rules).
"""

__version__ = "0.7.0"   # stages S-1 ... S-7; 1.0.0 when the sorter is accepted and frozen

from .bootstrap import (  # noqa: F401
    REGISTRY,
    SCHEMA_NAME,
    SCHEMA_VERSION,
    encode_reference,
    encode_rules,
    explain,
    read_reference,
    read_rules,
)
from .checker import CheckReport, Finding, check_rules, checks_csv, findings_csv  # noqa: F401
from .generator import GeneratedSchema, GenerationError, generate  # noqa: F401
from .sorter import (  # noqa: F401
    ApprovedRules,
    NotApproved,
    SortResult,
    WriterContext,
    approve_rules,
    rejections_csv,
    sort,
)
from .tagged import encode_tagged, read_tagged  # noqa: F401
from .tagger import normalize, tag, tag_bytes  # noqa: F401
from .router import (Assembly, AssemblyPlan, Contribution, EdgeSource, FixtureSource, SourceVerification,  # noqa: F401
                     assemble, route, verify_sources)
from .meta import from_meta, meta_rules, to_meta  # noqa: F401
from .store import LoadedSection, SectionStore, StoredSection, StoreRefused  # noqa: F401
