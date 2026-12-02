# Clarification: declared API-set imports and the 40 omitted files

This note is separate from the indexed runtime investigation. Those three files and their index are unchanged.

The final binaries' import tables name 14 API sets: `api-ms-win-core-path-l1-1-0.dll` and 13 `api-ms-win-crt-*.dll` names. The 40 files present only in candidate 2 are 26 `api-ms-win-core-*.dll` names, 13 `api-ms-win-crt-*.dll` names, and `ucrtbase.dll`.

Thirteen names appear in both lists: the 13 `api-ms-win-crt-*.dll` imports. `api-ms-win-core-path-l1-1-0.dll` is one of the 14 declared imports and is not one of the 40 omitted files. The other omitted `api-ms-win-core-*.dll` names, and `ucrtbase.dll`, were collected from the Windows Performance Toolkit copies; they are not direct imports of the final binaries.

This wording correction does not change the acceptance of the 22-file artifact.
