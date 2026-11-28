Run 21 (failed): add_source_preservation.py wrote these partial outputs, then stopped at the bundle check.
The bundle names only the branch main (no HEAD), so "git clone <bundle>" checked nothing out and
"git rev-parse HEAD" in the clone exited 128. The outputs were moved here out of records/ unchanged;
the clone now uses "-b main" and the script was rerun (run 22).
