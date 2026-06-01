from __future__ import annotations

import unittest

from review_sentinel.checks import analyze_review, summarize_tests
from review_sentinel.models import ChangedFile


class CheckTests(unittest.TestCase):
    def test_flags_security_sensitive_source_without_tests(self) -> None:
        report = analyze_review(
            (ChangedFile(path="src/auth/session.py", added=10, deleted=2),),
            "Ran 4 tests\nOK",
        )

        titles = {finding.title for finding in report.findings}
        self.assertIn("Security-sensitive files changed", titles)
        self.assertIn("Source changed without tests", titles)

    def test_dependency_change_is_flagged(self) -> None:
        report = analyze_review(
            (ChangedFile(path="requirements.txt", added=1, deleted=1),),
            "passed",
        )

        self.assertIn("Dependency surface changed", {finding.title for finding in report.findings})

    def test_test_log_summary_detects_failure(self) -> None:
        self.assertEqual(summarize_tests("FAILED tests/test_app.py"), "test log contains failures or errors")


if __name__ == "__main__":
    unittest.main()
