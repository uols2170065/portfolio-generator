# portfolio-generator

객체지향프로그래밍 과제 2 / 202302019 송예범

개인 페이지(https://uols2170065.github.io)의 **프로젝트**, **자격증 / 어학** 섹션을 JSON 데이터로 관리하고, Python 객체로 검사한 뒤 HTML을 생성하도록 바꿨습니다.

## 실행 방법

Python 3.10 이상, 표준 라이브러리만 사용합니다.

```bash
python generate.py               # output/index.html, output/summary.md 생성
python generate.py ../portfolio  # 개인 페이지 저장소 폴더에 바로 생성
python -m unittest -v            # 테스트
```

페이지에 반영할 때는 `data/portfolio.json`을 고치고, `python generate.py <개인 페이지 폴더>`를 실행한 다음, 그 저장소에서 commit / push 합니다.

## 무엇을, 왜 바꿨나

- 이전 코드: [`before/index.html`](before/index.html) (보관 커밋 [`139d9cd`](https://github.com/uols2170065/portfolio-generator/tree/139d9cdc145551c9b1301c08c19b6a2a5a071842))
- 새 코드: [`data/portfolio.json`](data/portfolio.json) → [`portfolio/`](portfolio) → [`output/index.html`](output/index.html)

이전에는 내용이 HTML 태그 사이에 직접 들어가 있었습니다. 프로젝트를 하나 추가하려면 `<h3>`, `<p>`, `<ul>`, `<img>` 묶음을 복사해서 고치고 번호도 직접 맞춰야 했습니다. 기간을 거꾸로 쓰거나 그림 설명(alt)을 빠뜨려도 그대로 올라갔습니다.

지금은 JSON에 항목만 추가하면 번호가 자동으로 붙고, 잘못된 값은 생성 단계에서 막힙니다. 같은 데이터로 Markdown([`output/summary.md`](output/summary.md))도 만들 수 있습니다.

자주 바뀌지 않는 나머지 섹션은 [`templates/page.html`](templates/page.html)에 HTML 그대로 두고, `{{certificates}}`, `{{projects}}` 두 자리만 채웁니다. 생성된 페이지는 이전 페이지와 보이는 글자가 같습니다(N2).

## 객체와 협력

- `Period`, `Certificate`, `Image` 등 (`model.py`): 값과 규칙을 가집니다. 규칙에 맞지 않으면 생성자에서 예외가 나서 객체가 만들어지지 않습니다.
- `Project` (`model.py`): 프로젝트 내용을 가지고, `render(renderer, 번호)`로 자기 내용을 renderer에게 그려 달라고 요청합니다.
- `Section` → `ProjectSection`, `CertificateSection` (`sections.py`): 항목 목록을 관리합니다. 추가할 때 종류와 중복을 검사하고, 그릴 때는 제목 다음에 `_body()`를 출력합니다.
- `HtmlRenderer`, `MarkdownRenderer` (`renderers.py`): 제목, 문단, 목록, 표, 그림을 각자의 형식으로 출력합니다.
- `Portfolio`, `Template` (`page.py`): 섹션을 모아 그린 결과를 HTML 틀의 `{{key}}` 자리에 넣습니다.
- `generate.py`: 위 객체들을 만들고 연결합니다.

실행 순서는 이렇습니다.

```
load_portfolio  : JSON → Project / Certificate 생성(검사) → section.add_all
portfolio.render(HtmlRenderer())
  → section.render  : heading(제목) + _body()
  → ProjectSection._body → project.render → renderer.heading / paragraph / bullets / image
template.fill   : {{key}} 자리 채우기
모두 성공하면 파일 쓰기
```

## 적용한 객체지향 개념

- **불변식, 생성자 검사 (2장)**:
  - 빈 제목은 거부합니다.
  - 종료 연월이 시작보다 빠를 수 없습니다.
  - 자격증 종류에 따라 연도가 있어야 하는지가 정해져 있습니다. 준비 중이면 연도가 없어야 하고, 취득했으면 연도가 있어야 합니다.
- **실패 원자성 (2장)**:
  - `add_all`은 먼저 전부 검사하고 나서 추가합니다. 중간에 하나가 틀리면 하나도 들어가지 않습니다.
  - `generate.py`도 생성이 모두 성공해야 파일을 씁니다.
- **복사해서 받고 복사본 내주기 (2장)**:
  - 생성자는 받은 리스트를 tuple로 바꿔 저장합니다.
  - `entries`는 내부 리스트가 아니라 tuple을 돌려줍니다.
- **인터페이스와 협력 (3장)**:
  - `Renderer`를 Protocol로 정의했습니다.
  - `project.render(renderer)`처럼 형식을 담당하는 객체를 호출할 때 넘겨받는 방식은 강의의 `report(id, formatter)`와 같습니다.
  - 구체 클래스는 `generate.py`에서만 고릅니다.
- **상속과 동적 바인딩 (4장)**: `Section.render`가 `self._body()`를 부르면, 실제 객체 종류에 따라 다른 `_body`가 실행됩니다. 종류별 `if`문이 없습니다.

## 설계하면서 정한 것

**1. `Section`은 상속, `Renderer`는 Protocol**
- 섹션들은 검사, 저장, 제목 출력 코드를 실제로 같이 쓰기 때문에 부모 클래스에 두고 `_body`만 따로 구현하게 했습니다.
- Renderer들은 같이 쓰는 코드가 없고 메서드 이름만 같습니다. 그래서 상속하지 않고 Protocol로 필요한 메서드만 정했습니다.

**2. 검사는 loader가 아니라 각 객체의 생성자에서**
- loader에서만 검사하면 코드에서 `Project(...)`를 직접 만들 때 검사를 건너뛸 수 있습니다.
- 그래서 loader는 몇 번째 항목에서 오류가 났는지만 덧붙입니다(E4).

## 테스트

[`tests/test_portfolio.py`](tests/test_portfolio.py)에 있고, 12개 모두 통과했습니다.

| 번호 | 입력 | 기대 결과 | 실제 |
|---|---|---|---|
| N1 | `portfolio.json` 읽기 | 프로젝트 2개, 자격증 4개, `2. 끼리끼리 … (2026.03~06)` | 통과 |
| N2 | 생성된 페이지와 `before/index.html` 비교 | 태그와 공백을 뺀 글자가 같음 | 통과 |
| E1 | 제목 `""`, `"   "` | `ValueError` | 통과 |
| E2 | 기간 `2026.06~2026.03`, 월 `2026.13` / 경계값 `2026.06~2026.06` | 앞의 두 개는 `ValueError`, 경계값은 허용(`2026.06`) | 통과 |
| E3 | 준비 중인데 연도 있음 / 취득했는데 연도 없음 | `ValueError` | 통과 |
| E4 | JSON에서 두 번째 프로젝트의 기간을 거꾸로 | 오류 메시지에 `projects[1]` | 통과 |
| S1 | 같은 제목 `A` 두 번 추가 | 거부, 목록은 `[A]` 그대로 | 통과 |
| S2 | `[A]`에 `add_all([B, C, A])` | 거부, B·C도 안 들어가고 `[A]` 그대로 | 통과 |
| S3 | `entries`에 append / 생성에 쓴 리스트를 나중에 수정 | 수정 불가 / 객체 값은 그대로 | 통과 |
| S4 | 프로젝트 섹션에 항목 추가 | 자격증 섹션 출력은 그대로 | 통과 |
| X1 | 테스트 안에서 새 `TextRenderer` 작성 | 기존 코드 수정 없이 출력 | 통과 |
| X2 | `Section`을 상속해 새 섹션 작성 (`_body`만 구현) | 제목 출력과 중복 검사는 그대로 동작 | 통과 |

`add_all`을 검사하면서 바로 추가하도록 바꿔 보면 `[A, B, C]`가 되어 S2가 실패하는 것도 확인했습니다. JSON에 빈 이름을 넣고 `generate.py`를 실행하면 오류 메시지가 나오고, 기존 `index.html`은 바뀌지 않았습니다.

## 다른 방법과 비교, 한계

- **HTML을 직접 수정하는 방식**: 따로 실행할 것이 없어서 간단하지만, 검사가 전혀 없고 반복되는 태그를 손으로 맞춰야 합니다.
- **함수 몇 개로 문자열을 만드는 방식**: 코드는 더 짧습니다. 하지만 출력 형식이 늘어날 때마다 모든 함수에 `if format == ...`이 생기고, 목록 상태를 지켜 줄 주체가 없습니다.
- **JavaScript로 브라우저에서 만드는 방식**: 페이지 안에서 바로 동작하지만, 잘못된 데이터를 게시 전에 막을 수 없습니다.
- **이번 방식**: 실행 단계가 하나 늘어납니다.

한계는 다음과 같습니다.
- 소개, 진로 등 나머지 섹션은 아직 HTML로 직접 고칩니다.
- Markdown 출력은 특수문자를 escape하지 않습니다.
- 개인 페이지 저장소에 push하는 것은 직접 해야 합니다.

## 출처

- 객체지향프로그래밍 강의자료 1~4장
- Python 공식 문서: [dataclasses](https://docs.python.org/3/library/dataclasses.html), [abc](https://docs.python.org/3/library/abc.html), [typing.Protocol](https://docs.python.org/3/library/typing.html#typing.Protocol), [unittest](https://docs.python.org/3/library/unittest.html)
