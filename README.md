# skills

English | [中文](./README.zh-CN.md)

A skill package for AI tools that follow the [Agent Skills](https://agentskills.io) standard, including Claude Code, Codex, OpenCode, and Cursor. Each subdirectory at the repo root is one skill.

Install once, use across agents.

## Install

There is no separate submission flow for [skills.sh](https://skills.sh). Make this repository public; listings appear from install telemetry after people run:

```bash
npx skills add maizhibin/skills
```

Install a single skill:

```bash
npx skills add maizhibin/skills --skill md-to-pdf
```

Install globally (available across projects):

```bash
npx skills add maizhibin/skills -g
```

`npx skills` copies each skill into the directories used by agents installed on the machine, for example:

| Agent | Global directory |
| --- | --- |
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.codex/skills/` / `~/.agents/skills/` |
| OpenCode | `~/.config/opencode/skills/` |
| Cursor | `~/.cursor/skills/` |

### Claude Code plugin marketplace

```text
/plugin marketplace add maizhibin/skills
```

Then browse and install the `agent-skills` plugin.

### Manual copy

Copy (or symlink) a skill directory into the matching path above:

```bash
cp -r md-to-pdf ~/.claude/skills/
```

## Skills

| Skill | What it does |
| --- | --- |
| [md-to-pdf](./md-to-pdf) | Convert Markdown to PDF (HTML + Chrome headless print, with Chinese fonts and tables) |

## Repository layout

```text
skills/                  # this repository
├── AGENTS.md            # instructions for all coding agents
├── CLAUDE.md            # Claude Code extras (plugin marketplace)
├── README.md            # English
├── README.zh-CN.md      # Chinese
├── LICENSE
├── .claude-plugin/      # Claude Code marketplace manifest
└── md-to-pdf/           # one skill
    ├── SKILL.md         # required: English instructions for agents
    ├── SKILL.zh-CN.md   # Chinese instructions (same steps)
    ├── requirements.txt
    └── scripts/
```

To add a skill: create a same-named folder at the repo root, put `SKILL.md` in it (`name` must match the directory name), and append the path to the `skills` list in `.claude-plugin/marketplace.json`.

## License

MIT
