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

    def test_scans_dotenv_and_flags_private_key_files(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / ".env").write_text(
                "TOKEN=ghp_1234567890abcdef1234567890abcdef1234\n",
                encoding="utf-8",
            )
            (root / ".env.local").write_text("SECRET=sk-1234567890abcdef1234567890\n", encoding="utf-8")
            (root / "server.pem").write_text("dummy", encoding="utf-8")
            (root / "id_rsa").write_text("dummy", encoding="utf-8")
            findings = check_privacy.scan_directory(root, mode="private")
            by_path = {(f.path, f.rule) for f in findings}
            self.assertIn((".env", "secret_token"), by_path)
            self.assertIn((".env.local", "secret_token"), by_path)
            self.assertIn(("server.pem", "sensitive_file"), by_path)
            self.assertIn(("id_rsa", "sensitive_file"), by_path)

    def test_redacts_all_secrets_on_same_line_in_snippet(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            repo = tmp / "repo"
            repo.mkdir()
            (repo / "multi.md").write_text(
                "prefix ALPHA_SECRET middle BETA_SECRET suffix ALPHA_SECRET\n",
                encoding="utf-8",
            )
            bl = tmp / "bl.json"
            bl.write_text(
                json.dumps({"common": ["ALPHA_SECRET", "BETA_SECRET"], "public_only": []}),
                encoding="utf-8",
            )
            findings = check_privacy.scan_directory(
                repo, mode="private", blacklist_path=bl, require_blacklist=True
            )
            self.assertGreaterEqual(len(findings), 2)
            for item in findings:
                self.assertNotIn("ALPHA_SECRET", item.snippet)
                self.assertNotIn("BETA_SECRET", item.snippet)

    def test_detects_double_escaped_windows_paths(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            repo = tmp / "repo"
            repo.mkdir()
            (repo / "config.json").write_text(
                '{"path": "C:\\\\Users\\\\TestUser\\\\notes.md"}\n',
                encoding="utf-8",
            )
            bl = tmp / "bl.json"
            bl.write_text(
                json.dumps({"common": [], "public_only": ["Users\\TestUser", "C:\\Users\\"]}),
                encoding="utf-8",
            )
            findings = check_privacy.scan_directory(
                repo, mode="public", blacklist_path=bl, require_blacklist=True
            )
            self.assertTrue(any(f.rule == "blacklist:public_only" for f in findings))
            for item in findings:
                self.assertNotIn("TestUser", item.snippet)

    def test_detects_contextual_student_id_and_all_github_token_prefixes(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "extra.md").write_text(
                "学号：262040999\n"
                "t1=ghs_1234567890abcdef1234567890abcdef1234\n"
                "t2=ghu_1234567890abcdef1234567890abcdef1234\n"
                "t3=ghr_1234567890abcdef1234567890abcdef1234\n",
                encoding="utf-8",
            )
            findings = check_privacy.scan_directory(root, mode="private")
            rules = [f.rule for f in findings]
            self.assertIn("student_id", rules)
            self.assertEqual(rules.count("secret_token"), 3)


if __name__ == "__main__":
    unittest.main()
