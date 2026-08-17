# AGENTS.md

This repository is a **skill package** for tools that follow the [Agent Skills](https://agentskills.io) standard (Claude Code, Codex, OpenCode, Cursor, and others).

Each **top-level directory** (except dot-directories and docs) is one skill. Do not nest skills under `skills/`.

Human docs: [README.md](./README.md) (English) and [README.zh-CN.md](./README.zh-CN.md) (Chinese).

## Layout

```text
.
├── AGENTS.md                  # this file (all agents)
├── CLAUDE.md                  # Claude Code extras
├── README.md / README.zh-CN.md
├── LICENSE                    # MIT
├── .claude-plugin/marketplace.json
└── <skill-name>/
    ├── SKILL.md               # required; English; agent entry
    ├── SKILL.zh-CN.md         # Chinese; same procedure
    ├── requirements.txt       # if the skill has Python deps
    ├── scripts/               # bundled executables
    ├── references/            # optional, load on demand
    └── assets/                # optional static files
```

## Working in this repo

- The user often writes in Chinese. Keep `SKILL.md` (English) and `SKILL.zh-CN.md` in sync. Do not leave one language stale.
- Do not rewrite a bundled script's conversion or business logic unless the user asks. Prefer running `scripts/` as-is.
- Do not commit or push unless the user asks.
- Do not hardcode product install paths such as `~/.cursor/skills/` or `~/.claude/skills/`. A skill may be copied or symlinked anywhere.

## Before commit: security review

If the change set includes **executable skill code**, finish a security review **before** `git commit`. Docs-only edits (README, `SKILL.md` / `SKILL.zh-CN.md` with no new commands) do not need this gate.

Treat these as executable (in-scope):

- anything under a skill's `scripts/`
- other runnable files added to a skill (`.py`, `.sh`, `.js`, `.mjs`, `.ts`, and similar)
- `SKILL.md` / `SKILL.zh-CN.md` edits that add new shell, Python, or other commands the agent is told to run

Review at least:

- command injection (user paths interpolated into a shell)
- path traversal and writes outside the intended output path
- unexpected network calls
- secret or credential leakage
- `subprocess` / `eval` / dynamic code execution

Do not commit until the user has seen the findings (or that there were none). Do not skip the review because the skill is "only for local use".

## Authoring a skill

Follow [agentskills.io/specification](https://agentskills.io/specification).

1. Create `<skill-name>/` at the repo root. The folder name must match `name` in frontmatter (lowercase, digits, hyphens; no leading/trailing/consecutive hyphens).
2. Add `SKILL.md` with YAML frontmatter. Required fields: `name`, `description`. Recommended: `license: MIT`, `compatibility` (only if there are env requirements), `metadata.author` / `metadata.version`.
3. `description` must say **what** the skill does and **when** to use it, and include trigger phrases (English and Chinese when relevant). Max 1024 characters.
4. Add `SKILL.zh-CN.md` with the same steps. Link the two files at the top of the body (`English | [中文](./SKILL.zh-CN.md)` and the reverse).
5. Append the skill path to `.claude-plugin/marketplace.json` → `plugins[].skills` (for example `"./my-skill"`).
6. Update the skill table and directory tree in both READMEs.

### Frontmatter (preview-safe)

Markdown preview treats `>` as a blockquote and a closing `---` as a heading underline.

- Put `description` and `compatibility` in **one-line quoted strings**. Do not use `>-` or `|` folded/block scalars.
- Keep a blank line between the last YAML field and the closing `---`.
- Do not put Markdown `#` comments inside the YAML block.

### Scripts

- Put executables in `scripts/` next to `SKILL.md`.
- Tell the agent to resolve the skill directory (the folder that contains `SKILL.md`), then run with an absolute path. Shell CWD is the user project, not the skill folder:

```bash
SKILL_DIR="<absolute path of the directory containing this SKILL.md>"
python3 "$SKILL_DIR/scripts/<script>.py" ...
```

- Do not use `${CLAUDE_SKILL_DIR}` as the only path. It is empty outside Claude Code.
- Document dependencies in `requirements.txt` or the skill `compatibility` field. Scripts should print actionable errors (missing package, missing Chrome, and so on).

### Body

- Keep `SKILL.md` under 500 lines. Put long detail in `references/` and link it one level deep.
- Prefer a bundled script over asking the agent to reimplement fragile logic.
- After the task, report output paths. Do not git-commit generated artifacts unless asked.

## Adding a new skill (checklist)

- [ ] `<name>/SKILL.md` with valid frontmatter; `name` equals folder name
- [ ] `<name>/SKILL.zh-CN.md` with the same steps
- [ ] Language switcher links in both files
- [ ] `scripts/` and `requirements.txt` if needed
- [ ] `.claude-plugin/marketplace.json` updated
- [ ] Both READMEs updated
- [ ] `npx skills add . --list` shows the new skill
- [ ] If `scripts/` or other executable code changed: security review done, user saw the result
