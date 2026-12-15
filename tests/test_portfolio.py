# python -m unittest -v
# N: 정상, E: 경계/예외, S: 상태 유지, X: 확장
import html
import re
import unittest
from pathlib import Path

from generate import build
from portfolio.loader import load_portfolio
from portfolio.model import Bullet, Certificate, Period, Project
from portfolio.renderers import HtmlRenderer
from portfolio.sections import ProjectSection, Section

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "portfolio.json"
TEMPLATE = ROOT / "templates" / "page.html"


def make_project(title="테스트", start="2026.03", end="2026.06", intro=("소개",)):
    return Project(title, "테스트 과목", Period.parse(start, end), list(intro))


def visible_text(page):
    # 태그, 공백 빼고 글자만 비교
    return re.sub(r"\s+", "", html.unescape(re.sub(r"<[^>]+>", "", page)))


class Normal(unittest.TestCase):
    def test_N1_load_and_render(self):
        portfolio = load_portfolio(DATA)
        self.assertEqual(len(portfolio.section("projects").entries), 2)
        self.assertEqual(len(portfolio.section("certificates").entries), 4)
        text = portfolio.section("projects").render(HtmlRenderer())
        self.assertIn("<h3>2. 끼리끼리 (KiriKiri) - 오픈소스SW 팀 프로젝트 (2026.03~06)</h3>", text)

    def test_N2_same_content_as_before(self):
        page, _ = build(DATA, TEMPLATE)
        before = (ROOT / "before" / "index.html").read_text(encoding="utf-8")
        self.assertEqual(visible_text(page), visible_text(before))


class BoundaryAndErrors(unittest.TestCase):
    def test_E1_blank_title(self):
        for title in ["", "   "]:
            with self.assertRaises(ValueError):
                make_project(title=title)

    def test_E2_period(self):
        with self.assertRaises(ValueError):
            Period.parse("2026.06", "2026.03")
        with self.assertRaises(ValueError):
            Period.parse("2026.13")
        self.assertEqual(str(Period.parse("2026.06", "2026.06")), "2026.06")  # 같은 달은 허용

    def test_E3_certificate_year(self):
        with self.assertRaises(ValueError):
            Certificate("준비 중", "SQLD", 2026)
        with self.assertRaises(ValueError):
            Certificate("자격증", "정보처리기사")

    def test_E4_bad_data_file(self):
        bad = DATA.read_text(encoding="utf-8").replace('"end": "2026.06"', '"end": "2026.01"')
        path = ROOT / "tests" / "_bad_portfolio.json"
        path.write_text(bad, encoding="utf-8")
        try:
            with self.assertRaisesRegex(ValueError, r"projects\[1\]"):
                load_portfolio(path)
        finally:
            path.unlink()


class StatePreservation(unittest.TestCase):
    def test_S1_duplicate_refused(self):
        section = ProjectSection("프로젝트")
        section.add(make_project("A"))
        with self.assertRaises(ValueError):
            section.add(make_project("A"))
        self.assertEqual([p.title for p in section.entries], ["A"])

    def test_S2_add_all_all_or_nothing(self):
        section = ProjectSection("프로젝트")
        section.add(make_project("A"))
        with self.assertRaises(ValueError):
            section.add_all([make_project("B"), make_project("C"), make_project("A")])
        self.assertEqual([p.title for p in section.entries], ["A"])

    def test_S3_copies(self):
        section = ProjectSection("프로젝트")
        section.add(make_project("A"))
        with self.assertRaises(AttributeError):
            section.entries.append(make_project("B"))

        intro = ["원래 소개"]
        project = make_project(intro=intro)
        intro.append("나중에 추가")
        self.assertEqual(project.intro, ("원래 소개",))

    def test_S4_sections_independent(self):
        portfolio = load_portfolio(DATA)
        before = portfolio.section("certificates").render(HtmlRenderer())
        portfolio.section("projects").add(make_project("새 프로젝트"))
        self.assertEqual(portfolio.section("certificates").render(HtmlRenderer()), before)


class Extension(unittest.TestCase):
    def test_X1_new_renderer(self):
        class TextRenderer:
            def heading(self, level, text): return text
            def paragraph(self, lines, small=False): return " / ".join(str(l) for l in lines)
            def bullets(self, items): return "\n".join("* " + b.text for b in items)
            def table(self, rows): return "\n".join(" | ".join(r) for r in rows)
            def image(self, image): return f"[그림: {image.alt}]"

        parts = load_portfolio(DATA).render(TextRenderer())
        self.assertIn("[그림: 타자 유형별 피처 평균 막대그래프]", parts["projects"])
        self.assertNotIn("<", parts["projects"])

    def test_X2_new_section(self):
        class CourseSection(Section):
            entry_type = Project

            def _body(self, renderer):
                return [renderer.bullets([Bullet(f"{p.title} ({p.period})") for p in self._entries])]

        section = CourseSection("수강 과목")
        section.add(make_project("객체지향프로그래밍", "2026.09", "2026.12"))
        with self.assertRaises(ValueError):
            section.add(make_project("객체지향프로그래밍"))
        self.assertEqual(section.render(HtmlRenderer()),
                         "<h2>수강 과목</h2>\n\n<ul>\n  <li>객체지향프로그래밍 (2026.09~12)</li>\n</ul>")


if __name__ == "__main__":
    unittest.main()
