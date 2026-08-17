#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Convert Markdown to PDF (Markdown -> HTML -> Chrome headless print).

将 Markdown 转为 PDF（Markdown -> HTML -> Chrome 无头打印）。

CLI messages default to English. Chinese is used only when the system locale
is Chinese, or when --lang zh is passed.

Dependencies:
  - Python package markdown: pip install markdown
  - Local Google Chrome / Chromium (common paths are auto-detected)

Examples:
  python scripts/md_to_pdf.py docs/report.md
  python scripts/md_to_pdf.py docs/报告.md -o out/报告.pdf
  python scripts/md_to_pdf.py docs/report.md --keep-html
"""

from __future__ import annotations

import argparse
import locale
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

# CLI 提示语言：默认英语；仅中文 locale 或 --lang zh 时用中文，避免英文环境被中文提示干扰。
_LANG = "en"

# 用户可见文案（帮助、报错、完成提示）。转换逻辑不走这里。
_MESSAGES: dict[str, dict[str, str]] = {
    "en": {
        "parser_desc": "Convert Markdown to PDF (via HTML, Chrome headless print)",
        "help_markdown": "Input Markdown file path",
        "help_output": "Output PDF path (default: same name and directory as the Markdown file)",
        "help_chrome": "Path to the Chrome/Chromium executable (optional)",
        "help_keep_html": "Keep the intermediate HTML next to the PDF",
        "help_lang": "CLI language: en or zh (default: English, unless the system locale is Chinese)",
        "chrome_explicit_missing": "Specified Chrome not found: {path}",
        "chrome_not_found": (
            "Google Chrome / Chromium not found. "
            "Install Chrome, or pass --chrome with the executable path."
        ),
        "md_missing_pkg": (
            "Missing Python package markdown. Install it with:\n"
            "  pip install markdown\n"
            "or in a project venv:\n"
            "  .venv/bin/pip install markdown"
        ),
        "chrome_pdf_fail": "Chrome failed to generate PDF (exit={code}).\n{detail}",
        "md_not_found": "Markdown file not found: {path}",
        "error_prefix": "Error: {exc}",
        "done": "Wrote: {path} ({size:.1f} KB)",
    },
    "zh": {
        "parser_desc": "将 Markdown 转为 PDF（经 HTML，由 Chrome 无头打印）",
        "help_markdown": "输入 Markdown 文件路径",
        "help_output": "输出 PDF 路径（默认: 与 Markdown 同名、同目录）",
        "help_chrome": "Chrome/Chromium 可执行文件路径（可选）",
        "help_keep_html": "保留中间 HTML 文件（与 PDF 同目录）",
        "help_lang": "命令行提示语言：en 或 zh（默认英语；系统语言为中文时用中文）",
        "chrome_explicit_missing": "指定的 Chrome 不存在: {path}",
        "chrome_not_found": (
            "未找到 Google Chrome / Chromium。"
            "请安装 Chrome，或用 --chrome 指定可执行文件路径。"
        ),
        "md_missing_pkg": (
            "缺少依赖 markdown。请先执行：\n"
            "  pip install markdown\n"
            "或在项目虚拟环境中：\n"
            "  .venv/bin/pip install markdown"
        ),
        "chrome_pdf_fail": "Chrome 生成 PDF 失败（exit={code}）。\n{detail}",
        "md_not_found": "找不到 Markdown 文件: {path}",
        "error_prefix": "错误: {exc}",
        "done": "已生成: {path} ({size:.1f} KB)",
    },
}


def _looks_chinese(tag: str) -> bool:
    """判断 locale / --lang 值是否表示中文。"""
    # LANGUAGE=zh_CN:en 只看第一段
    first = tag.strip().lower().replace("-", "_").split(":")[0]
    return first == "zh" or first.startswith("zh_") or first.startswith("chinese")


def peek_cli_lang(argv: list[str] | None) -> str | None:
    """在 argparse 之前读取 --lang，以便 -h 帮助文本也用对语言。"""
    args = list(sys.argv[1:] if argv is None else argv)
    for index, item in enumerate(args):
        if item == "--lang" and index + 1 < len(args) and not args[index + 1].startswith("-"):
            return args[index + 1]
        if item.startswith("--lang="):
            return item.split("=", 1)[1]
    return None


def detect_lang(cli_lang: str | None = None) -> str:
    """解析提示语言：--lang 优先，否则看 locale；看不出中文则英语。"""
    if cli_lang:
        return "zh" if _looks_chinese(cli_lang) else "en"
    for key in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
        value = os.environ.get(key) or ""
        # C/POSIX 视为未设置，继续往下探
        if not value or value == "C" or value == "POSIX" or value.startswith("C."):
            continue
        return "zh" if _looks_chinese(value) else "en"
    # Windows 常没有 LANG：启用用户默认 locale 后再判断，看不出中文则英语
    try:
        locale.setlocale(locale.LC_CTYPE, "")
    except locale.Error:
        pass
    try:
        loc = locale.getlocale()[0] or ""
    except Exception:
        loc = ""
    return "zh" if _looks_chinese(loc) else "en"


def set_lang(lang: str) -> None:
    """设置当前 CLI 提示语言。"""
    global _LANG
    _LANG = "zh" if lang == "zh" else "en"


def t(key: str, **kwargs: object) -> str:
    """取当前语言的提示文案；缺键时回退到英语。"""
    table = _MESSAGES.get(_LANG) or _MESSAGES["en"]
    text = table.get(key) or _MESSAGES["en"][key]
    return text.format(**kwargs) if kwargs else text

# macOS / 常见 Linux 下 Chrome 可执行文件候选路径（顺序保持不变，避免改变已有探测结果）
CHROME_CANDIDATES = [
    Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
    Path("/Applications/Chromium.app/Contents/MacOS/Chromium"),
    Path("/usr/bin/google-chrome"),
    Path("/usr/bin/chromium-browser"),
    Path("/usr/bin/chromium"),
]


def _windows_chrome_candidates() -> list[Path]:
    """Windows 常见 Chrome 安装路径；仅在对应环境变量存在时加入，不影响 macOS/Linux。"""
    candidates: list[Path] = []
    # PROGRAMFILES / PROGRAMFILES(X86) / LOCALAPPDATA 是 Windows 标准安装前缀
    for env_key, suffix in (
        ("PROGRAMFILES", r"Google\Chrome\Application\chrome.exe"),
        ("PROGRAMFILES(X86)", r"Google\Chrome\Application\chrome.exe"),
        ("LOCALAPPDATA", r"Google\Chrome\Application\chrome.exe"),
    ):
        root = os.environ.get(env_key)
        if root:
            candidates.append(Path(root) / suffix)
    return candidates


def _chrome_from_path() -> Path | None:
    """从 PATH 里找 chrome/chromium（Linux 包管理安装、Windows 把 chrome 加入 PATH 时）。"""
    for name in (
        "google-chrome",
        "google-chrome-stable",
        "chromium-browser",
        "chromium",
        "chrome",
    ):
        found = shutil.which(name)
        if found:
            return Path(found)
    return None

# 报告排版样式（A4 + 中文字体 + 表格）
REPORT_CSS = """
@page {
  size: A4;
  margin: 18mm 16mm 18mm 16mm;
}
:root {
  color-scheme: light;
}
* { box-sizing: border-box; }
html, body {
  margin: 0;
  padding: 0;
  font-family: "PingFang SC", "Noto Sans SC", "Heiti SC", "Microsoft YaHei", sans-serif;
  font-size: 11pt;
  line-height: 1.65;
  color: #1a1a1a;
  background: #fff;
}
body {
  max-width: 100%;
  padding: 0;
}
h1 {
  font-size: 20pt;
  line-height: 1.35;
  margin: 0 0 16px;
  text-align: center;
  font-weight: 650;
  border-bottom: 2px solid #222;
  padding-bottom: 10px;
}
h2 {
  font-size: 14.5pt;
  margin: 22px 0 10px;
  padding-left: 8px;
  border-left: 4px solid #1f4e79;
  page-break-after: avoid;
}
h3 {
  font-size: 12.5pt;
  margin: 16px 0 8px;
  color: #1f4e79;
  page-break-after: avoid;
}
h4 {
  font-size: 11.5pt;
  margin: 12px 0 6px;
  page-break-after: avoid;
}
p, li { margin: 6px 0; }
ul, ol { padding-left: 1.4em; margin: 6px 0 10px; }
hr {
  border: none;
  border-top: 1px solid #ccc;
  margin: 18px 0;
}
strong { font-weight: 650; }
blockquote {
  margin: 10px 0;
  padding: 8px 12px;
  border-left: 3px solid #8aa4c0;
  background: #f5f8fb;
  color: #333;
}
table {
  width: 100%;
  border-collapse: collapse;
  margin: 10px 0 14px;
  font-size: 9.5pt;
  line-height: 1.45;
  page-break-inside: auto;
}
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th, td {
  border: 1px solid #b8b8b8;
  padding: 5px 7px;
  vertical-align: top;
  text-align: left;
}
th {
  background: #eef3f8;
  font-weight: 600;
  color: #1f4e79;
}
td { background: #fff; }
code, pre {
  font-family: "SF Mono", Menlo, Consolas, monospace;
  font-size: 8.5pt;
  line-height: 1.4;
}
code {
  background: #f2f2f2;
  padding: 1px 4px;
  border-radius: 3px;
}
pre {
  background: #f7f7f7;
  border: 1px solid #ddd;
  padding: 10px 12px;
  overflow-x: auto;
  white-space: pre-wrap;
  word-break: break-word;
  page-break-inside: avoid;
}
pre code {
  background: transparent;
  padding: 0;
}
"""


def find_chrome(explicit: str | None = None) -> Path:
    """定位 Chrome/Chromium 可执行文件。"""
    if explicit:
        path = Path(explicit).expanduser()
        if path.is_file():
            return path
        raise FileNotFoundError(t("chrome_explicit_missing", path=path))

    # 先走固定路径（macOS/Linux 原有候选），再补 Windows 常见路径，最后才查 PATH
    for candidate in CHROME_CANDIDATES + _windows_chrome_candidates():
        if candidate.is_file():
            return candidate

    from_path = _chrome_from_path()
    if from_path is not None:
        return from_path

    raise FileNotFoundError(t("chrome_not_found"))


def md_to_html(md_text: str, title: str) -> str:
    """Markdown 转完整 HTML 文档（含表格等扩展）。"""
    try:
        import markdown
    except ImportError as exc:
        raise SystemExit(t("md_missing_pkg")) from exc

    # tables: 表格；fenced_code: 代码块；nl2br/sane_lists: 列表与换行更贴近原文
    body = markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "nl2br", "sane_lists"],
    )
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<title>{title}</title>
<style>{REPORT_CSS}</style>
</head>
<body>
{body}
</body>
</html>
"""


def path_to_file_url(path: Path) -> str:
    """把本地路径转成 file:// URL（正确编码中文文件名）。"""
    resolved = path.resolve()
    # 对路径各段做 percent-encoding，避免中文路径导致 Chrome 打不开
    encoded = "/".join(quote(part) for part in resolved.parts)
    # Windows 盘符会变成 /C:/...，macOS/Linux 以 / 开头即可
    if not encoded.startswith("/"):
        encoded = "/" + encoded
    return "file://" + encoded


def html_to_pdf(chrome: Path, html_path: Path, pdf_path: Path) -> None:
    """调用 Chrome 无头模式将 HTML 打印为 PDF。"""
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    # --no-pdf-header-footer：去掉浏览器默认页眉页脚（日期/URL）
    cmd = [
        str(chrome),
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path.resolve()}",
        path_to_file_url(html_path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0 or not pdf_path.is_file():
        detail = (result.stderr or result.stdout or "").strip()
        raise RuntimeError(
            t("chrome_pdf_fail", code=result.returncode, detail=detail)
        )


def convert(
    md_path: Path,
    pdf_path: Path,
    *,
    chrome_bin: str | None = None,
    keep_html: bool = False,
) -> Path:
    """执行完整转换流程，返回生成的 PDF 路径。"""
    if not md_path.is_file():
        raise FileNotFoundError(t("md_not_found", path=md_path))

    chrome = find_chrome(chrome_bin)
    md_text = md_path.read_text(encoding="utf-8")
    # 用一级标题或文件名作为 HTML <title>
    title = md_path.stem
    for line in md_text.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            break

    html = md_to_html(md_text, title=title)

    # 默认写临时 HTML；--keep-html 时写到与 PDF 同目录
    if keep_html:
        html_path = pdf_path.with_suffix(".html")
        html_path.write_text(html, encoding="utf-8")
        html_to_pdf(chrome, html_path, pdf_path)
        return pdf_path

    with tempfile.TemporaryDirectory(prefix="md_to_pdf_") as tmp:
        html_path = Path(tmp) / f"{md_path.stem}.html"
        html_path.write_text(html, encoding="utf-8")
        html_to_pdf(chrome, html_path, pdf_path)
    return pdf_path


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=t("parser_desc"),
    )
    parser.add_argument(
        "markdown",
        help=t("help_markdown"),
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help=t("help_output"),
    )
    parser.add_argument(
        "--chrome",
        default=None,
        help=t("help_chrome"),
    )
    parser.add_argument(
        "--keep-html",
        action="store_true",
        help=t("help_keep_html"),
    )
    parser.add_argument(
        "--lang",
        choices=("en", "zh"),
        default=None,
        help=t("help_lang"),
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    # 先定语言，再 argparse，这样 --help 也跟 locale / --lang 一致
    set_lang(detect_lang(peek_cli_lang(argv)))
    args = parse_args(argv)
    if args.lang:
        set_lang(detect_lang(args.lang))

    md_path = Path(args.markdown).expanduser()
    if not md_path.is_absolute():
        md_path = (Path.cwd() / md_path).resolve()

    pdf_path = (
        Path(args.output).expanduser().resolve()
        if args.output
        else md_path.with_suffix(".pdf")
    )

    try:
        out = convert(
            md_path,
            pdf_path,
            chrome_bin=args.chrome,
            keep_html=args.keep_html,
        )
    except (FileNotFoundError, RuntimeError) as exc:
        print(t("error_prefix", exc=exc), file=sys.stderr)
        return 1

    size_kb = out.stat().st_size / 1024
    print(t("done", path=out, size=size_kb))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
