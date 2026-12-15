"""
python generate.py          -> output/ 에 index.html, summary.md 생성
python generate.py <폴더>   -> <폴더>/index.html 생성 (개인 페이지 저장소에 바로 반영할 때)
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

from portfolio.loader import load_portfolio
from portfolio.page import Template
from portfolio.renderers import HtmlRenderer, MarkdownRenderer

ROOT = Path(__file__).resolve().parent


def build(data_path: Path, template_path: Path) -> tuple[str, str]:
    portfolio = load_portfolio(data_path)
    template = Template(template_path.read_text(encoding="utf-8"))
    html = template.fill(portfolio.render(HtmlRenderer()))
    markdown = "\n\n".join(portfolio.render(MarkdownRenderer()).values()) + "\n"
    return html, markdown


def main(argv: list[str]) -> int:
    out_dir = Path(argv[1]) if len(argv) > 1 else ROOT / "output"
    try:
        html, markdown = build(ROOT / "data" / "portfolio.json", ROOT / "templates" / "page.html")
    except (ValueError, TypeError, KeyError) as error:
        # 다 만들기 전에 실패하면 파일은 안 건드림
        print(f"생성 실패 (파일은 바뀌지 않았습니다): {error}", file=sys.stderr)
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(html, encoding="utf-8")
    shutil.copytree(ROOT / "assets", out_dir, dirs_exist_ok=True)
    if out_dir == ROOT / "output":
        (out_dir / "summary.md").write_text(markdown, encoding="utf-8")
    print(f"생성 완료: {out_dir / 'index.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
