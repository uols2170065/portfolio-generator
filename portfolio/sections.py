from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable

from .model import Certificate, Project, require_text


class Section(ABC):
    entry_type: type = object

    def __init__(self, title: str) -> None:
        self._title = require_text(title, "섹션 제목")
        self._entries: list = []

    @property
    def title(self) -> str:
        return self._title

    @property
    def entries(self) -> tuple:
        # 내부 리스트 대신 복사본을 돌려준다
        return tuple(self._entries)

    def add(self, entry) -> None:
        self.add_all([entry])

    def add_all(self, entries: Iterable) -> None:
        new_entries = list(entries)
        seen = {entry.title for entry in self._entries}

        # 전부 검사한 뒤에 추가 -> 중간에 실패하면 하나도 안 들어감
        for entry in new_entries:
            if not isinstance(entry, self.entry_type):
                raise TypeError(f"{type(self).__name__} 에는 {self.entry_type.__name__} 만 넣을 수 있습니다")
            if entry.title in seen:
                raise ValueError(f"이미 있는 항목입니다: {entry.title}")
            seen.add(entry.title)

        self._entries.extend(new_entries)

    def render(self, renderer) -> str:
        return "\n\n".join([renderer.heading(2, self._title), *self._body(renderer)])

    @abstractmethod
    def _body(self, renderer) -> list[str]:
        ...


class ProjectSection(Section):
    entry_type = Project

    def _body(self, renderer) -> list[str]:
        return [project.render(renderer, number)
                for number, project in enumerate(self._entries, start=1)]


class CertificateSection(Section):
    entry_type = Certificate

    def _body(self, renderer) -> list[str]:
        return [renderer.table([certificate.cells() for certificate in self._entries])]
