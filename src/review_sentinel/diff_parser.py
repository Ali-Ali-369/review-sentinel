from __future__ import annotations

from collections import OrderedDict

from .models import ChangedFile


def parse_unified_diff(text: str) -> tuple[ChangedFile, ...]:
    files: OrderedDict[str, dict[str, int | bool]] = OrderedDict()
    current_path: str | None = None

    for line in text.splitlines():
        if line.startswith("diff --git "):
            current_path = _path_from_diff_header(line)
            files.setdefault(current_path, {"added": 0, "deleted": 0, "binary": False})
            continue

        if line.startswith("+++ "):
            path = _normalize_marker_path(line[4:])
            if path != "/dev/null":
                current_path = path
                files.setdefault(current_path, {"added": 0, "deleted": 0, "binary": False})
            continue

        if current_path is None:
            continue

        if line.startswith("Binary files ") or line.startswith("GIT binary patch"):
            files[current_path]["binary"] = True
        elif line.startswith("+") and not line.startswith("+++"):
            files[current_path]["added"] = int(files[current_path]["added"]) + 1
        elif line.startswith("-") and not line.startswith("---"):
            files[current_path]["deleted"] = int(files[current_path]["deleted"]) + 1

    return tuple(
        ChangedFile(
            path=path,
            added=int(values["added"]),
            deleted=int(values["deleted"]),
            binary=bool(values["binary"]),
        )
        for path, values in files.items()
    )


def _path_from_diff_header(line: str) -> str:
    parts = line.split()
    if len(parts) >= 4:
        return _strip_prefix(parts[3])
    return "unknown"


def _normalize_marker_path(raw: str) -> str:
    path = raw.split("\t", 1)[0].strip()
    return _strip_prefix(path)


def _strip_prefix(path: str) -> str:
    if path.startswith("a/") or path.startswith("b/"):
        return path[2:]
    return path
