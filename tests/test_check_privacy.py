import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_privacy


class CheckPrivacyTests(unittest.TestCase):
    def test_detects_tokens_and_id_patterns(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "leak.md").write_text(
                "token=ghp_1234567890abcdef1234567890abcdef1234\n"
                "phone=13812345678\n"
                "id=330102200001011234\n",
                encoding="utf-8",
            )
            findings = check_privacy.scan_directory(root, mode="private")
            rules = {f.rule for f in findings}
            self.assertIn("secret_token", rules)
            self.assertIn("cn_phone", rules)
            self.assertIn("cn_id_card", rules)

    def test_distinguishes_private_and_public_blacklist_terms(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            repo = tmp / "repo"
            repo.mkdir()
            (repo / "note.md").write_text(
                "就读于某测试大学，联系人测试姓名。\n",
                encoding="utf-8",
            )
            bl = tmp / "bl.json"
            bl.write_text(
                json.dumps(
                    {"common": ["测试姓名"], "public_only": ["某测试大学"]},
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            priv_findings = check_privacy.scan_directory(
                repo, mode="private", blacklist_path=bl, require_blacklist=True
            )
            pub_findings = check_privacy.scan_directory(
                repo, mode="public", blacklist_path=bl, require_blacklist=True
            )
            self.assertEqual([f.rule for f in priv_findings], ["blacklist:common"])
            self.assertEqual(
                {f.rule for f in pub_findings},
                {"blacklist:common", "blacklist:public_only"},
            )

    def test_require_blacklist_fails_when_missing(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "ok.md").write_text("clean content\n", encoding="utf-8")
            code = check_privacy.main(
                [
                    "--target",
                    str(root),
                    "--blacklist",
                    str(root / "missing.json"),
                    "--require-blacklist",
                ]
            )
            self.assertEqual(code, 2)

    def test_skips_scanner_script_and_example_blacklist_false_positives(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "scripts").mkdir()
            (root / "scripts" / "check_privacy.py").write_text(
                "PREFIX = 'ghp_1234567890abcdef1234567890abcdef1234'\n",
                encoding="utf-8",
            )
            (root / "scripts" / "blacklist.example.json").write_text(
                '{"common": [], "public_only": []}\n',
                encoding="utf-8",
            )
            (root / "tests").mkdir()
            (root / "tests" / "test_check_privacy.py").write_text(
                "DUMMY = 'ghp_1234567890abcdef1234567890abcdef1234'\n",
                encoding="utf-8",
            )
            findings = check_privacy.scan_directory(root, mode="public")
            self.assertEqual(findings, [])


if __name__ == "__main__":
    unittest.main()
