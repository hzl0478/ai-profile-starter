# 增量记忆投递箱 (`02-memory/inbox/`)

用于多端并发协作时的安全增量写入，避免不同 AI 客户端或设备互相覆盖同一核心文档。

## 命名与格式规范
- 文件名：`YYYY-MM-DD-<short-topic>.md`
- 原则：只新建独立文件，不覆盖已有汇总文件；严格遵守隐私红线。

```markdown
# YYYY-MM-DD <主题>
- 来源平台：<ChatGPT / Claude / Codex / DeepSeek / Mobile>
- 建议归档去向：<active-projects.md / ...>

## 核心结论
- ...

## 下一步待办
- ...
```
