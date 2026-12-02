# PROJECT-02 runtime investigation

Verification only. The final artifact was not rebuilt, and no file was added to or removed from it. The proposed release records and `records_index.json` were not modified.

This is a same-computer check on the machine that built the artifact. No second Windows computer was available.

## 1. Why the final artifact has 22 files

Candidate 2 collected 62 files. The final artifact collects 22. The 40 files present only in candidate 2 are 39 `api-ms-win-*.dll` forwarders and `ucrtbase.dll`. Every one of those 40 was recorded in candidate 2's `COLLECT-00.toc` with the source directory `C:\Program Files (x86)\Windows Kits\10\Windows Performance Toolkit`. That directory is not on this computer. The final `COLLECT-00.toc` has no Toolkit path and no `api-ms-win` or `ucrtbase` entry.

Both builds used PyInstaller 6.22.3 and the same `build_exe.py` recipe hash. The spec files have the same structure. The warning files do not mention these DLLs. PROJECT-01's accepted build recorded `ucrtbase.dll` from the same Toolkit directory, so this came from the machine before the reformat, not from a PROJECT-02 recipe change.

PyInstaller 6.22.3 reads each binary's import table and looks for a file of that exact name. On Windows it looks in the calling binary's directory and the extra search directories, then in every directory on `PATH`. The log line `Extra DLL search directories (PATH): []` means the imported Python packages added no directories. It is not the process `PATH`.

Those 40 names are on PyInstaller's Windows include list. A resolved file is collected. The comment in `dylib.py` says they need not be bundled when the target is Windows 10 or later, because the Universal CRT is an operating-system component, and Windows prefers the system copy. On Windows 10 and later, a missing `api-ms-win-*.dll` does not produce a warning.

What the shipped binaries actually import is narrower than those 40 files. Their import tables name 14 API sets: `api-ms-win-core-path-l1-1-0.dll` and 13 `api-ms-win-crt-*.dll` names. They do not name `ucrtbase.dll`. On this computer those 14 names are not files in `System32`, and resolving two of them (`api-ms-win-core-console-l1-1-0.dll` and `api-ms-win-crt-runtime-l1-1-0.dll`) returns no file. `ucrtbase.dll` does resolve, to `C:\WINDOWS\system32\ucrtbase.dll`, but nothing in the final import tables asks for that filename, so it is not collected.

The other 26 omitted DLL names were dependencies of the Toolkit copies. Once PyInstaller had opened a Toolkit forwarder, it searched that directory first and collected the forwarders stored beside it, including the Toolkit's `ucrtbase.dll`. With the Toolkit gone, that walk never starts.

The two retained files whose hashes differ are not the missing DLLs.

- `base_library.zip` has the same 152 members in both builds. Compared by name, the uncompressed contents, checksums, sizes, and dates match. The members are stored in a different order, and that changes the zip file hash.
- `project02_v1.0.0.exe` is the same size in both builds (2,500,811 bytes). The embedded application package is byte-identical. Nine bytes in the bootloader prefix differ: the COFF timestamp, a second copy of that timestamp, and the PE checksum. The timestamps are 2026-11-28 17:48:24 and 2026-12-02 07:11:12. The final timestamp matches this build.

## 2. Runtime requirements

The executable is a 64-bit AMD64 image (PE machine `0x8664`), built with CPython 3.15.2 and PyInstaller 6.22.3 as an onedir application.

Shipped beside the executable: `python315.dll`, `VCRUNTIME140.dll`, `VCRUNTIME140_1.dll`, `libcrypto-3.dll`, `libssl-3.dll`, `libffi-8.dll`, and the extension modules named in the manifest.

Declared imports that are real files in `C:\WINDOWS\System32` on this computer, and are not shipped: `kernel32.dll`, `advapi32.dll`, `user32.dll`, `ws2_32.dll`, `bcrypt.dll`, `crypt32.dll`, `iphlpapi.dll`, `ole32.dll`, `oleaut32.dll`, `rpcrt4.dll`, `propsys.dll`, `version.dll`.

