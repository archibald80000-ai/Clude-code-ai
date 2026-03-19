# Claude Code Tips 中文导读

## 本文作用

这篇是整个 `claude-code-tips` 仓库的中文入口，帮助你先理解这个仓库到底在讲什么、适合谁看、应该先看哪些部分，再决定要不要深入配置、脚本、Skills 或系统提示词优化。

## 原文主题

原仓库的核心内容来自 `README.md`，作者围绕 45 条 Claude Code 使用经验展开，覆盖状态栏、自定义命令、上下文管理、Git/GitHub 工作流、浏览器集成、系统提示词瘦身、容器隔离、多会话并行、代码验证、PR 审查、研究型任务等主题。

## 中文整理说明

如果把原仓库看成一份“作者的高强度使用笔记”，那它真正的价值不在某一条命令，而在于一套方法论：

1. 把 Claude Code 当成终端里的通用代理，而不只是代码补全工具。
2. 把复杂任务拆成多个可验证的小步骤，而不是期待一次性生成完美结果。
3. 把会重复的操作沉淀成 `CLAUDE.md`、Skills、Slash Commands、脚本、插件。
4. 把风险操作放进容器，把高成本试错与主机环境隔离开。
5. 把“写代码”升级成“研究 - 规划 - 执行 - 验证 - 复盘”的完整工作流。

从中文读者视角看，这个仓库最值得学的不是“45 个技巧”本身，而是下面这三个层次：

- 上手层：状态栏、常用斜杠命令、语音输入、终端别名、浏览器集成。
- 进阶层：上下文压缩、对话分叉、git worktree、多会话并行、PR 审查、测试闭环。
- 高阶层：系统提示词裁剪、容器内自治执行、插件化封装、基于 Skills 的流程自动化。

建议的阅读顺序：

1. 先读 `README.md` 的总览思路，理解作者的工作方式。
2. 再看 `CLAUDE.md` 和 `GLOBAL-CLAUDE.md`，理解“长期记忆”怎么写。
3. 接着看 `scripts/README.md` 与 `scripts/setup.sh`，了解脚本层如何落地。
4. 最后看 `skills/` 与 `system-prompt/UPGRADING.md`，进入更重度的定制玩法。

## 核心命令/配置

```bash
/usage
/chrome
/mcp
/stats
/clear
/copy
/plan
/fork
claude -c
claude -r
claude -c --fork-session
claude plugin marketplace add ykdojo/claude-code-tips
claude plugin install dx@ykdojo
claude mcp add -s user playwright npx @playwright/mcp@latest
```

```json
{
  "env": {
    "DISABLE_AUTOUPDATER": "1",
    "ENABLE_TOOL_SEARCH": "true"
  }
}
```

## 适用场景

- 你刚开始接触 Claude Code，想知道终端版到底强在哪。
- 你已经会基础使用，但还没有形成稳定工作流。
- 你希望把 AI 编程从“偶尔试试”升级成“日常主力工具”。
- 你要做团队内部分享、教程整理、公众号内容选题。

## 注意事项

- 原仓库有明显的作者个人工作流色彩，不要照抄全部设置，先挑最适合自己的那部分。
- `README.md` 中涉及 `--dangerously-skip-permissions`、容器、补丁脚本等做法，必须理解风险再用。
- 某些命令和功能与 Claude Code 版本强相关，实际使用时要结合你的当前版本验证。
- 原文中有少量偏 macOS 的示例，迁移到 Windows 或 Linux 时要换成对应命令。

## 我自己的理解/适合谁用

我的理解是，这个仓库更像“Claude Code 重度用户的工程化手册”，不是面向零基础的入门百科。它最适合三类人：第一类是每天要写代码、调试、查资料的开发者；第二类是想把 AI 真正嵌入自己工作流的技术写作者或独立开发者；第三类是已经在用 Claude Code，但感觉效率还没有明显拉开的用户。对这三类人来说，这个仓库最有价值的地方是把“散装技巧”串成了“可复用流程”。

## 来源说明

本文基于 `01_原始仓库/claude-code-tips/README.md`、`content/10-tips-for-newer-users.md`、`content/5-new-tips.md`、`content/boris-claude-code-tips.md`、`content/spectrum-of-agentic-coding.md` 整理，不是逐句翻译，而是面向中文读者的导读式重写。
