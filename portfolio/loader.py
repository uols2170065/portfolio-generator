from __future__ import annotations

import json
from pathlib import Path

from .model import Bullet, BulletList, Certificate, Image, Link, Period, Project
from .page import Portfolio
from .sections import CertificateSection, ProjectSection


def load_portfolio(path: str | Path) -> Portfolio:
    data = json.loads(Path(path).read_text(encoding="utf-8"))

    certificates = CertificateSection(data["certificates"]["title"])
    certificates.add_all(_build_all("certificates", data["certificates"]["items"], _certificate))

    projects = ProjectSection(data["projects"]["title"])
    projects.add_all(_build_all("projects", data["projects"]["items"], _project))

    portfolio = Portfolio()
    portfolio.add_section("certificates", certificates)
    portfolio.add_section("projects", projects)
    return portfolio


def _build_all(name: str, items: list, build) -> list:
    # 검사는 각 객체 생성자가 하고, 여기서는 몇 번째 항목인지만 붙여 준다
    built = []
    for index, item in enumerate(items):
        try:
            built.append(build(item))
        except (ValueError, TypeError, KeyError) as error:
            raise ValueError(f"{name}[{index}]: {error}") from error
    return built


def _certificate(item: dict) -> Certificate:
    return Certificate(item["kind"], item["title"], item.get("year"))


def _project(item: dict) -> Project:
    return Project(
        title=item["title"],
        course=item["course"],
        period=Period.parse(item["start"], item.get("end")),
        intro=item["intro"],
        lists=[BulletList(group.get("caption"), [_bullet(b) for b in group["items"]])
               for group in item.get("lists", [])],
        images=[Image(i["src"], i["alt"], i.get("caption", "")) for i in item.get("images", [])],
        tools=item.get("tools", ""),
        link=Link(item["link"], "코드: ") if item.get("link") else None,
    )


def _bullet(item: str | dict) -> Bullet:
    if isinstance(item, str):
        return Bullet(item)
    return Bullet(item["text"], [_bullet(child) for child in item.get("children", [])])
