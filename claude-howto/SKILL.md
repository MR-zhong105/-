---
name: claude-howto
description: 将 Claude Code 功能分为十个入门到高级的学习模块,配有流程图、模板及自测功能,适合非技术用户快速上手。TRIGGER when: 用户询问"怎么学 Claude Code"、"Claude Code 怎么用"、"教我 Claude Code"、"新手入门"、"从入门到高级"。DO NOT TRIGGER when: 用户在处理具体编码任务。
---

# Claude How-To - 学习路径

将 Claude Code 功能分为十个模块,从零基础到高级自动化,配套流程图、模板和自测题。

## 模块目录

Module 1  ->  安装与环境配置
Module 2  ->  基础对话与提示词工程
Module 3  ->  技能包 (Skills) - 扩展能力
Module 4  ->  命令 (Commands) - 快捷操作
Module 5  ->  智能体 (Agents) - 多角色协作
Module 6  ->  规则 (Rules) - 编码规范
Module 7  ->  记忆系统 (Memory) - 持久知识
Module 8  ->  钩子 (Hooks) - 自动化工作流
Module 9  ->  MCP 集成 - 连接外部工具
Module 10 -> 高级编排 - 自主循环与多智能体

---

## Module 1: 安装与环境配置

### 流程图

下载 Node.js -> 安装 npm -> 安装 Claude Code -> 配置 Token -> 首次运行

### 核心命令

| 命令 | 作用 |
|------|------|
| 
changed 2 packages in 7s | 全局安装 |
| 2.1.204 (Claude Code) | 查看版本 |
| ? | 配置认证 |
|  | 限制工具权限 |

### 自测题

1. 你当前安装的 Claude Code 版本号是多少?(回答 2.1.204 (Claude Code))
2. 你的 token 是否已配置?(回答  是否能正常启动)
3. 你能在命令行运行 On branch master

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	.cc-switch/
	.claude.json
	.claude/
	.codex-plusplus/
	.codex/
	.config/
	.copilot/
	.gitconfig
	.local/
	.npmrc
	.profile
	.trae-cn/
	.vscode-shared/
	.vscode/
	.workbuddy-ai/
	.workbuddy/
	.zshrc
	3D Objects/
	AppData/
	Application Data/
	Contacts/
	Cookies/
	"CïºUsersAdministratorAppDataRoamingnpmtext-to-speech.cmd"
	"CïºUsersAdministratorAppDataRoamingnpmtext-to-speech.js"
	Desktop/
	Documents/
	Downloads/
	Favorites/
	Links/
	Local Settings/
	MicrosoftEdgeBackups/
	Music/
	My Documents/
	NTUSER.DAT
	NTUSER.DAT{53b39e88-18c4-11ea-a811-000d3aa4692b}.TM.blf
	NTUSER.DAT{53b39e88-18c4-11ea-a811-000d3aa4692b}.TMContainer00000000000000000001.regtrans-ms
	NTUSER.DAT{53b39e88-18c4-11ea-a811-000d3aa4692b}.TMContainer00000000000000000002.regtrans-ms
	OneDrive/
	Pictures/
	Recent/
	Saved Games/
	Searches/
	SendTo/
	Videos/
	douyin_full.html
	douyin_page.html
	extracted_data.json
	ntuser.dat.LOG1
	ntuser.dat.LOG2
	ntuser.ini
	"ãå¼å§ãèå/"
	"ç¾å½å¶è£DeepSeek_V4_å½äº§AIå´èµ·.pptx"

nothing added to commit but untracked files present (use "git add" to track) 吗?

**答案检查:** 如果第1-2题都通过,即可进入 Module 2。

---

## Module 2: 基础对话与提示词工程

### 流程图

输入自然语言指令 -> Claude 理解意图 -> (读取文件 / 搜索代码 / 执行命令 / 编辑文件) -> 验证结果 -> 满意则结束,否则补充上下文重新输入

### 提示词模板

好提示词的公式: [角色/背景] + [具体任务] + [期望输出] + [约束条件]

示例: "我是 Java 后端开发者。请在 src/main/java/com/example/ 下创建一个 UserService 类,包含注册、登录、忘记密码三个方法。用 Spring Boot 风格,添加完整的异常处理。"

### 自测题

1. 尝试用上面的公式写一条提示词,描述你当前最需要的功能。
2. 写完后检查:是否包含了角色、任务、输出、约束四个要素?

---

## Module 3: 技能包 (Skills)

### 是什么

