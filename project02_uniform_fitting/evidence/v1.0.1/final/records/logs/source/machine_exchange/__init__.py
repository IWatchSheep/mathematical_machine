"""INFRA-01 machine_exchange: exact, strict, versioned exchange documents.

Supporting infrastructure (README §F.2.6 E-D, E-G.1). Contains no domain
mathematics. Public interface: see INTERFACE.md.
"""

__version__ = "1.0.0"

from .codec import (  # noqa: F401
    dumps_canonical,
    format_rational,
    is_sha256_hex,
    loads_strict,
    parse_rational,
    sha256_hex,
)
from .document import (  # noqa: F401
    ERROR_REGISTRY,
    EXIT_INPUT,
    EXIT_INTERNAL,
    EXIT_OK,
    FORMAT,
    FORMAT_VERSION,
    SOURCE_ARTIFACT,
    Document,
    decode_document,
    encode_document,
    encode_error,
    error_from_exception,
    exit_code_for,
    make_provenance,
)
from .errors import *  # noqa: F401,F403
from .locate import Problem, diagnose_json, explain_rejection, parser_first, problems_to_csv  # noqa: F401
from .schema import (  # noqa: F401
    BOOLEAN,
    INTEGER,
    RATIONAL,
    STRING,
    Field,
    ListOf,
    Obj,
    ObjectSchema,
    Registry,
    is_semver,
)
