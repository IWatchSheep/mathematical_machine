"""Safe relative paths for manifests (stage 1).

A manifest path is a relative POSIX path made of plain names separated by
"/". It may not be absolute, contain "." or ".." parts, backslashes, drive
letters, colons, empty parts or control characters, so that it can never
point outside the folder it is relative to, on Windows or POSIX.

Links: every component of an ORIGINAL path below a trusted root is checked
for symbolic links, Windows junctions and other reparse points BEFORE the
path is resolved (review 8, R1). The root itself is trusted: whoever
supplies artifacts_root vouches for it (it may itself be a link).
"""

import os
import pathlib
import re
import stat

from .errors import ManifestError

_FORBIDDEN = re.compile(r'[\\:*?"<>|\x00-\x1f]')
# Names Windows treats as devices, with or without an extension.
_WINDOWS_DEVICES = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)),
                    *(f"LPT{i}" for i in range(1, 10))}
_REPARSE = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)


def check_relative_path(text, what="path"):
    """Return text if it is a safe relative manifest path, else raise ManifestError."""
    if not isinstance(text, str) or not text:
        raise ManifestError(f"{what} must be a non-empty string")
    if text.startswith("/") or _FORBIDDEN.search(text):
        raise ManifestError(f"{what} {text!r} is not a safe relative path")
    parts = text.split("/")
    for part in parts:
        if part in ("", ".", ".."):
            raise ManifestError(f"{what} {text!r} has an empty, '.' or '..' part")
        if part != part.strip() or part.endswith("."):
            raise ManifestError(f"{what} {text!r} has a part with leading/trailing spaces or a trailing dot")
        if part.split(".")[0].upper() in _WINDOWS_DEVICES:
            raise ManifestError(f"{what} {text!r} uses a reserved device name")
    return text


def is_link_like(path):
    """True for a symbolic link, a Windows junction or any other reparse point.

    Uses lstat, so the entry itself is examined, never what it points to.
    A path that does not exist is not link-like (other checks report it).
    """
    try:
        st = os.lstat(path)
    except FileNotFoundError:
        return False
    if stat.S_ISLNK(st.st_mode):
        return True
    if getattr(st, "st_file_attributes", 0) & _REPARSE:
        return True
    is_junction = getattr(pathlib.Path(path), "is_junction", None)
    return bool(is_junction and is_junction())


def find_link(root, relative):
    """The first link-like component of root/relative (as a relative path), or None.

    Checked on the original, unresolved path, component by component.
    """
    check_relative_path(relative)
    current = pathlib.Path(root)
    walked = []
    for part in relative.split("/"):
        current = current / part
        walked.append(part)
        if is_link_like(current):
            return "/".join(walked)
    return None


def resolve_inside(root, relative, what="path"):
    """root / relative: no link-like component, and still inside root after resolving."""
    check_relative_path(relative, what)
    link = find_link(root, relative)
    if link is not None:
        raise ManifestError(f"{what} {relative!r} passes through a link or junction at {link!r}")
    root = pathlib.Path(root).resolve()
    target = (root / pathlib.PurePosixPath(relative)).resolve()
    if target != root and root not in target.parents:
        raise ManifestError(f"{what} {relative!r} resolves outside its folder")
    return target