技能包是 Claude Code 的能力扩展。每个技能用一个  文件定义,Claude 根据你的指令自动匹配最佳技能。

### 工作流程

用户输入指令 -> Claude 扫描 ~/.claude/skills/ -> 匹配到技能则加载执行,否则用默认能力处理

### 技能分类速查

| 类别 | 示例 |
|------|------|
| 编程范式 | python-patterns, golang-patterns, swiftui-patterns |
| 开发流程 | tdd-workflow, deployment-patterns, docker-patterns |
| 代码质量 | security-review, coding-standards |
| AI/LLM | cost-aware-llm-pipeline, autonomous-loops |
| 内容创作 | article-writing, content-engine, baoyu-* 系列 |
| 商业运营 | inventory-demand-planning, logistics-exception-management |

### 自测题

1. 运行 agent-harness-construction
agentic-engineering
ai-first-engineering
ai-regression-testing
android-clean-architecture
api-design
article-writing
autonomous-loops
backend-patterns
baoyu-article-illustrator
baoyu-comic
baoyu-infographic
baoyu-post-to-wechat
baoyu-post-to-weibo
baoyu-translate
bart-automation
blueprint
bun-runtime
c-detailed-design-generator
carrier-relationship-management
claude-api
claude-devfleet
claude-howto
clickhouse-io
coding-standards
compose-multiplatform-patterns
configure-ecc
content-engine
content-hash-cache-pattern
content-research-writer
continuous-agent-loop
continuous-learning
continuous-learning-v2
cost-aware-llm-pipeline
cpp-coding-standards
cpp-testing
crosspost
currents-api-automation
customerio-automation
customgpt-automation
customjs-automation
customs-trade-compliance
cutt-ly-automation
d2lbrightspace-automation
dadata-ru-automation
daffy-automation
dailybot-automation
data-scraper-agent
database-migrations
deel-automation
deep-research
deepgram-automation
demio-automation
deployment-patterns
desktime-automation
detrack-automation
dev
developer-growth-analysis
dialmycalls-automation
dialpad-automation
dictionary-api-automation
diffbot-automation
digicert-automation
digital-ocean-automation
discordbot-automation
django-patterns
django-security
django-tdd
django-verification
dmux-workflows
dnsfilter-automation
do
doc-coauthoring
dock-certs-automation
docker-hub-automation
docker-patterns
docker_hub-automation
docmosis-automation
docnify-automation
docsbot-ai-automation
documentation-lookup
docx
e2e-testing
energy-procurement
enterprise-agent-ops
eval-harness
exa-search
fal-ai-media
foundation-models-on-device
frontend-patterns
frontend-slides
golang-patterns
golang-testing
hackernews-automation
harness
here-automation
heygen-automation
highlevel-automation
hookdeck-automation
html-to-image-automation
hyperbrowser-automation
internal-comms
inventory-demand-planning
investor-materials
investor-outreach
iterative-retrieval
java-coding-standards
jpa-patterns
junglescout-automation
kadoa-automation
keap-automation
keen-io-automation
kickbox-automation
kit-automation
kotlin-coroutines-flows
kotlin-exposed-patterns
kotlin-ktor-patterns
kotlin-patterns
kotlin-testing
laravel-patterns
laravel-security
laravel-tdd
laravel-verification
lessonspace-automation
lever-sandbox-automation
leverly-automation
lexoffice-automation
liquid-glass-design
logistics-exception-management
market-research
mcp-server-patterns
meeting-insights-analyzer
nanoclaw-repl
nextjs-turbopack
nutrient-document-processing
pdf
pdf-api-io-automation
pdf-co-automation
pdf-to-markdown-long-task
pdf4me-automation
pdfless-automation
pdfmonkey-automation
perl-patterns
perl-security
perl-testing
plain-automation
plankton-code-quality
postgres-patterns
pptx
product-requirements
production-scheduling
project-guidelines-example
prompt-optimizer
python-patterns
python-testing
quality-nonconformance
raisely-automation
ralphinho-rfc-pipeline
ravenseotools-automation
regex-vs-llm-structured-text
reply-automation
reply-io-automation
retently-automation
returns-reverse-logistics
ring-central-automation
ring_central-automation
rippling-automation
rust-patterns
rust-testing
sap-successfactors-automation
search-first
security-review
security-scan
sendfox-automation
sendlane-automation
skill-creator
skill-install
skill-share
skill-stocktake
springboot-patterns
springboot-security
springboot-tdd
springboot-verification
strategic-compact
superpowers
swift-actor-persistence
swift-concurrency-6-2
swift-protocol-di-testing
swiftui-patterns
tdd-workflow
team-builder
teltel-automation
template-skill
test-app-automation
test-cases
theme-factory
token-metrics-automation
twitch-automation
twitter-algorithm-optimizer
verification-loop
video-editing
videodb
visa-doc-translate
wit-ai-automation
x-api
xlsx
zoho_books-automation
zoho_desk-automation
zoho_inventory-automation
zoho_invoice-automation
zoho_mail-automation
zoominfo-automation
zxxxxjn
zxxxxjn.zip
zylvie-automation
zyte-api-automation 数一下你有几个技能包。
2. 找一个你不认识的技能名,告诉我你想用它做什么。

