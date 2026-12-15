from __future__ import annotations

import re
from typing import Mapping

from .sections import Section

_KEY = re.compile(r"^[a-z_]+$")


class Portfolio:
    def __init__(self) -> None:
        self._sections: dict[str, Section] = {}

    def add_section(self, key: str, section: Section) -> None:
        if not isinstance(key, str) or not _KEY.match(key):
            raise ValueError(f"섹션 key 는 영어 소문자와 _ 만 쓸 수 있습니다: {key!r}")
        if key in self._sections:
            raise ValueError(f"이미 있는 섹션입니다: {key}")
        if not isinstance(section, Section):
            raise TypeError("Section 객체만 넣을 수 있습니다")
        self._sections[key] = section

    def section(self, key: str) -> Section:
        return self._sections[key]

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(self._sections)

    def render(self, renderer) -> dict[str, str]:
        return {key: section.render(renderer) for key, section in self._sections.items()}


class Template:
    _MARK = re.compile(r"\{\{(\w+)\}\}")

    def __init__(self, text: str) -> None:
        self._text = text
        self._marks = frozenset(self._MARK.findall(text))

    @property
    def marks(self) -> frozenset[str]:
        return self._marks

    def fill(self, parts: Mapping[str, str]) -> str:
        # {{key}} 자리와 넣을 내용이 하나라도 안 맞으면 만들지 않음
        missing = self._marks - set(parts)
        unused = set(parts) - self._marks
        if missing:
            raise ValueError(f"채울 내용이 없는 자리: {sorted(missing)}")
        if unused:
            raise ValueError(f"틀에 자리가 없는 섹션: {sorted(unused)}")
        return self._MARK.sub(lambda match: parts[match.group(1)], self._text)
