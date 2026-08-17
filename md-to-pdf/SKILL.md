---
name: md-to-pdf
description: "Convert Markdown (.md) documents to PDF via HTML and Chrome headless print, with Chinese font and table support. Use when the user asks to export, convert, generate, or print a Markdown file as PDF (输出为PDF / 转成PDF / md转pdf / markdown to pdf)."
license: MIT
compatibility: "Requires Python 3.9+, the markdown package (pip install markdown), and Google Chrome or Chromium. Works on macOS, Linux, and Windows."
metadata:
  author: maizhibin
  version: "1.0.0"

---

# Markdown to PDF

English | [中文](./SKILL.zh-CN.md)

Convert `.md` to PDF: Markdown -> HTML (with table styles) -> Chrome `--print-to-pdf`.

Chinese instructions are in [SKILL.zh-CN.md](./SKILL.zh-CN.md) in this skill directory. Follow that file when the user writes in Chinese; the procedure is the same.

## When to use

Run this skill when the user wants to:

- export / convert / generate / print Markdown as PDF
- "md to pdf" / "markdown to pdf"
- 输出为 PDF / 转成 PDF / 生成 PDF / 导出 PDF / md转pdf

## Steps

1. Confirm the input Markdown path. If no output path is given, write a `.pdf` with the same name in the same directory.
2. **Run the bundled script** (do not rewrite the conversion logic).

The script is `scripts/md_to_pdf.py` in **this skill directory** (the folder that contains this `SKILL.md`), not the project root. The agent shell CWD is usually the user project, so call the script with an absolute path:

```bash
SKILL_DIR="<absolute path of the directory containing this SKILL.md>"
python3 "$SKILL_DIR/scripts/md_to_pdf.py" "<input.md>" -o "<output.pdf>"
```

Windows (PowerShell):

```powershell
$SKILL_DIR = "<absolute path of the directory containing this SKILL.md>"
python "$SKILL_DIR\scripts\md_to_pdf.py" "<input.md>" -o "<output.pdf>"
```

If `python3` is missing, use `python`.

3. If the `markdown` package is missing:

```bash
python3 -m pip install markdown
# or in a project venv:
.venv/bin/pip install markdown
```

Dependencies are listed in `requirements.txt` in this skill directory. Re-run with the same Python after installing.

4. If Chrome is not found: ask the user to install Google Chrome / Chromium, or pass `--chrome "/path/to/chrome"`.
5. Tell the user the absolute path of the generated PDF. Do not commit it unless asked.

## Options

| Option | Meaning |
| --- | --- |
| `markdown` | Required. Input `.md` path |
| `-o` / `--output` | Optional. Output `.pdf` (default: same name, same directory) |
| `--keep-html` | Keep the intermediate HTML for layout debugging |
| `--chrome` | Path to the Chrome / Chromium binary |
| `--lang` | CLI message language: `en` or `zh` (default: English, unless the system locale is Chinese) |

## Notes

- Requires local Chrome / Chromium. Layout depends on system Chinese fonts (PingFang SC / Noto Sans SC / Microsoft YaHei).
- The script already encodes Chinese paths correctly. Do not switch to a workaround that breaks Chinese paths.
- Do not hardcode a product-specific install path (for example `~/.cursor/skills/`). This skill may live under Claude Code, Codex, OpenCode, Cursor, or similar. Always resolve paths from the directory that contains this `SKILL.md`.
- If the current repo also has a local `scripts/md_to_pdf.py`, still use this skill's script unless the user explicitly asks to use the repo copy.
