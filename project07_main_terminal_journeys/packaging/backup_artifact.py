"""Back up and verify a PROJECT-07 executable, REUSING PROJECT-01's accepted backup tool unchanged.

    python project07_main_terminal_journeys/packaging/backup_artifact.py index|backup|verify ...   (as PROJECT-01's)

PROJECT-01's accepted, frozen project01_ordered_units/packaging/backup_artifact.py is loaded as a separate module
object and given PROJECT-07's names: component P07, the version folders project07/v<version>/, and the index
format project07.records-index/1.0.0. Everything else is PROJECT-01's accepted code. PROJECT-01's file and the
accepted PROJECT-01, PROJECT-02, PROJECT-03, PROJECT-04, PROJECT-05, and PROJECT-06 backups are not changed.
This stage does not create a permanent backup.
"""

import importlib.util
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location(
    "p07_reuses_p01_backup_artifact",
    ROOT / "project01_ordered_units" / "packaging" / "backup_artifact.py")
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)
K.COMPONENT, K.PROJECT = "P07", "project07"
K.INDEX_FORMAT = "project07.records-index/1.0.0"

BackupRefused = K.BackupRefused
REQUIRED_RECORDS = K.REQUIRED_RECORDS
build_index, backup, verify = K.build_index, K.backup, K.verify

if __name__ == "__main__":
    sys.exit(K.main())
