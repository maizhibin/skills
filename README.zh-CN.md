# skills

[English](./README.md) | 中文

给 Claude Code、Codex、OpenCode、Cursor 等兼容 [Agent Skills](https://agentskills.io) 标准的 AI 工具使用的 skill 仓库。根目录下每个子目录是一个独立 skill。

安装一次，即可在多种 agent 里使用。

## 安装

发布到 [skills.sh](https://skills.sh) 没有单独的提交流程：把本仓库公开，别人用 CLI 安装后会通过安装量自动出现在市场上。

```bash
npx skills add maizhibin/skills
```

只装某一个 skill：

```bash
npx skills add maizhibin/skills --skill md-to-pdf
```

全局安装（跨项目可用）：

```bash
npx skills add maizhibin/skills -g
```

`npx skills` 会按本机已安装的 agent，把 skill 装到对应目录，例如：

| Agent | 全局目录 |
| --- | --- |
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.codex/skills/` / `~/.agents/skills/` |
| OpenCode | `~/.config/opencode/skills/` |
| Cursor | `~/.cursor/skills/` |

### Claude Code 插件市场

```text
/plugin marketplace add maizhibin/skills
```

然后浏览并安装 `agent-skills` 插件。

### 手动复制

把某个 skill 目录整份复制（或软链）到上表对应路径即可，例如：

```bash
cp -r md-to-pdf ~/.claude/skills/
```

## Skills

| Skill | 做什么 |
| --- | --- |
| [md-to-pdf](./md-to-pdf) | 把 Markdown 转成 PDF（HTML + Chrome 无头打印，支持中文和表格） |

## 仓库约定

```text
skills/                  # 本仓库
├── AGENTS.md            # 给所有 coding agent 的仓库约定
├── CLAUDE.md            # Claude Code 补充（插件市场）
├── README.md            # 英文
├── README.zh-CN.md      # 中文
├── LICENSE
├── .claude-plugin/      # Claude Code marketplace 清单
└── md-to-pdf/           # 一个 skill
    ├── SKILL.md         # 必需：英文说明（agent 默认加载）
    ├── SKILL.zh-CN.md   # 中文说明（步骤相同）
    ├── requirements.txt
    └── scripts/
```

新增 skill：在仓库根目录建同名文件夹，放入 `SKILL.md`（`name` 必须与目录名一致），并在 `.claude-plugin/marketplace.json` 的 `skills` 列表里补上路径。

## License

MIT