Declared imports that are API-set names, not files in `System32`: the 14 names above. Windows resolves those names. The Universal CRT implementation observed here is `C:\WINDOWS\System32\ucrtbase.dll`.

A poll of loaded modules is not a complete loader trace, because the process can exit between samples. Across polls of the copied program, the operating-system files actually mapped included `ntdll.dll`, `KERNEL32.DLL`, `KERNELBASE.dll`, `ucrtbase.dll`, `msvcp_win.dll`, `msvcrt.dll`, `ADVAPI32.dll`, `RPCRT4.dll`, `sechost.dll`, `USER32.dll`, `GDI32.dll`, `gdi32full.dll`, `IMM32.DLL`, and `win32u.dll`, all from `C:\WINDOWS\System32`. One fit-set run was sampled while the Python modules were mapped. Those came from the copied artifact: `python315.dll`, `VCRUNTIME140.dll`, `libffi-8.dll`, `_bz2.pyd`, `_ctypes.pyd`, `_lzma.pyd`, and `_zstd.pyd`. No `api-ms-win-*.dll` file was mapped.

This was run on Windows 11, version 10.0.26300, 64-bit. It was not run on another computer, on Windows 10, or on a 32-bit or ARM installation. The result does not establish that every Windows installation can run it.

## 3. Same-computer isolation

The version folder was copied to a temporary directory outside the repository. `verify_artifact` reported 0 findings before the runs. The copy was then executed with `PATH` set to `C:\WINDOWS\System32;C:\WINDOWS` and without `PYTHONPATH` or `VIRTUAL_ENV`. `where python` in that environment did not find Python. The working directory was the temporary directory.

| Run | Exit | Result |
| --- | --- | --- |
| fit-set, the X-SET request | 0 | payload matched the source program; producer artifact version 1.0.0 |
| skeleton, the X-SKEL-GAP request | 0 | payload matched the source program; producer artifact version 1.0.0 |
| fit-rows, the X-FIT-ORDER request | 0 | payload matched the source program; producer artifact version 1.0.0 |
| fit-set, a float in a point | 2 | the error document contains UnsupportedInput |
| no arguments | 2 | the usage line |

The source program was used only as the oracle for the three result payloads. The executable itself was not launched through the virtual environment.

After the runs, `verify_artifact` again reported 0 findings for the copy and for the original. The copy's 23 files (the manifest plus the 22 listed files) matched the original bytes. The temporary copy was then deleted.

## 4. Portability limits

No second Windows computer was available. The executable was not tested on Windows 10, Windows Server, 32-bit Windows, or ARM Windows. It depends on this operating system's API-set loader and on system libraries in `C:\WINDOWS\System32`, including `ucrtbase.dll`. Those API sets and the system Universal CRT are the Windows 10 and later arrangement. That arrangement was not re-tested on Windows 10 here.

## 5. Fingerprints

Unchanged before the copy, after the isolated runs, and after the copy was deleted:

- `project02_v1.0.0.exe`: `fa9799fab0038078d956b339a003b61ec7e480b39422e6c47b758ca681ba1010`
- `manifest.json`: `52ee92bad2c9fb9de5f4661db65ff9344632713fb53a0b09cf0af8424969b9e4`

The copied executable and its manifest had those same two hashes after the runs. The version folder is 23 files and 21,932,483 bytes, which is the manifest plus the 22 files it lists.

## 6. Recommendation

Accept the existing 22-file artifact. The 40 omitted files are API-set forwarders and a second copy of the Universal CRT that PyInstaller collected from the Windows Performance Toolkit while that toolkit was installed. They are not the implementation Windows loads. This computer ran the complete copied artifact without them, outside the development environment.

No further release-evidence revision is required. The proposed records already describe this 22-file artifact, and their hashes do not change. This report is kept beside those records and does not replace the proposed index.
