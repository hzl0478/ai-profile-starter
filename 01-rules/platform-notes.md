# 多平台分工与同步防冲突约定

## 1. 单一主源（SSOT）与本地防风控备份
- 以私有 GitHub 仓库的 `main` 分支作为跨设备主源；
- 在主力电脑保留一份完整本地镜像（并可定期同步到网盘或第二私有 Git 服务），防止单一平台账号异常导致数据丢失。

## 2. 防并发覆盖写入约定
- **主力端**：修改并推送前，先检查远端 `main` 分支最新提交与 `02-memory/inbox/`，把其他设备投递的记忆拉回本地后再提交。
- **跨设备 Agent**：通过单仓最小权限 Fine-grained PAT 访问，新增记忆只写入 `02-memory/inbox/YYYY-MM-DD-<topic>.md` 独立文件，不直接覆写核心文件。
- **网页端 / 手机端 AI**：读取使用 `exports/web-chat-prompt.md`；结束长对话时使用 `03-workflows/session-handoff.md` 生成摘要并投递到 `02-memory/inbox/`。
