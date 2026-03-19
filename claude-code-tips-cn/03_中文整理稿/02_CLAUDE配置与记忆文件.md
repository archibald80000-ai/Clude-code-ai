# Claude 配置与记忆文件整理

## 本文作用

这篇专门讲 `CLAUDE.md`、全局记忆文件、`settings.json`、Hooks 这些“长期生效”的配置项，帮助你建立稳定、可维护的 Claude Code 使用基线。

## 原文主题

原仓库在 `CLAUDE.md`、`GLOBAL-CLAUDE.md`、`README.md` 以及若干 tips 中反复强调：把高频要求沉淀成固定配置，比每次聊天重复口头要求更有效。

## 中文整理说明

### 1. `CLAUDE.md` 是什么

`CLAUDE.md` 可以理解为 Claude Code 的长期项目说明书。它会在会话开始时被加载，作用类似“项目级默认提示词”。

原仓库里的 `CLAUDE.md` 很短，重点只有几条：

- 写作时保留用户原有语气，不乱加内容。
- 如果改了 tips 目录，要运行 `node scripts/generate-toc.js`。
- `~/.claude/CLAUDE.md` 在作者机器上软链接到 `GLOBAL-CLAUDE.md`。
- 如果改动插件相关内容，要同步升级 `.claude-plugin/plugin.json` 和 `.claude-plugin/marketplace.json` 的 patch 版本号。

这个设计很有代表性：项目级 `CLAUDE.md` 不追求面面俱到，而是只写“这个仓库特有、且真的常用”的约束。

### 2. `GLOBAL-CLAUDE.md` 是什么

`GLOBAL-CLAUDE.md` 相当于作者自己的全局操作守则，覆盖写作风格、命令执行习惯、安全边界、容器策略、URL 获取方式、tmux 用法和浏览器集成规范。

几个值得直接吸收的点：

- 写作标题用 sentence case，而不是标题式大写。
- 不要凭空补内容，允许重写，但不允许瞎编。
- 复杂 Bash 命令尽量拆成多个简单命令，减少一次性高风险执行。
- 不要在主机上直接用 `--dangerously-skip-permissions`。
- 高风险任务放进容器处理，特别是自动化程度高的任务。
- 抓网页优先走容器；如果页面依赖 JavaScript，再考虑 Playwright。
- 浏览器集成优先读可访问性树（accessibility tree），不要乱点坐标。

### 3. 应该把什么写进记忆文件

适合写入 `CLAUDE.md` / 全局记忆的内容：

- 你经常重复强调的编码规范。
- 项目特有命令，例如构建、测试、生成文档。
- 风险边界，例如禁止执行哪些命令。
- 输出格式，例如 PR 描述、handoff 文档、教程稿结构。

不适合写进去的内容：

- 只用一次的临时要求。
- 很长但低频的背景说明。
- 版本波动特别快、很快会过时的信息。

### 4. `settings.json` 才是行为层配置

原仓库推荐在 `~/.claude/settings.json` 里配置这些关键项：

- 状态栏脚本 `statusLine`
- 关闭自动更新 `DISABLE_AUTOUPDATER`
- MCP 工具懒加载 `ENABLE_TOOL_SEARCH`
- 对 `~/.claude` 和临时目录的读取权限
- 关闭 commit / PR attribution

这说明一个很重要的分层原则：

- `CLAUDE.md` 负责“告诉它怎么做”
- `settings.json` 负责“允许它做什么、默认启用什么”

### 5. Hooks 适合做强制约束

如果某条规则你说了很多次还是会漏，就不要继续口头提醒，而是考虑 Hook。原仓库给出的例子是：如果不想让它用 `python3`，那就用 Hook 拦截，强制改成 `python3.12`。另一个例子是上下文过长时自动提示 `/half-clone`。

## 核心命令/配置

```json
{
  "statusLine": {
    "type": "command",
    "command": "~/.claude/scripts/context-bar.sh"
  },
  "env": {
    "DISABLE_AUTOUPDATER": "1",
    "ENABLE_TOOL_SEARCH": "true",
    "EDITOR": "vim"
  },
  "permissions": {
    "allow": [
      "Read(~/.claude)",
      "Read(//tmp/**)"
    ]
  },
  "attribution": {
    "commit": "",
    "pr": ""
  }
}
```

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "~/.claude/scripts/check-context.sh"
          }
        ]
      }
    ]
  }
}
```

## 适用场景

- 你想把常见提示从“重复聊天输入”变成“默认生效规则”。
- 你在多个仓库间切换，需要全局和项目级配置分层管理。
- 你希望降低误操作风险，建立更可控的执行边界。

## 注意事项

- `CLAUDE.md` 越长，不代表越好；它会占上下文，内容过多反而降低效率。
- 全局规则和项目规则不要重复堆叠，避免冲突。
- Hook 是强约束，配置前要确认不会误伤正常流程。
- 关闭自动更新后，要自己负责版本升级与兼容性验证。

## 我自己的理解/适合谁用

我自己的理解是，`CLAUDE.md` 像“团队约定”，`settings.json` 像“系统开关”，Hook 像“自动闸机”。三者搭起来，Claude Code 才会从“聊天助手”变成“可持续协作的工程工具”。这篇尤其适合已经开始频繁使用 Claude Code、但还没有形成稳定配置体系的开发者。

## 来源说明

本文基于 `01_原始仓库/claude-code-tips/CLAUDE.md`、`01_原始仓库/claude-code-tips/GLOBAL-CLAUDE.md` 以及 `README.md` 中关于 `CLAUDE.md`、设置项、Hooks 的内容整理而成。
