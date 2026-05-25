# China Legal All-in-One

[English](README.md) | [中文](README.zh-CN.md)

China Legal All-in-One 是一个面向中国大陆法律工作的本地 Codex skill 与
Python CLI 工作台。它让 Codex 能够路由法律任务、调用本地法律工作流模块、
运行稳定的辅助命令，并把“AI 分析”和“现行法/官方依据核验”分开处理。

这个仓库的首要用途是：**直接安装为 Codex skill**。

> 仅作为律师/法律研究辅助工具。本项目不提供法律服务，不替代合格律师审查。
> 现行法、官方引用、赔偿标准、可提交法院的结论，均应以官方或一手来源核验。

## 快速安装

Windows PowerShell：

```powershell
git clone https://github.com/weathour/china-legal-all-in-one `
  "$env:USERPROFILE\.codex\skills\china-legal-all-in-one"
cd "$env:USERPROFILE\.codex\skills\china-legal-all-in-one"
python -m pip install -r requirements.txt
python scripts/setup_sources.py fetch all
python scripts/china_legal.py doctor
```

macOS / Linux：

```bash
git clone https://github.com/weathour/china-legal-all-in-one \
  ~/.codex/skills/china-legal-all-in-one
cd ~/.codex/skills/china-legal-all-in-one
python -m pip install -r requirements.txt
python scripts/setup_sources.py fetch all
python scripts/china_legal.py doctor
```

然后在 Codex 中使用：

```text
Use $china-legal-all-in-one to review this equity transfer contract:
[粘贴合同文本]
```

也可以下载 ZIP：将仓库解压为 `china-legal-all-in-one`，移动到
`.codex/skills/` 目录下，然后运行上面的依赖安装、source modules 获取和
`doctor` 命令。

## 它能做什么

| 工作流 | 使用方式 | 状态 |
| --- | --- | --- |
| 路由中国法律任务 | `python scripts/china_legal.py route "股权转让合同"` | 可用 |
| 列出模块 | `python scripts/china_legal.py list` | 可用 |
| 案型识别 | `python scripts/china_legal.py identify "我借给朋友10万元，他一直不还"` | 拉取 source modules 后可用 |
| 证据/审查清单 | `python scripts/china_legal.py checklist --case-id 7 --role neutral` | 拉取 source modules 后可用 |
| 法律更新辅助 | `python scripts/china_legal.py update "保证方式" "2020"` | 拉取 source modules 后可用；需官方核验 |
| 合同类型列表 | `python scripts/china_legal.py contract-types` | 拉取 source modules 后可用 |
| 合同审查指南 | `python scripts/china_legal.py contract-guide "股权转让"` | 拉取 source modules 后可用 |
| 完整 Markdown 合同审查 | `python scripts/china_legal.py contract-review --file .\contract.txt --name "股权转让合同"` | 拉取 source modules 后可用 |
| 官方法源核验 scaffold | `python scripts/china_legal.py source verify-citation "民法典第一千二百五十八条"` | 可用；返回人工核验目标 |
| 北大法宝 MCP 就绪状态检查 | `python scripts/china_legal.py source status --provider pkulaw` | 可选外部配置 |
| 拉取上游 source modules | `python scripts/china_legal.py source-modules fetch all` | 可用；需要 Git |
| 仓库健康检查 | `python scripts/china_legal.py doctor` | 可用 |

## 工作方式

仓库分为三层：

1. Codex skill 层：`SKILL.md`、`agents/openai.yaml`、`references/` 和
   skill 操作说明。
2. 本地运行层：`scripts/china_legal.py` 与 `src/china_legal_all_in_one/`。
3. 可选 source modules 层：通过 `scripts/setup_sources.py` 下载到
   `source-repos/` 的上游法律工作流项目。

公开仓库默认不跟踪完整上游快照。这样能保持开源仓库轻量，也避免在上游许可证
尚未完全核验前重新分发第三方代码。

## Source Modules

克隆仓库后运行一次：

```powershell
python scripts/setup_sources.py fetch all
```

该命令会根据 `references/modules.json` 下载上游模块。

| 模块 | 作用 |
| --- | --- |
| `china-lawyer-analyst` | 中国法律综合分析、案型识别、清单生成、法律更新辅助 |
| `case-type-guide` | 案型和要件来源/参考；运行时通过 `china-lawyer-analyst` 去重 |
| `contract-review-pro` | 合同审查、风险标签、条款审查、Markdown 法律意见输出 |
| `excellent-judgment-doc-skill` | 裁判文书与诉讼写作质量方法 |
| `claude-for-legal-ZH` | 更广泛的中文法律实务工作流参考 |
| `mineru-converter-skill` | PDF 转 Markdown 的资料入库辅助 |
| `wechat-article-exporter` | 微信法律文章采集辅助；作为二级评论资料使用 |

## 法源与 MCP

本仓库不内置 MCP server，也不包含付费法律数据库内容。

当前包含两个 connector scaffold：

- `official`：为国家法律法规数据库、国家规章库、最高人民法院、人民法院案例库
  等官方公共来源生成结构化人工核验目标。
- `pkulaw`：检查可选的北大法宝 MCP CLI 与 token 环境变量是否已配置。

北大法宝 MCP 是可选外部能力。如用户已有权限，应自行安装和配置，然后检查状态：

```powershell
python scripts/china_legal.py source status --provider pkulaw
```

## 常用命令

```powershell
python scripts/china_legal.py list
python scripts/china_legal.py route "建设工程施工合同纠纷的一审代理意见"
python scripts/china_legal.py identify "我借给朋友10万元，他一直不还"
python scripts/china_legal.py checklist --case-id 7 --role neutral --format markdown
python scripts/china_legal.py contract-guide "股权转让"
python scripts/china_legal.py contract-review --file .\contract.txt --name "股权转让合同"
python scripts/china_legal.py source verify-citation "民法典第一千二百五十八条"
python scripts/china_legal.py capabilities
python scripts/china_legal.py doctor
```

作为 Python 包开发/使用：

```powershell
python -m pip install -e .
china-legal doctor
china-legal route "审查一份股权转让合同并输出风险清单"
```

## 仓库结构

```text
SKILL.md                         Codex skill 入口
agents/openai.yaml               Codex UI 元数据
scripts/china_legal.py           主 CLI 包装器
scripts/setup_sources.py         可选上游 source modules 获取
src/china_legal_all_in_one/      Python 包实现
references/                      架构、能力、路线图、模块清单
docs/                            安装、来源政策、法源接入说明
source-repos/                    本地 source modules 目录；默认忽略具体内容
tests/                           冒烟测试
```

## 验证

```powershell
python scripts/china_legal.py doctor
python -m unittest discover -s tests
```

如本地有 Codex skill validator，也可运行：

```powershell
python <path-to-quick_validate.py> .
```

## 许可证与第三方来源

本项目原创代码采用 MIT 许可证。上游模块、外部法律数据库、官方法源内容、
商业法源结果、用户案件材料，均不会因为本仓库而被重新许可。

重新分发上游源码内容前，请先阅读：

- `THIRD_PARTY_SOURCES.md`
- `docs/third-party-policy.md`
- `docs/source-modules.md`
