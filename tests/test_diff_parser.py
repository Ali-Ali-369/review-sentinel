from __future__ import annotations

import unittest

from review_sentinel.diff_parser import parse_unified_diff


class DiffParserTests(unittest.TestCase):
    def test_counts_added_and_deleted_lines_by_file(self) -> None:
        patch = """diff --git a/app.py b/app.py
--- a/app.py
+++ b/app.py
@@ -1,2 +1,2 @@
-old
+new
+extra
"""

        files = parse_unified_diff(patch)

        self.assertEqual(len(files), 1)
        self.assertEqual(files[0].path, "app.py")
        self.assertEqual(files[0].added, 2)
        self.assertEqual(files[0].deleted, 1)


if __name__ == "__main__":
    unittest.main()
