---
name: md-to-pdf
description: "将 Markdown (.md) 文档转为 PDF（经 HTML，由 Chrome 无头打印），支持中文字体和表格。在用户要求导出、转换、生成或打印 Markdown 为 PDF 时使用（输出为PDF / 转成PDF / md转pdf / markdown to pdf）。"
license: MIT
compatibility: "需要 Python 3.9+、markdown 包（pip install markdown），以及 Google Chrome 或 Chromium。支持 macOS、Linux、Windows。"
metadata:
  author: maizhibin
  version: "1.0.0"

---

# Markdown 转 PDF

[English](./SKILL.md) | 中文

将 `.md` 转为 PDF：Markdown -> HTML（含表格样式）-> Chrome `--print-to-pdf`。

Agent 默认加载同目录下的 [SKILL.md](./SKILL.md)（英文）。本文是中文说明，步骤与英文版一致。

## 何时使用

用户提到以下意图时执行本 skill：

- 输出为 PDF / 转成 PDF / 生成 PDF / 导出 PDF
- md to pdf / markdown 转 pdf / markdown to pdf

## 执行步骤

1. 确认目标 Markdown 路径；未指定输出时，默认与 `.md` 同目录、同名 `.pdf`。
2. **优先执行本 skill 自带脚本**（不要重写转换逻辑）。

脚本在 **本 skill 目录**（即本文件所在文件夹）下的 `scripts/md_to_pdf.py`，不是当前项目根目录。Agent 的 shell CWD 通常是用户项目，因此必须用 skill 目录的绝对路径调用：

```bash
SKILL_DIR="<本 SKILL.md 所在目录的绝对路径>"
python3 "$SKILL_DIR/scripts/md_to_pdf.py" "<input.md>" -o "<output.pdf>"
```

Windows（PowerShell）：

```powershell
$SKILL_DIR = "<本 SKILL.md 所在目录的绝对路径>"
python "$SKILL_DIR\scripts\md_to_pdf.py" "<input.md>" -o "<output.pdf>"
```

若本机没有 `python3`，改用 `python`。

3. 若报缺少 `markdown`：

```bash
python3 -m pip install markdown
# 或项目虚拟环境：
.venv/bin/pip install markdown
```

依赖写在本 skill 的 `requirements.txt`。装好后用同一 Python 再跑脚本。

4. 若报找不到 Chrome：提示安装 Google Chrome / Chromium，或加 `--chrome "/path/to/chrome"`。
5. 完成后告知生成的 PDF 绝对路径；不要主动提交 git。

## 常用参数

| 参数 | 说明 |
| --- | --- |
| `markdown` | 必填，输入 `.md` 路径 |
| `-o` / `--output` | 可选，输出 `.pdf`（默认同名同目录） |
| `--keep-html` | 保留中间 HTML，便于排查排版 |
| `--chrome` | 指定 Chrome / Chromium 可执行文件 |
| `--lang` | 命令行提示语言：`en` 或 `zh`（默认英语；系统语言为中文时用中文） |

## 注意

- 需要本机 Chrome / Chromium；排版依赖系统中文字体（如 PingFang SC / Noto Sans SC / Microsoft YaHei）。
- 脚本已处理中文路径编码；不要改用不支持中文路径的临时方案。
- 不要把路径写死成某个产品的安装目录（例如 `~/.cursor/skills/`）。本 skill 可能被安装到 Claude Code、Codex、OpenCode、Cursor 等不同位置，一律以本 `SKILL.md` 所在目录为准。
- 若当前仓库已有本地 `scripts/md_to_pdf.py`，仍用本 skill 自带脚本；仅当用户明确要求用仓库脚本时再改用本地版。
