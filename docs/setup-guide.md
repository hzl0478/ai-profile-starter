# Setup & Multi-AI Onboarding Guide / 多平台接入实操指南

## 1. Web & Mobile AI (Zero Setup / 网页与手机端零门槛接入)

1. Run `python scripts/build_exports.py` to generate `exports/web-chat-prompt.md` (automatically enforced to `<= 1000` effective words and `<= 1500` total UTF-8 characters).
2. Paste its full contents into:
   - **ChatGPT**: `Settings -> Personalization -> Custom Instructions` (fits the 1500-char limit) or Project Instructions.
   - **Claude**: `Project -> Project Instructions`.
   - **DeepSeek / Gemini / Kimi / Mobile Apps**: Paste as the first message of a new topic thread.
3. At the end of a valuable conversation, use `03-workflows/session-handoff.md` and save the summary as a new file under `02-memory/inbox/` via GitHub Web UI.

---

## 2. Coding Agents via GitHub Fine-grained PAT (Least Privilege / 最小权限接入)

1. Open GitHub **Settings -> Developer settings -> Personal access tokens -> Fine-grained tokens -> Generate new token**.
2. Set a clear token name (e.g., `ai-profile-agent`) and a reasonable expiration (e.g., 90 days).
3. Under **Repository access**, select **Only select repositories** and choose **ONLY** your private `personal-ai-profile` repo.
4. Under **Permissions -> Repository permissions**, set **Contents** to **Read and write**; leave all other permissions as **No access**.
5. Store the generated token strictly inside your local agent configuration or environment variable — **never** commit it to any repository or paste it into public chat logs.
6. Instruct the agent: `Read AGENTS.md at the root of personal-ai-profile and follow its layered loading and inbox/ write protocol.`

---

## 3. Out-of-Repo Privacy Blacklist Setup / 外置 L3 黑名单配置

Never hardcode personal names, IDs, or confidential keywords inside the repository.

1. Copy `scripts/blacklist.example.json` to a location **outside** all synced Git repositories (e.g. `~/.privacy-blacklist.local.json`).
2. Populate:
   - `common`: terms forbidden in **both** private and public repos (real name, ID numbers, confidential project/organization names, personal email).
   - `public_only`: extra terms forbidden in public repos (local OS username paths, institution-specific internal strings).
3. Run the verification gate before every push:
   ```bash
   python scripts/build_exports.py --check
   python scripts/check_privacy.py --target . --mode private --blacklist ~/.privacy-blacklist.local.json --require-blacklist
   python -m unittest discover -s tests -v
   ```

---

## 4. Backup Against Account Risk / 防账号风控与本地镜像

Because everything is plain Markdown:
- Keep a synchronized local mirror on your workstation (works seamlessly with Obsidian or any Markdown editor).
- Optionally mirror your private repo to a secondary Git host or encrypted cloud drive so your digital brain never depends on a single provider.
