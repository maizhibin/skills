#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""将 Markdown 转为 PDF（Markdown → HTML → Chrome 无头打印）。

依赖：
  - Python 包 markdown：pip install markdown
  - 本机已安装 Google Chrome / Chromium（常见路径可自动探测）

示例：
  python scripts/md_to_pdf.py docs/报告.md
  python scripts/md_to_pdf.py docs/报告.md -o out/报告.pdf
  python scripts/md_to_pdf.py docs/报告.md --keep-html
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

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
        raise FileNotFoundError(f"指定的 Chrome 不存在: {path}")

    # 先走固定路径（macOS/Linux 原有候选），再补 Windows 常见路径，最后才查 PATH
    for candidate in CHROME_CANDIDATES + _windows_chrome_candidates():
        if candidate.is_file():
            return candidate

    from_path = _chrome_from_path()
    if from_path is not None:
        return from_path

    raise FileNotFoundError(
        "未找到 Google Chrome / Chromium。"
        "请安装 Chrome，或用 --chrome 指定可执行文件路径。"
    )


def md_to_html(md_text: str, title: str) -> str:
    """Markdown 转完整 HTML 文档（含表格等扩展）。"""
    try:
        import markdown
    except ImportError as exc:
        raise SystemExit(
            "缺少依赖 markdown。请先执行：\n"
            "  pip install markdown\n"
            "或在项目虚拟环境中：\n"
            "  .venv/bin/pip install markdown"
        ) from exc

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
            f"Chrome 生成 PDF 失败（exit={result.returncode}）。\n{detail}"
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
        raise FileNotFoundError(f"找不到 Markdown 文件: {md_path}")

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
        description="将 Markdown 转为 PDF（经 HTML，由 Chrome 无头打印）",
    )
    parser.add_argument(
        "markdown",
        help="输入 Markdown 文件路径",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="输出 PDF 路径（默认: 与 Markdown 同名、同目录）",
    )
    parser.add_argument(
        "--chrome",
        default=None,
        help="Chrome/Chromium 可执行文件路径（可选）",
    )
    parser.add_argument(
        "--keep-html",
        action="store_true",
        help="保留中间 HTML 文件（与 PDF 同目录）",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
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
        print(f"错误: {exc}", file=sys.stderr)
        return 1

    size_kb = out.stat().st_size / 1024
    print(f"已生成: {out} ({size_kb:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
