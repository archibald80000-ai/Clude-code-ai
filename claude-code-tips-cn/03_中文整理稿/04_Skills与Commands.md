# Skills 与 Commands 中文整理

## 本文作用

这篇负责把原仓库里的 Skills、Slash Commands、Plugin 三套机制讲清楚，并说明它们分别适合封装什么类型的能力。

## 原文主题

原仓库在 `skills/`、`.claude/commands/`、`.claude-plugin/` 以及 `README.md` 的相关 tips 中，构建了一套从单个 Skill 到插件分发的完整链路。

## 中文整理说明

### 1. Skills、Commands、Plugins 的关系

先说结论：

- `CLAUDE.md` 适合放默认长期规则
- Skills 适合放“按需调用”的能力包
- Slash Commands 适合用户显式触发的操作入口
- Plugins 适合把多个技能、命令、MCP、Hooks 一起打包分发

原仓库作者的一个重要观点是：Skills 和 Slash Commands 功能上越来越接近，区别更多在“谁发起调用”。Skills 更偏模型按需调用，Commands 更偏用户显式触发。

### 2. 仓库里的 6 个核心 Skill

#### `skills/clone/SKILL.md`

作用：完整复制当前对话，生成新的会话分支。

解决的问题：一个思路还没结束，但你想从当前节点尝试另一条路。

#### `skills/half-clone/SKILL.md`

作用：复制后半段会话，减少上下文占用。

解决的问题：会话太长，但你不想只靠摘要续命。

#### `skills/handoff/SKILL.md`

作用：生成或更新 `HANDOFF.md`，让下一位 agent 在新上下文里继续工作。

解决的问题：长任务跨会话续跑时，信息容易丢失。

#### `skills/gha/SKILL.md`

作用：分析 GitHub Actions 失败原因，追踪具体失败 Job、是否偶发、最近通过率、潜在 breaking commit，以及是否已有修复 PR。

解决的问题：CI 日志长、噪音多、人工排查耗时。

#### `skills/reddit-fetch/SKILL.md`

作用：当 Claude Code 的网页抓取访问 Reddit 失败时，转而通过 Gemini CLI + tmux 获取内容。

解决的问题：WebFetch 被站点限制，尤其是 Reddit 这类高频被拦的页面。

#### `skills/review-claudemd/SKILL.md`

作用：从最近对话中回看 Claude 是否反复犯同类错误，再反推 `CLAUDE.md` 该怎么补、怎么删。

解决的问题：记忆文件会过时，但大多数人不会系统复盘。

### 3. 自定义命令 `.claude/commands/upgrade-patches.md`

这个命令的定位很明确：把系统提示词补丁升级到最新 Claude Code 版本。它要求：

- 先查最新版本
- 再查 `system-prompt/` 下已有版本目录
- 如果缺最新版补丁，就按 `UPGRADING.md` 走全流程
- 必须跑完整验证矩阵
- 统一在 `safeclaw-upgrade` 容器中操作

这说明一个很实用的思路：Slash Command 不只是给普通操作准备的，也可以用来封装“高风险但标准化”的维护流程。

### 4. `dx` 插件在做什么

`dx` 是原仓库给这些能力做的打包分发版本。安装后，你可以直接使用：

- `/dx:gha`
- `/dx:handoff`
- `/dx:clone`
- `/dx:half-clone`
- `/dx:reddit-fetch`
- `/dx:review-claudemd`

对中文用户来说，这相当于一个“把零散技巧快速装好”的入口。

## 核心命令/配置

```bash
claude plugin marketplace add ykdojo/claude-code-tips
claude plugin install dx@ykdojo
```

```bash
/dx:gha <url>
/dx:handoff
/dx:clone
/dx:half-clone
```

```bash
tail -1 ~/.claude/history.jsonl | jq -r '[.sessionId, .project] | @tsv'
find ~/.claude -name "clone-conversation.sh" 2>/dev/null | sort -V | tail -1
find ~/.claude -name "half-clone-conversation.sh" 2>/dev/null | sort -V | tail -1
```

```bash
tmux new-session -d -s <session_name> -x 200 -y 50
tmux send-keys -t <session_name> 'gemini -m gemini-3-pro-preview' Enter
tmux capture-pane -t <session_name> -p -S -500
```

## 适用场景

- 你已经发现某类操作频繁重复，想做按需调用封装。
- 你要把个人工作流交给团队复用。
- 你希望让 Claude Code 在特定任务上调用更稳定、更节省上下文。

## 注意事项

- Skills 不等于万能自动化，底层脚本、权限、外部 CLI 仍然要先具备。
- `reddit-fetch` 依赖 `gemini` 和 `tmux`，环境没装齐就跑不起来。
- `gha` 依赖 `gh` CLI，且需要对应仓库访问权限。
- 插件升级时，原仓库要求同步维护 `.claude-plugin/plugin.json` 和 `.claude-plugin/marketplace.json` 的版本号。

## 我自己的理解/适合谁用

我自己的理解是，Skills/Commands 的意义不只是“少打一串命令”，而是把方法论压缩成可复用入口。尤其当你已经形成一套稳定调查流程、排障流程、交接流程时，最应该做的不是继续靠嘴描述，而是把它们封装成 Skill 或 Command。它特别适合偏工程化、偏协作型的 Claude Code 用户。

## 来源说明

本文基于 `01_原始仓库/claude-code-tips/skills/` 下各 `SKILL.md`、`.claude/commands/upgrade-patches.md` 以及 `README.md` 中关于 Skills、Commands、Plugins 的内容整理而成。
