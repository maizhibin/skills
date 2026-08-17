---
name: md-to-pdf
description: >-
  Convert Markdown (.md) documents to PDF via HTML and Chrome headless print,
  with Chinese font and table support. Use when the user asks to export, convert,
  generate, or print a Markdown file as PDF (输出为PDF / 转成PDF / md转pdf / markdown to pdf).
license: MIT
compatibility: >-
  Requires Python 3.9+, the `markdown` package (`pip install markdown`),
  and Google Chrome or Chromium. Works on macOS, Linux, and Windows.
metadata:
  author: maizhibin
  version: "1.0.0"
---

# Markdown → PDF

将 `.md` 转为 PDF：Markdown → HTML（含表格样式）→ Chrome `--print-to-pdf`。

Convert `.md` to PDF: Markdown → HTML (tables styled) → Chrome `--print-to-pdf`.

## 何时使用 / When to use

用户提到以下意图时执行本 skill：

- 「输出为 PDF」「转成 PDF」「生成 PDF」「导出 PDF」
- 「md to pdf」「markdown 转 pdf」「markdown to pdf」

## 执行步骤 / Steps

1. 确认目标 Markdown 路径；未指定输出时，默认与 `.md` 同目录、同名 `.pdf`。
2. **优先执行本 skill 自带脚本**（不要重写转换逻辑）。

脚本在 **本 skill 目录**（即本 `SKILL.md` 所在文件夹）下的 `scripts/md_to_pdf.py`，不是当前项目根目录。Agent 的 shell CWD 通常是用户项目，因此必须用 skill 目录的绝对路径调用：

```bash
SKILL_DIR="<absolute path of the directory containing this SKILL.md>"
python3 "$SKILL_DIR/scripts/md_to_pdf.py" "<input.md>" -o "<output.pdf>"
```

Windows（PowerShell）：

```powershell
$SKILL_DIR = "<absolute path of the directory containing this SKILL.md>"
python "$SKILL_DIR\scripts\md_to_pdf.py" "<input.md>" -o "<output.pdf>"
```

若本机没有 `python3`，改用 `python`。

3. 若报缺少 `markdown`：

```bash
python3 -m pip install markdown
# 或项目虚拟环境：
.venv/bin/pip install markdown
```

依赖也写在本 skill 的 `requirements.txt`。装好后用同一 Python 再跑脚本。

4. 若报找不到 Chrome：提示安装 Google Chrome / Chromium，或加 `--chrome "/path/to/chrome"`。
5. 完成后告知生成的 PDF 绝对路径；不要主动提交 git。

## 常用参数 / Options

| 参数 | 说明 |
| --- | --- |
| `markdown` | 必填，输入 `.md` 路径 |
| `-o` / `--output` | 可选，输出 `.pdf`（默认同名同目录） |
| `--keep-html` | 保留中间 HTML，便于排查排版 |
| `--chrome` | 指定 Chrome/Chromium 可执行文件 |

## 注意 / Notes

- 需要本机 Chrome/Chromium；排版依赖系统中文字体（如 PingFang SC / Noto Sans SC / Microsoft YaHei）。
- 脚本已处理中文路径编码；不要改用不支持中文路径的临时方案。
- 不要把路径写死成某个产品的安装目录（例如 `~/.cursor/skills/`）。本 skill 可能被安装到 Claude Code、Codex、OpenCode、Cursor 等不同位置，一律以本 `SKILL.md` 所在目录为准。
- 若当前仓库已有本地 `scripts/md_to_pdf.py`，仍用本 skill 自带脚本；仅当用户明确要求用仓库脚本时再改用本地版。
