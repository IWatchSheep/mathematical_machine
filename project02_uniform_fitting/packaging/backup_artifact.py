"""Back up and verify the accepted PROJECT-02 executable, REUSING PROJECT-01's accepted backup tool unchanged.

    python project02_uniform_fitting/packaging/backup_artifact.py index|backup|verify ...   (as PROJECT-01's)

PROJECT-01's accepted, frozen project01_ordered_units/packaging/backup_artifact.py is loaded as a separate module
object and given PROJECT-02's names: component P02, the version folders project02/v<version>/, and the index
format project02.records-index/1.0.0. Everything else is PROJECT-01's accepted code: the evidence-record
contract (the same seven required files), the canonical records index bound to the artifact manifest, the
trusted digests supplied from outside the backup, INFRA-02 verify_artifact, and the refusal of links,
junctions and hard links (P01-R4, P01-R4a). PROJECT-01's file and PROJECT-01's backups are not changed.
"""

import importlib.util
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("p02_reuses_p01_backup_artifact",
                                               ROOT / "project01_ordered_units" / "packaging" / "backup_artifact.py")
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)
K.COMPONENT, K.PROJECT = "P02", "project02"
K.INDEX_FORMAT = "project02.records-index/1.0.0"

BackupRefused = K.BackupRefused
REQUIRED_RECORDS = K.REQUIRED_RECORDS
build_index, backup, verify = K.build_index, K.backup, K.verify

if __name__ == "__main__":
    sys.exit(K.main())
