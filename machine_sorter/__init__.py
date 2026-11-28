"""INFRA-03 machine_sorter: the universal tagged-data sorter (README §G.4.4).

Stages built so far: S-1 (bootstrap schema and S.OP.READ) and S-2 (the rule
checker S.OP.CHECK, checks S.K1-S.K11). The generator, SORT, TAG, ROUTE,
ASSEMBLE, STORE and LOAD are later stages. Python standard library and
INFRA-01 only.
"""

__version__ = "0.2.0"   # stages S-1 and S-2; 1.0.0 when all stages are accepted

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
