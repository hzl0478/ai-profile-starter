# AI Profile Starter (`ai-profile-starter`)

> A privacy-first, plain-Markdown template for building your own **cross-AI, cross-platform personal profile & knowledge base** — compatible with coding agents (Antigravity, Codex, Claude Code, Cursor) and web/mobile chats (ChatGPT, Claude, DeepSeek, Gemini, Kimi).
>
> 一套**隐私优先、纯 Markdown 驱动**的跨 AI 个人档案与长期记忆库开源模板：用 GitHub 私有仓库掌控个人数据主权，同时解决「换 AI 重复自我介绍」「上下文太长费 Token」「多端写入冲突」与「隐私误泄露」四个痛点。

---

## Why This Architecture / 核心设计思路

1. **Layered Context Loading（分层按需读取，省 Token）**：
   - `00-core/` 常驻层严格控制在 **900 字以内**，所有 AI 启动必读；
   - `01-rules/` 与 `02-memory/` 通过 `INDEX.md` 按需加载，避免每次对话塞入无关历史。
2. **Single Source of Truth + Auto Export（单源头 + 自动生成速贴版）**：
   - 根目录 `AGENTS.md` / `CLAUDE.md` 只做路由指引，不硬拷贝规则；
   - `scripts/build_exports.py`（纯 Python 标准库）自动将 `00-core/` 拼装为 `exports/web-chat-prompt.md`，硬校验 **<= 1000 中文字且 <= 1500 字符**（适配 ChatGPT Custom Instructions 上限）。
3. **Conflict-Free Multi-Device Memory (`02-memory/inbox/`)**：
   - 远端/跨设备 Agent 新增记忆一律只新建独立文件到 `02-memory/inbox/YYYY-MM-DD-<topic>.md`，不并发覆写核心文件，定期由主力端归档合并。
4. **Out-of-Repo L3 Privacy Gate（外置黑名单脱敏防线）**：
   - `scripts/check_privacy.py` 仅内置通用密钥/证件正则，个人敏感词保存在**仓库外部的纯本地黑名单**，防止自检脚本反向泄密。

---

## Repository Structure / 目录结构

```text
ai-profile-starter/
├── README.md                    # Project overview (EN / ZH)
├── AGENTS.md                    # Entrypoint for Antigravity / Codex / generic agents
├── CLAUDE.md                    # Entrypoint for Claude Code
├── 00-core/                     # Always-on core context (<= 900 words total)
│   ├── profile.md               # Who you are, domain, tools, goals (alias-based)
│   └── preferences.md           # Core cross-AI interaction rules
├── 01-rules/                    # On-demand detailed rules (no overlap with 00-core/)
│   ├── delivery-standards.md    # Formatting standards for docs, reports, slides, code
│   ├── privacy-redlines.md      # 5 redlines + L1/L2/L3 isolation boundaries
│   └── platform-notes.md        # Multi-platform workflow & conflict prevention
├── 02-memory/                   # On-demand long-term memory
│   ├── INDEX.md                 # One-line directory index
│   ├── active-projects.md       # Ongoing projects & next steps
│   └── inbox/                   # Append-only dropbox for remote/secondary agents
├── 03-workflows/                # Reusable prompts & cross-AI handoff template
│   └── session-handoff.md
├── exports/
│   └── web-chat-prompt.md       # Auto-generated single-file prompt for web/mobile AI
├── scripts/
│   ├── build_exports.py         # Zero-dependency prompt builder & budget checker
│   ├── check_privacy.py         # Redline & external L3 blacklist scanner
│   └── blacklist.example.json   # Empty schema example (copy OUTSIDE your repo!)
├── tests/                       # Standard-library unittest suite
└── docs/
    └── setup-guide.md           # Bilingual Fine-grained PAT & multi-AI onboarding guide
```

---

## Quick Start / 五分钟上手

1. **Create a Private Repo / 创建私有仓库**：Click **Fork** or copy this template into a **Private** repository named `personal-ai-profile` (never store your real personal profile in a Public repo!).
2. **Fill `00-core/` / 填写核心档案**：Edit `00-core/profile.md` and `00-core/preferences.md` using aliases/placeholders for sensitive identities.
3. **Create an Out-of-Repo Blacklist / 建立仓外本地黑名单**：Copy `scripts/blacklist.example.json` to a path **outside** all Git repos (e.g., `~/.privacy-blacklist.local.json`) and list your real name, student/employee ID, and confidential keywords.
4. **Build & Verify / 生成速贴版并跑隐私自检**：
   ```bash
   python scripts/build_exports.py
   python scripts/check_privacy.py --target . --mode private --blacklist ~/.privacy-blacklist.local.json --require-blacklist
   python -m unittest discover -s tests -v
   ```
5. **Connect Your AIs / 接入各路 AI**：Follow [docs/setup-guide.md](docs/setup-guide.md) to paste `exports/web-chat-prompt.md` into web chats or configure a single-repo GitHub Fine-grained PAT for coding agents.

---

## License

MIT — feel free to adapt for your own personal knowledge workflow.
