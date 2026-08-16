# LessToken

> AI Agent Token 节省工具包：用输入、上下文、工具、输出和会话管理减少重复消耗。/ A practical toolkit for reducing AI-agent token usage through input, context, tools, output, and session management.

仓库：<https://github.com/Venestiteration/LessToken>

## 中文说明

### 项目简介

这是一个“文档 + 审计脚本”的轻量工具包，不依赖外部 API。文档把 Token 优化拆为五个可执行维度：精准输入、控制上下文、工具最小化、输出约束和会话管理；模板覆盖代码、文档、分析、探索和 Debug 任务。

### 主要内容

- `01-核心指南`：拆解系统提示、用户消息、工具输出和回复的成本来源。
- `02-系统提示词效率`：去重、符号化、按需加载和约 1500 token 预算建议。
- `03-工作流与记忆策略`：`.workbuddy/memory/MEMORY.md`、日记、项目上下文和任务归档。
- `templates.md`：常见任务的可复用提示模板。
- `audit.py`：扫描单文件或目录，估算 token、分类语言/代码、给出成本级别和建议，可输出 JSON。

### 快速开始

要求：Python 3.9+，仅使用标准库，不需要 API Key 或网络服务。

```bash
python audit.py
python audit.py --path ./project
python audit.py --file README.md
python audit.py --path ./project --json
python audit.py --path ./project --report
```

`--report` 目前把报告打印到终端，并不写入独立文件。脚本会跳过 `.git`、`node_modules`、`__pycache__`、`venv`、`dist`、`build` 等目录和常见二进制扩展。

`--json` 同样写到标准输出；报告字段包含扫描文件、字节/行数、估算 token、语言分布、成本级别和建议。需要保存时请由调用方重定向到目标文件，并先确认输出中的本地路径可以公开。

### 边界说明

- 审计使用字符、行数和代码启发式估算，不是 tokenizer 结果，也没有基准实验；中文/英文/代码系数只能作相对比较。
- 扫描目录前请确认其中没有不应读取的密钥、个人文档或生产配置；JSON/报告可能包含绝对路径和本机用户名。
- 这是文档 + 脚本仓库，不等于已安装 Skill；当前仓库没有 `SKILL.md`，需要宿主 Skill 时请单独安装或自行封装。
- “节省比例”等数字只是未验证的经验示例，不是本项目的 benchmark、SLA 或普适承诺。

### STAR 项目介绍

- **问题背景**：Agent 交互中系统提示、上下文和工具输出反复占用 Token，成本不易定位。
- **任务目标**：把节省 Token 拆成可操作规则，并提供低依赖的项目审计入口。
- **关键行动**：建立五维指南、跨会话记忆模板和标准任务模板，编写可输出 JSON 的目录审计脚本。
- **结果沉淀**：用户可得到文件级 token/成本/语言分布与建议；估算结果仍需真实 tokenizer 校准。

## English

### Overview

LessToken is a documentation-and-script toolkit with no external API dependency. It decomposes token efficiency into precise input, controlled context, minimal tools, constrained output, and session management, then provides reusable task templates and a Python audit script.

### Contents

- Core guidance on system prompts, user messages, tool output, and response cost.
- Prompt-efficiency advice on deduplication, symbols, on-demand loading, and a roughly 1,500-token budget.
- Workflow and memory templates for `.workbuddy` project and cross-session context.
- `audit.py` for heuristic token estimates, language/code classification, cost levels, top files, and JSON output.

### Quick start

```bash
python audit.py
python audit.py --path ./project
python audit.py --file README.md
python audit.py --path ./project --json
python audit.py --path ./project --report
```

`--report` prints a report; it does not create a report file. The scanner skips common build, cache, hidden, and binary paths, but users should still exclude secrets and private documents explicitly.

### Boundaries

The estimator is heuristic rather than tokenizer-based and has no benchmark validation. Claims about savings are illustrative guidance, not guarantees. JSON and terminal reports may include absolute local paths. This repository contains documentation and a script; it does not include an installed `SKILL.md`.

### STAR summary

- **Situation**: Repeated prompts, context, and tool output inflate agent interactions.
- **Task**: Turn token reduction into actionable rules and a low-dependency audit.
- **Action**: Created five operating dimensions, memory/workflow templates, task templates, and a JSON-capable scanner.
- **Result**: Users receive file-level token, cost, language, and recommendation signals, with heuristic accuracy clearly bounded.

## License

No license file was found in the repository. Add one before redistribution.