---

## Module 4: 命令 (Commands)

### 是什么

命令是快捷操作入口,对应  下的  文件。输入  即可触发。

### 常用命令速查

| 命令 | 用途 |
|------|------|
|  | 制定实现计划 |
|  | 代码审查 |
|  | 测试驱动开发 |
|  | 全面验证(构建+测试+安全) |
|  | 切换模型 |
|  | 自动推荐最佳模型 |
|  | 启动持续对话 REPL |

### 自测题

1. 试一下  或 ,看是否能正确触发。
2. 列出你所有已安装命令的数量。

---

## Module 5: 智能体 (Agents)

### 是什么

智能体是专精于特定领域的 Claude 子进程。每个 Agent 定义在  下的  文件中。

### 工作流程

复杂任务 -> Claude 判断是否需要专项能力 -> 是则选择合适 Agent (security-reviewer / planner / code-reviewer / e2e-runner / build-error-resolver / 等等) -> 独立执行 -> 返回结构化报告

### 模型路由

| 层级 | 模型 | 适用场景 | 成本 |
|------|------|----------|------|
| L1 | Haiku 4.5 | 机械性编辑、格式化、简单查找 | 最低 |
| L2 | Sonnet 4.6 | 日常编码、重构、功能实现 | 中等 |
| L3 | Opus 4.8 | 架构决策、深度审计、模糊需求 | 最高 |

### 自测题

1. 你有多少个已配置的 Agent?(运行 architect.md
build-error-resolver.md
chief-of-staff.md
code-reviewer.md
cpp-build-resolver.md
cpp-reviewer.md
database-reviewer.md
doc-updater.md
docs-lookup.md
e2e-runner.md
go-build-resolver.md
go-reviewer.md
harness-optimizer.md
java-build-resolver.md
java-reviewer.md
kotlin-build-resolver.md
kotlin-reviewer.md
loop-operator.md
planner.md
python-reviewer.md
refactor-cleaner.md
rust-build-resolver.md
rust-reviewer.md
security-reviewer.md
superpowers
tdd-guide.md)
2. 下次遇到复杂任务时,你能说出应该启动哪个 Agent 吗?

---

## Module 6: 规则 (Rules)

### 是什么

规则文件定义了编码标准、Git 工作流、安全规范等,Claude 会在执行时自动遵守。

### 规则层级

~/.claude/rules/
  common/  (通用规则,所有项目适用)
    coding-style.md
    testing.md
    security.md
    git-workflow.md
    performance.md
    patterns.md
    hooks.md
    agents.md
  (可选) 语言特定规则

### 自测题

1. 检查  目录是否存在。
2. 读一遍 ,确认哪些规则你觉得有用。

---

## Module 7: 记忆系统 (Memory)

### 是什么

记忆系统在会话之间持久保存重要信息,Claude 会自动加载记忆文件作为上下文。

### 工作流程

对话中识别信息 -> 分类保存(user/project/feedback/reference) -> 写入 MEMORY.md 索引 + 详情文件 -> 下次对话自动加载 MEMORY.md

### 关键文件

| 文件 | 作用 |
|------|------|
|  | 记忆索引(自动加载) |
|  | 单条记忆详情 |

### 自测题

1. 运行 MEMORY.md
six-step-learning-method.md
七年级语文-学习阶梯.md 查看现有记忆。
2. 你能说出自己的用户偏好被记录了吗?

---

## Module 8: 钩子 (Hooks) - 自动化工作流

### 是什么

钩子是事件驱动的自动执行机制,在工具调用前后或会话结束时自动触发脚本或检查。

### 三种钩子类型

