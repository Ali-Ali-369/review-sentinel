from __future__ import annotations

import re

from .models import ChangedFile, Finding, ReviewReport

DEPENDENCY_FILES = {
    "package.json",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "requirements.txt",
    "poetry.lock",
    "pyproject.toml",
    "Cargo.toml",
    "Cargo.lock",
    "go.mod",
    "go.sum",
}
TEST_PATH_MARKERS = ("/test/", "/tests/", "_test.", ".test.", ".spec.", "spec/")
SECURITY_PATH_TERMS = ("auth", "crypto", "secret", "token", "permission", "sandbox", "network")
MIGRATION_TERMS = ("migration", "migrations", "schema")
GENERATED_TERMS = ("generated", "vendor/", "dist/", "build/")


def analyze_review(files: tuple[ChangedFile, ...], test_log: str | None = None) -> ReviewReport:
    findings: list[Finding] = []
    source_files = tuple(file for file in files if _is_source_file(file))
    test_files = tuple(file for file in files if _is_test_file(file))

    high_churn = tuple(file.path for file in files if file.churn >= 250)
    if high_churn:
        findings.append(
            Finding(
                severity="high",
                title="High-churn files need focused review",
                detail="Large patches are harder to audit. Ask for a summary, split, or targeted walkthrough.",
                files=high_churn,
            )
        )

    dependency_files = tuple(file.path for file in files if _basename(file.path) in DEPENDENCY_FILES)
    if dependency_files:
        findings.append(
            Finding(
                severity="medium",
                title="Dependency surface changed",
                detail="Verify changelogs, lockfiles, licenses, and supply-chain impact before merging.",
                files=dependency_files,
            )
        )

    if source_files and not test_files:
        findings.append(
            Finding(
                severity="medium",
                title="Source changed without tests",
                detail="Request test evidence or explain why this change is covered by existing tests.",
                files=tuple(file.path for file in source_files),
            )
        )

    security_files = tuple(file.path for file in files if _contains_any(file.path.lower(), SECURITY_PATH_TERMS))
    if security_files:
        findings.append(
            Finding(
                severity="high",
                title="Security-sensitive files changed",
                detail="Review trust boundaries, credential handling, authorization, and failure modes carefully.",
                files=security_files,
            )
        )

    migrations = tuple(file.path for file in files if _contains_any(file.path.lower(), MIGRATION_TERMS))
    if migrations:
        findings.append(
            Finding(
                severity="medium",
                title="Migration or schema change",
                detail="Confirm rollback behavior, deploy order, and compatibility with existing data.",
                files=migrations,
            )
        )

    generated = tuple(file.path for file in files if _contains_any(file.path.lower(), GENERATED_TERMS))
    if generated:
        findings.append(
            Finding(
                severity="low",
                title="Generated or vendored files changed",
                detail="Confirm the source change and generation command are documented.",
                files=generated,
            )
        )

    test_summary = summarize_tests(test_log)
    if test_log is None:
        findings.append(
            Finding(
                severity="medium",
                title="No test log provided",
                detail="Ask the contributor to attach relevant local or CI output.",
            )
        )
    elif test_summary != "tests appear to pass":
        findings.append(
            Finding(
                severity="high",
                title="Test evidence needs attention",
                detail=test_summary,
            )
        )

    return ReviewReport(files=files, findings=tuple(findings), test_summary=test_summary)


def summarize_tests(test_log: str | None) -> str:
    if test_log is None:
        return "no test log provided"
    normalized = test_log.lower()
    if re.search(r"\b(failed|failure|error|traceback|panic)\b", normalized):
        return "test log contains failures or errors"
    if re.search(r"\b(pass|passed|ok|success)\b", normalized):
        return "tests appear to pass"
    return "test log did not contain a clear pass/fail signal"


def _is_source_file(file: ChangedFile) -> bool:
    return file.extension in {"py", "js", "ts", "tsx", "jsx", "rs", "go", "java", "rb", "php", "cs"}


def _is_test_file(file: ChangedFile) -> bool:
    path = f"/{file.path.lower()}"
    return any(marker in path for marker in TEST_PATH_MARKERS)


def _basename(path: str) -> str:
    return path.rsplit("/", 1)[-1]


def _contains_any(text: str, terms: tuple[str, ...]) -> bool:
    return any(term in text for term in terms)
