# CLAUDE.md

This is a cross-agent **skill package**. Follow [AGENTS.md](./AGENTS.md) for layout, authoring rules, and how to add a skill.

This file only covers Claude Code.

## Before commit

If a skill's `scripts/` or other executable code changed, run a security review and show findings to the user **before** committing. See [AGENTS.md](./AGENTS.md) ("Before commit: security review"). Docs-only changes skip this gate.

## Plugin marketplace

Manifest: `.claude-plugin/marketplace.json`.

Users install with:

```text
/plugin marketplace add maizhibin/skills
```

Then install the `agent-skills` plugin. Skills listed under `plugins[].skills` must stay in sync with every top-level skill directory.

When you add or rename a skill:

1. Follow the checklist in [AGENTS.md](./AGENTS.md).
2. Set `plugins[0].skills` to the new relative path, for example `"./md-to-pdf"`.
3. Keep `source` as `"./"` (skills live at the repo root, not under a nested `skills/` folder).

## Running bundled scripts

Do not rely on `${CLAUDE_SKILL_DIR}` alone. Other agents ignore it, and this repo publishes one skill to many tools.

Use the portable form from AGENTS.md:

```bash
SKILL_DIR="<absolute path of the directory containing this SKILL.md>"
python3 "$SKILL_DIR/scripts/<script>.py" ...
```

If you are only executing inside Claude Code and the substitution is already expanded, you may still pass that absolute path as `SKILL_DIR`. Never instruct users or other agents to depend on the unevaluated `${CLAUDE_SKILL_DIR}` string.

## Language

- `SKILL.md` is English (what Claude loads by default).
- `SKILL.zh-CN.md` is Chinese, same steps.
- If the user writes in Chinese, read `SKILL.zh-CN.md` from that skill directory after loading `SKILL.md`.
