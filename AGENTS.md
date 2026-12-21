# Agent Entrypoint (`AGENTS.md`)

You are reading the personal AI profile repository of **`[Your Alias]`**. Follow this minimal loading and write-safety protocol:

## 1. Context Loading Order (Save Tokens)
1. **Always read first**:
   - `00-core/profile.md`
   - `00-core/preferences.md`
   - `02-memory/INDEX.md`
2. **Load on demand only** (do not bulk-load all memory files):
   - Detailed output formatting -> `01-rules/delivery-standards.md`
   - Privacy & redline boundaries -> `01-rules/privacy-redlines.md`
   - Platform conventions -> `01-rules/platform-notes.md`
   - Specific projects or domain notes -> open only the relevant file listed in `02-memory/INDEX.md`
   - Reusable workflows -> `03-workflows/`

## 2. Anti-Conflict Write Protocol
- **Single Source of Truth (SSOT)**: Your private GitHub repository (`main` branch).
- **Remote / Secondary Agents**:
  - May read any file.
  - When recording new memory or session outputs, **ONLY create a new file under `02-memory/inbox/YYYY-MM-DD-<topic>.md`**.
  - Do **NOT** directly overwrite `00-core/*`, `01-rules/*`, or consolidated files in `02-memory/`.
- **Primary Workstation Agent**:
  - Pull or inspect remote `main` and `02-memory/inbox/` before pushing updates.
  - After editing `00-core/*`, run `scripts/build_exports.py` to refresh `exports/web-chat-prompt.md`.
  - Before every push, run `python scripts/check_privacy.py --target . --mode private --blacklist "<path-to-local-blacklist.json>" --require-blacklist`.

## 3. Hard Privacy Rule
Never write passwords, API keys/PATs, ID/bank numbers, others' private data, or confidential work materials into this repository. Follow `01-rules/privacy-redlines.md`.