| 类型 | 触发时机 | 典型用途 |
|------|----------|----------|
| PreToolUse | 工具执行前 | 参数校验、权限检查、前置准备 |
| PostToolUse | 工具执行后 | 自动格式化、运行 lint、测试验证 |
| Stop | 会话结束时 | 最终验证、清理、提交代码 |

### 配置示例

~/.claude/settings.json 中的 hooks 配置:
{
  hooks: {
    preToolUse: [{ tools: [Write, Edit], script: "~/.claude/hooks/pre-tool-use/check-format.sh" }],
    postToolUse: [{ tools: [Write], match: "**/*.py", script: "~/.claude/hooks/post-tool-use/auto-format.py" }],
    stop: [{ script: "~/.claude/hooks/stop/final-verify.sh" }]
  }
}

### 常用钩子模板

PostToolUse - 保存后自动格式化 Python:
  对每个编辑的文件检查后缀,如果是 .py 则运行 ruff format

PostToolUse - 保存后自动运行 TypeScript 类型检查:
  对每个编辑的文件检查后缀,如果是 .ts/.tsx 则运行 npx tsc --noEmit

Stop - 会话结束前验证:
  检查是否有未提交的更改,运行测试,输出摘要

### 自测题

1. 你能说出当前钩子配置存在哪里吗?(提示: settings.json 中的 hooks 键)
2. 写一条钩子规则:每次编辑 .js 文件后自动运行 Prettier。

---

## Module 9: MCP 集成 - 连接外部工具

### 是什么

MCP (Model Context Protocol) 让 Claude Code 能连接数据库、浏览器、搜索引擎等外部工具。

### 典型用例

| MCP Server | 连接什么 | 能做什么 |
|------------|----------|----------|
| context7 | 官方文档 | 查询最新 API 文档 |
| github | GitHub API | 搜索代码、管理 PR |
| playwright | 浏览器 | 操控真实网页 |
| postgres | 数据库 | 直接查询数据 |

### 配置示例

~/.claude/settings.json 中的 mcpServers 配置:
{
  mcpServers: {
    context7: { command: "npx", args: ["-y", "@upstash/context7-mcp"] },
    github: { command: "npx", args: ["-y", "@anthropic-ai/mcp-server-github"], env: { GITHUB_PERSONAL_ACCESS_TOKEN: "your-token-here" } }
  }
}

### 自测题

1. 你当前有配置 MCP Servers 吗?(检查 settings.json 中的 mcpServers)
2. 你最想用 Claude Code 连接什么外部工具?

---

## Module 10: 高级编排 - 自主循环与多智能体

### 工作流程

设定目标 -> Workflow 引擎 -> phase(调研,并行agent) -> phase(设计) -> phase(实现,并行agent) -> phase(验证) -> 报告汇总

### 关键编排模式

| 模式 | 描述 | 适用场景 |
|------|------|----------|
| pipeline(items, fn1, fn2, fn3) | 流水线:每个 item 依次经过各阶段 | 批量处理、迁移脚本 |
| parallel(fn1, fn2, fn3) | 并行:多个任务同时执行 | 多维代码审查、批量生成 |
| phase(名称) + agent(...) | 分阶段执行 | 复杂的工程任务 |
| Workflow 脚本 | 完整编排逻辑 | 多天的工程项目 |

### 自测题(终极)

1. 你有多少个 Workflow 技能?(检查 skills/ 中有关 loop、workflow、agent 的技能)
2. 你能用 Workflow 工具写一个简单的三步管道吗?(调研->实现->验证)
3. 回顾全部 10 个模块:哪个模块对你最有价值?你想深入学习哪一部分?

---

## 完成检查清单

完成全部 10 个模块后,你应该能够:

- [ ] 独立安装和配置 Claude Code
- [ ] 写出有效的提示词,让 Claude 准确理解需求
- [ ] 使用和自定义技能包扩展能力
- [ ] 用命令快速执行复杂操作
- [ ] 配置多 Agent 协作处理大型任务
- [ ] 用规则确保代码质量和规范一致
- [ ] 利用记忆系统跨会话保持上下文
- [ ] 设置钩子实现自动化工作流
- [ ] 通过 MCP 连接外部工具和数据库
- [ ] 用 Workflows 编排多阶段的自主执行管线

---

## 进阶资源

1. ECC 官方仓库 - 技能、命令、智能体的全部文档
2. Anthropic 文档 - API、Tool Use、Claude SDK
3. 社区技能分享 - 在 GitHub 上搜索 claude-code-skill 获取灵感
4. 实践项目 - 找一个真实项目,用 Claude Code 逐步重构它
