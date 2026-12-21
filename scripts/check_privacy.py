#!/usr/bin/env python3
"""Privacy and secret redline scanner for L1 public and L2 private repositories."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

TEXT_EXTENSIONS = {
    ".md",
    ".txt",
    ".py",
    ".json",
    ".yml",
    ".yaml",
    ".toml",
    ".ini",
    ".cfg",
    ".sh",
    ".ps1",
    ".v",
    ".sv",
    ".csv",
}

SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules"}

SKIP_SUFFIXES = (
    "scripts/check_privacy.py",
    "scripts/blacklist.example.json",
    "tests/test_check_privacy.py",
)

BUILTIN_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "secret_token",
        re.compile(
            r"\b(?:ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|gho_[A-Za-z0-9]{20,}|"
            r"sk-[A-Za-z0-9_-]{20,}|AIza[0-9A-Za-z_-]{30,}|AKIA[0-9A-Z]{16})\b"
        ),
    ),
    (
        "cn_id_card",
        re.compile(r"(?<!\d)[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx](?!\d)"),
    ),
    (
        "cn_phone",
        re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)"),
    ),
    (
        "bank_card",
        re.compile(r"(?<!\d)(?:62\d{14,17}|4\d{15}|5[1-5]\d{14})(?!\d)"),
    ),
]


@dataclass(frozen=True)
class PrivacyFinding:
    path: str
    line: int
    rule: str
    snippet: str


def load_blacklist(path: Path) -> dict[str, list[str]]:
    """Load an out-of-repo local JSON blacklist with 'common' and 'public_only' lists."""
    if not path.is_file():
        raise FileNotFoundError(f"Blacklist file not found: {path}")

    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("Blacklist JSON root must be an object.")

    result: dict[str, list[str]] = {"common": [], "public_only": []}
    for key in ("common", "public_only"):
        entries = raw.get(key, [])
        if not isinstance(entries, list) or not all(isinstance(x, str) for x in entries):
            raise ValueError(f"Blacklist key '{key}' must be a list of strings.")
        result[key] = [x.strip() for x in entries if x.strip()]
    return result


def _should_skip_file(rel_posix: str) -> bool:
    for suffix in SKIP_SUFFIXES:
        if rel_posix == suffix or rel_posix.endswith("/" + suffix):
            return True
    return False


def _mask_snippet(line_text: str, start: int, end: int) -> str:
    masked = line_text[:start] + "[REDACTED]" + line_text[end:]
    compact = " ".join(masked.strip().split())
    return compact[:120]


def scan_directory(
    target_dir: Path,
    mode: str = "private",
    blacklist_path: Path | None = None,
    require_blacklist: bool = False,
) -> list[PrivacyFinding]:
    """Scan all text files under target_dir for secret patterns and local blacklist terms."""
    if mode not in ("private", "public"):
        raise ValueError(f"Unsupported mode: {mode}")

    target_dir = target_dir.resolve()
    if not target_dir.is_dir():
        raise FileNotFoundError(f"Target directory not found: {target_dir}")

    blacklist = {"common": [], "public_only": []}
    if blacklist_path is not None:
        if blacklist_path.is_file():
            blacklist = load_blacklist(blacklist_path)
        elif require_blacklist:
            raise FileNotFoundError(f"Required blacklist file not found: {blacklist_path}")
    elif require_blacklist:
        raise FileNotFoundError("Required blacklist path was not provided.")

    term_checks: list[tuple[str, str]] = [
        ("blacklist:common", term.lower()) for term in blacklist["common"]
    ]
    if mode == "public":
        term_checks.extend(
            ("blacklist:public_only", term.lower()) for term in blacklist["public_only"]
        )

    findings: list[PrivacyFinding] = []
    for path in sorted(target_dir.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(target_dir).parts):
            continue
        if path.suffix.lower() not in TEXT_EXTENSIONS:
            continue

        rel_posix = path.relative_to(target_dir).as_posix()
        if _should_skip_file(rel_posix):
            continue

        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        for line_no, raw_line in enumerate(content.splitlines(), start=1):
            for rule_name, pattern in BUILTIN_PATTERNS:
                match = pattern.search(raw_line)
                if match:
                    findings.append(
                        PrivacyFinding(
                            path=rel_posix,
                            line=line_no,
                            rule=rule_name,
                            snippet=_mask_snippet(raw_line, match.start(), match.end()),
                        )
                    )

            lower_line = raw_line.lower()
            for rule_name, lowered_term in term_checks:
                idx = lower_line.find(lowered_term)
                if idx != -1:
                    findings.append(
                        PrivacyFinding(
                            path=rel_posix,
                            line=line_no,
                            rule=rule_name,
                            snippet=_mask_snippet(raw_line, idx, idx + len(lowered_term)),
                        )
                    )

    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Scan repository directory against built-in redlines and out-of-repo L3 blacklist."
    )
    parser.add_argument(
        "--target",
        type=Path,
        required=True,
        help="Target directory to scan.",
    )
    parser.add_argument(
        "--mode",
        choices=("private", "public"),
        default="private",
        help="Scan strictness mode: private (L2) or public (L1).",
    )
    parser.add_argument(
        "--blacklist",
        type=Path,
        default=None,
        help="Path to out-of-repo local JSON blacklist.",
    )
    parser.add_argument(
        "--require-blacklist",
        action="store_true",
        help="Fail with exit code 2 if the blacklist file is missing.",
    )
    args = parser.parse_args(argv)

    try:
        findings = scan_directory(
            target_dir=args.target,
            mode=args.mode,
            blacklist_path=args.blacklist,
            require_blacklist=args.require_blacklist,
        )
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
        print(f"CONFIG ERROR: {exc}", file=sys.stderr)
        return 2

    if findings:
        print(f"FAILED: {len(findings)} privacy finding(s) in {args.target} (mode={args.mode})")
        for item in findings:
            print(f"  - {item.path}:{item.line} [{item.rule}] {item.snippet}")
        return 1

    print(f"OK: 0 findings in {args.target} (mode={args.mode})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
