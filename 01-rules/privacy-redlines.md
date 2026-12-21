# 隐私红线与三层隔离守则

## 1. 绝对不进任何云端仓库的 5 条红线
1. 账号、密码、API Key、GitHub PAT、SSH 私钥与 Cookie
2. 身份证号、护照号、学号/工号、个人手机号与敏感联系信息
3. 银行卡号、支付凭证与个人财务明细
4. 客户、同事、导师与家人的隐私信息
5. 尚未公开的商业机密、内部项目代码或外部单位非公开材料

## 2. L1 / L2 / L3 三层隔离模型

| 层级 | 位置 | 适用内容 |
| :--- | :--- | :--- |
| **L1 公开轨** | GitHub Public 仓库 | 匿名简介、纯技术学习笔记、脱敏开源模板与公开项目 |
| **L2 私有轨** | GitHub Private 仓库 + 本地镜像 | 个人背景与工作流（敏感身份代称化）、跨 AI 规则、脱敏项目记忆索引 |
| **L3 仅留本地** | 本机磁盘（不入任何 Git 仓） | 外部单位/公司机密材料、含真实证件信息的原始文件、外置隐私黑名单、密钥与 Token |

## 3. 推送前门禁
将 `scripts/blacklist.example.json` 复制到**所有同步仓库目录之外**并填好个人黑名单词，每次推送前运行：
```bash
python scripts/check_privacy.py --target . --mode private --blacklist ~/.privacy-blacklist.local.json --require-blacklist
```
