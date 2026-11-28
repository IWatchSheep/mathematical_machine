"""INFRA-03 machine_sorter: the universal tagged-data sorter (README §G.4.4).

Stages built so far:
- S-1: the bootstrap schema and S.OP.READ (accepted);
- S-2: the rule checker S.OP.CHECK, checks S.K1-S.K11 (accepted within its scope);
- S-3: the schema generator S.OP.GENERATE;
- S-4: approval of rule sets and S.OP.SORT;
- S-5: S.OP.TAG and normalize.
ROUTE, ASSEMBLE, STORE, LOAD (S-6) and the meta rule set (S-7) are later stages.
Python standard library and INFRA-01 only.
"""

__version__ = "0.5.0"   # stages S-1 ... S-5; 1.0.0 when all stages are accepted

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
