from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ChangedFile:
    path: str
    added: int = 0
    deleted: int = 0
    binary: bool = False

    @property
    def churn(self) -> int:
        return self.added + self.deleted

    @property
    def extension(self) -> str:
        if "." not in self.path:
            return ""
        return self.path.rsplit(".", 1)[-1].lower()


@dataclass(frozen=True)
class Finding:
    severity: str
    title: str
    detail: str
    files: tuple[str, ...] = ()


@dataclass(frozen=True)
class ReviewReport:
    files: tuple[ChangedFile, ...]
    findings: tuple[Finding, ...]
    test_summary: str
    metadata: dict[str, str] = field(default_factory=dict)
