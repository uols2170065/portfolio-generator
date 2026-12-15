from __future__ import annotations

from html import escape
from typing import Protocol, Sequence

from .model import Bullet, Image, Link


class Renderer(Protocol):
    def heading(self, level: int, text: str) -> str: ...
    def paragraph(self, lines: Sequence[str | Link], small: bool = False) -> str: ...
    def bullets(self, items: Sequence[Bullet]) -> str: ...
    def table(self, rows: Sequence[Sequence[str]]) -> str: ...
    def image(self, image: Image) -> str: ...


class HtmlRenderer:
    def heading(self, level: int, text: str) -> str:
        return f"<h{level}>{escape(text)}</h{level}>"

    def paragraph(self, lines: Sequence[str | Link], small: bool = False) -> str:
        css = ' class="small"' if small else ""
        body = "<br>\n  ".join(self._inline(line) for line in lines)
        return f"<p{css}>\n  {body}\n</p>"

    def bullets(self, items: Sequence[Bullet]) -> str:
        return "\n".join(self._bullet_lines(items, depth=0))

    def table(self, rows: Sequence[Sequence[str]]) -> str:
        lines = ["<table>"]
        for row in rows:
            cells = "".join(f"<td>{escape(cell)}</td>" for cell in row)
            lines.append(f"  <tr>{cells}</tr>")
        lines.append("</table>")
        return "\n".join(lines)

    def image(self, image: Image) -> str:
        img = f'<img src="{escape(image.src, quote=True)}" alt="{escape(image.alt, quote=True)}">'
        caption = f'\n  <span class="small">{escape(image.caption)}</span>' if image.caption else ""
        return f"<p>\n  {img}{caption}\n</p>"

    def _inline(self, part: str | Link) -> str:
        if isinstance(part, Link):
            return f'{escape(part.label)}<a href="{escape(part.url, quote=True)}">{escape(part.text)}</a>'
        return escape(part)

    def _bullet_lines(self, items: Sequence[Bullet], depth: int) -> list[str]:
        pad = "    " * depth
        lines = [f"{pad}<ul>"]
        for item in items:
            if item.children:
                lines.append(f"{pad}  <li>{escape(item.text)}")
                lines.extend(self._bullet_lines(item.children, depth + 1))
                lines.append(f"{pad}  </li>")
            else:
                lines.append(f"{pad}  <li>{escape(item.text)}</li>")
        lines.append(f"{pad}</ul>")
        return lines


class MarkdownRenderer:
    def heading(self, level: int, text: str) -> str:
        return f"{'#' * level} {text}"

    def paragraph(self, lines: Sequence[str | Link], small: bool = False) -> str:
        return "  \n".join(self._inline(line) for line in lines)

    def bullets(self, items: Sequence[Bullet]) -> str:
        return "\n".join(self._bullet_lines(items, depth=0))

    def table(self, rows: Sequence[Sequence[str]]) -> str:
        # 머리글 없는 표는 마크다운에서 이상해서 목록으로 출력
        return "\n".join("- " + " · ".join(cell for cell in row if cell) for row in rows)

    def image(self, image: Image) -> str:
        caption = f"  \n*{image.caption}*" if image.caption else ""
        return f"![{image.alt}]({image.src}){caption}"

    def _inline(self, part: str | Link) -> str:
        if isinstance(part, Link):
            return f"{part.label}[{part.text}]({part.url})"
        return part

    def _bullet_lines(self, items: Sequence[Bullet], depth: int) -> list[str]:
        lines = []
        for item in items:
            lines.append(f"{'  ' * depth}- {item.text}")
            lines.extend(self._bullet_lines(item.children, depth + 1))
        return lines
