from __future__ import annotations

import re
from dataclasses import dataclass

_YEAR_MONTH = re.compile(r"^(\d{4})\.(\d{2})$")


def require_text(value: object, name: str) -> str:
    # 공백만 있는 문자열도 빈 값으로 본다
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name}은(는) 비어 있을 수 없습니다")
    return value.strip()


@dataclass(frozen=True, order=True)
class YearMonth:
    year: int
    month: int

    def __post_init__(self) -> None:
        if not 1 <= self.month <= 12:
            raise ValueError(f"월은 1~12 사이여야 합니다: {self.month}")

    @classmethod
    def parse(cls, text: object) -> YearMonth:
        match = _YEAR_MONTH.match(text.strip()) if isinstance(text, str) else None
        if match is None:
            raise ValueError(f"날짜는 YYYY.MM 형식이어야 합니다: {text!r}")
        return cls(int(match.group(1)), int(match.group(2)))

    def __str__(self) -> str:
        return f"{self.year}.{self.month:02d}"


@dataclass(frozen=True)
class Period:
    start: YearMonth
    end: YearMonth

    def __post_init__(self) -> None:
        if self.end < self.start:
            raise ValueError(f"종료({self.end})가 시작({self.start})보다 빠를 수 없습니다")

    @classmethod
    def parse(cls, start: str, end: str | None = None) -> Period:
        first = YearMonth.parse(start)
        last = YearMonth.parse(end) if end is not None else first
        return cls(first, last)

    def __str__(self) -> str:
        if self.start == self.end:
            return str(self.start)                       # 2026.06
        if self.start.year == self.end.year:
            return f"{self.start}~{self.end.month:02d}"  # 2026.03~06
        return f"{self.start}~{self.end}"                # 2025.11~2026.02


@dataclass(frozen=True)
class Bullet:
    text: str
    children: tuple[Bullet, ...] = ()

    def __post_init__(self) -> None:
        require_text(self.text, "목록 항목")
        # 리스트로 받아도 tuple로 바꿔서 저장
        object.__setattr__(self, "children", tuple(self.children))


@dataclass(frozen=True)
class BulletList:
    caption: str | None
    items: tuple[Bullet, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "items", tuple(self.items))
        if not self.items:
            raise ValueError("목록에는 항목이 하나 이상 있어야 합니다")


@dataclass(frozen=True)
class Image:
    src: str
    alt: str
    caption: str = ""

    def __post_init__(self) -> None:
        require_text(self.src, "그림 경로")
        require_text(self.alt, "그림 대체 텍스트(alt)")


@dataclass(frozen=True)
class Link:
    url: str
    label: str = ""   # 링크 앞에 붙는 글자 (예: "코드: ")

    def __post_init__(self) -> None:
        if not self.url.startswith(("https://", "http://", "mailto:")):
            raise ValueError(f"링크 주소가 올바르지 않습니다: {self.url!r}")

    @property
    def text(self) -> str:
        return self.url.split("://", 1)[-1].removeprefix("mailto:")


ACQUIRED_KINDS = ("자격증", "어학")
PREPARING = "준비 중"


@dataclass(frozen=True)
class Certificate:
    kind: str
    title: str
    year: int | None = None

    def __post_init__(self) -> None:
        require_text(self.title, "자격증 이름")
        if self.kind not in (*ACQUIRED_KINDS, PREPARING):
            raise ValueError(f"종류는 {ACQUIRED_KINDS + (PREPARING,)} 중 하나여야 합니다: {self.kind!r}")
        if self.kind == PREPARING:
            if self.year is not None:
                raise ValueError(f"준비 중인 항목에는 연도를 쓸 수 없습니다: {self.title}")
        elif not isinstance(self.year, int) or not 1990 <= self.year <= 2100:
            raise ValueError(f"취득한 항목에는 올바른 연도가 필요합니다: {self.title}")

    def cells(self) -> tuple[str, str, str]:
        return (self.kind, self.title, "" if self.year is None else str(self.year))


class Project:
    def __init__(self, title: str, course: str, period: Period, intro: list[str],
                 lists: list[BulletList] = (), images: list[Image] = (),
                 tools: str = "", link: Link | None = None) -> None:
        if not isinstance(period, Period):
            raise TypeError("period 는 Period 객체여야 합니다")
        intro_lines = tuple(require_text(line, "소개 문장") for line in intro)
        if not intro_lines:
            raise ValueError("소개 문장이 하나 이상 필요합니다")

        self._title = require_text(title, "프로젝트 제목")
        self._course = require_text(course, "과목/구분")
        self._period = period
        self._intro = intro_lines
        self._lists = tuple(lists)
        self._images = tuple(images)
        self._tools = tools.strip()
        self._link = link

    @property
    def title(self) -> str:
        return self._title

    @property
    def period(self) -> Period:
        return self._period

    @property
    def intro(self) -> tuple[str, ...]:
        return self._intro

    def heading(self, number: int) -> str:
        return f"{number}. {self._title} - {self._course} ({self._period})"

    def render(self, renderer, number: int) -> str:
        blocks = [renderer.heading(3, self.heading(number)), renderer.paragraph(self._intro)]
        for bullet_list in self._lists:
            if bullet_list.caption:
                blocks.append(renderer.paragraph([bullet_list.caption]))
            blocks.append(renderer.bullets(bullet_list.items))
        blocks.extend(renderer.image(image) for image in self._images)

        footer: list[str | Link] = []
        if self._tools:
            footer.append(f"사용: {self._tools}")
        if self._link is not None:
            footer.append(self._link)
        if footer:
            blocks.append(renderer.paragraph(footer, small=True))
        return "\n\n".join(blocks)

    def __repr__(self) -> str:
        return f"Project({self._title!r}, {self._period})"
