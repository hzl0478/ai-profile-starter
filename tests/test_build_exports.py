import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_exports


class BuildExportsTests(unittest.TestCase):
    def _make_repo(self, tmp: Path, profile: str, prefs: str) -> Path:
        core = tmp / "00-core"
        core.mkdir(parents=True, exist_ok=True)
        (core / "profile.md").write_text(profile, encoding="utf-8", newline="\r\n")
        (core / "preferences.md").write_text(prefs, encoding="utf-8", newline="\r\n")
        return tmp

    def test_builds_lf_normalized_prompt_within_budgets(self):
        with tempfile.TemporaryDirectory() as d:
            root = self._make_repo(
                Path(d),
                "# 档案\n我是 Alice，研究系统架构。\n",
                "# 偏好\n结论先行，去 AI 味。\n",
            )
            output = build_exports.build_web_prompt(root)
            self.assertNotIn("\r", output)
            self.assertIn("Alice", output)
            self.assertIn("结论先行", output)
            self.assertLessEqual(build_exports.count_effective_words(output), 1000)
            self.assertLessEqual(len(output), 1500)

    def test_raises_when_core_file_missing(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                build_exports.build_web_prompt(Path(d))

    def test_raises_when_core_exceeds_900_effective_words(self):
        with tempfile.TemporaryDirectory() as d:
            root = self._make_repo(Path(d), "字" * 500, "词" * 405)
            with self.assertRaises(ValueError):
                build_exports.build_web_prompt(root)

    def test_raises_when_output_exceeds_1500_chars_even_under_word_limit(self):
        with tempfile.TemporaryDirectory() as d:
            long_ascii = " ".join(["architecture"] * 130)
            root = self._make_repo(Path(d), long_ascii, "简洁中文回复。")
            with self.assertRaises(ValueError):
                build_exports.build_web_prompt(root)

    def test_cli_writes_file_and_check_mode_detects_drift(self):
        with tempfile.TemporaryDirectory() as d:
            root = self._make_repo(Path(d), "我是 Alice。", "简体中文优先。")
            self.assertEqual(build_exports.main(["--repo-root", str(root)]), 0)
            out_path = root / "exports" / "web-chat-prompt.md"
            self.assertTrue(out_path.exists())
            self.assertEqual(build_exports.main(["--repo-root", str(root), "--check"]), 0)
            out_path.write_text("stale content", encoding="utf-8")
            self.assertNotEqual(build_exports.main(["--repo-root", str(root), "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
