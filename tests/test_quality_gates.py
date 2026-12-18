"""Unit tests for the public Spider Web quality-gate helpers."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.quality_gates import find_secret_markers, validate_markdown_text


class QualityGateTests(unittest.TestCase):
    def test_detects_github_token_pattern(self) -> None:
        self.assertTrue(find_secret_markers("token=ghp_" + "A" * 36))

    def test_does_not_flag_ordinary_documentation(self) -> None:
        self.assertEqual(find_secret_markers("Use a read-only public repository URL."), [])

    def test_detects_unclosed_markdown_fence(self) -> None:
        content = "\x60\x60\x60python\nprint('hello')\n"
        errors = validate_markdown_text(content, Path("docs/example.md"))
        self.assertTrue(any("unclosed Markdown code fence" in error for error in errors))

    def test_detects_missing_relative_markdown_link(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "README.md"
            errors = validate_markdown_text("[missing](docs/not-here.md)", source, root)
            self.assertTrue(any("missing local link target" in error for error in errors))

    def test_accepts_existing_relative_markdown_link(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "docs").mkdir()
            (root / "docs" / "guide.md").write_text("# Guide\n", encoding="utf-8")
            source = root / "README.md"
            errors = validate_markdown_text("[guide](docs/guide.md)", source, root)
            self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
