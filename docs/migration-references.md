# 안전한 버전 이관 참고 문서

대상: bakerydemo (Wagtail 2.16.3 → 8.1, Django 4.0.10 → 6, Python 3.10.22 → 3.12)
작성일: 2026-12-09. 규칙은 `agents.md`, 배경은 `agent.md`를 따른다.
표기: **확인** = 이번에 WebSearch로 문서 존재와 내용을 확인함. **추측** = 확인하지 못한 기억 또는 추론이라 이관 전에 문서로 확인해야 함.
이 문서는 URL과 도구를 모은 참고 자료이며, 코드 수정·패키지 설치·커밋은 하지 않았다.

---

## 1. 왜 이 문서가 필요한가 (한 걸음씩)

1. 목표는 Wagtail 8.1, Django 6, Python 3.12다. (`agent.md` 3절)
2. 세 가지는 서로의 지원 범위에 묶여 있어 하나만 올릴 수 없다. 이 저장소의 증거는 아래와 같다.
   - `requirements/base.txt`: `Django>=4.0,<4.1`, `wagtail>=2.16,<2.17` (둘 다 상한이 막혀 있음)
   - `runtime.txt`: `python-3.10.2`
3. Wagtail 8.1 릴리스 노트는 "Python 3.10 지원이 이 판에서 끝나 Python 3.11 이상이 필요하다"고 한다. **확인**
4. Django 6.0 릴리스 노트는 "최소 Python이 3.12"라고 한다. **확인** 그래서 Python 3.12는 Django 6의 하한이자 이 챌린지의 목표 판과 같다.
5. 그러므로 세 가지를 새 가상환경에 한 번에 설치하고, 문서가 알려 주는 깨지는 지점을 미리 알고 올려야 한다. 이 문서는 그 깨지는 지점을 찾을 때 읽을 문서를 모은 것이다.

---

## 2. 지원 판 조합 (확인된 사실)

| 항목 | 내용 | 근거 |
|---|---|---|
| Wagtail 8.1이 지원하는 Django | 5.2, 6.0, 6.1 | Wagtail Upgrading 문서 (latest) 지원 표 **확인** |
| Wagtail 8.1이 지원하는 Python | 3.11 ~ 3.15 (3.10은 이 판에서 끝) | 같은 표 + 8.1 릴리스 노트 **확인** |
| Django 6.0 최소 Python | 3.12 | Django 6.0 릴리스 노트 **확인** |
| Pillow의 Python 3.12 공식 지원 | 10.1.0부터 (10.0.0은 3.12 베타용 wheel만) | Pillow 10.1.0 릴리스 노트 **확인** |

결론: Django 6.0(또는 6.1)과 Wagtail 8.1과 Python 3.12가 교집합에 들어간다. 이 조합에서 Pillow는 10.1 이상이어야 한다.
이것이 `agent.md`가 말하는 "묶인 의존성"의 해소 방법이다. Wagtail 2.16이 Pillow를 10 미만으로 제한했고, 그 범위의 Pillow 9.5에는 3.12용 wheel이 없었다. 따라서 Wagtail을 먼저 올려야 Pillow 제한이 풀린다.

예시 (가상 예시, 새 가상환경에서 확인할 명령):
```powershell
.\.venv312\Scripts\python.exe -m pip show wagtail django pillow
.\.venv312\Scripts\python.exe -m pip check
```
`pip check`는 묶인 의존성이 충돌하면 알려 준다.

---

## 3. 이 저장소에서 깨질 가능성이 높은 곳 (근거 파일과 확인 문서)

`notes/gap.md`는 아직 없다. 아래는 이 저장소 코드를 직접 읽어 얻은 후보이며, 확정은 2부 차이 분석에서 한다.

| # | 후보 | 이 저장소의 근거 | 판단 | 확인할 문서 |
|---|---|---|---|---|
| 1 | `StreamField`의 `use_json_field` | `bakerydemo/blog/models.py:70` `body = StreamField(` 등 base, blog, breads 앱의 모델과 마이그레이션 | Wagtail 3.0 노트는 JSON 저장 전환을 안내하고, TextField 기반 지원은 이후 제거된다고 한다 **확인**. 8.1에서의 정확한 요구는 **추측** | Wagtail 3.0 릴리스 노트, 이후 4.x~8.x의 Upgrade considerations |
| 2 | `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel` | `blog/models.py:13,16,18,38,82,83` | 3.0 노트는 이 패널들을 `FieldPanel`로 바꾸라고 한다 **확인**. 제거된 판은 **추측** | Wagtail 3.0 릴리스 노트 |
| 3 | `wagtail.core.*` import | `blog/models.py:14,15`, `settings/base.py:60` `'wagtail.core'`, `urls.py:9` | `wagtail.core`가 `wagtail`로 옮겨졌다는 것은 기억에 의한 **추측**. 어느 판에서 제거됐는지 문서로 확인 필요 | Wagtail 3.0 이후 릴리스 노트 |
| 4 | `wagtail.contrib.modeladmin` | `settings/base.py:57` | 이후 판에서 별도 패키지로 분리됐을 가능성이 있다. **추측** | Wagtail 릴리스 노트 5.x~6.x |
| 5 | `wagtail.admin.edit_handlers` 경로 | `blog/models.py:13` | 경로 이동 **추측** | 같은 릴리스 노트 |
| 6 | `/api/v2/pages/` | `bakerydemo/api.py` | 8.1 노트: v2 API는 8.1에서 그대로 동작하고 경고는 8.2부터, 제거는 9.0 예정 **확인**. 완료 조건 3(API 응답이 그대로)과 직결 | Wagtail 8.1 릴리스 노트 |
| 7 | `wagtailfontawesome` | `requirements/base.txt`: `wagtailfontawesome>=1.1.3,<1.2` | 새 판 호환 여부 **미확인** | PyPI 프로젝트 페이지 (아래 "미확인") |
| 8 | `django-debug-toolbar>=3.2,<4` | 같은 파일 | 상한이 막혀 있어 Django 6과 충돌 가능성 **추측** | 같은 방식으로 PyPI 확인 |
| 9 | `DEFAULT_AUTO_FIELD` | `settings/base.py` | Django 6.0 노트: 기본값이 `BigAutoField`로 바뀜. 미설정이면 영향 가능 **확인**(노트), 이 저장소 설정값은 2부에서 확인 | Django 6.0 릴리스 노트 |
| 10 | Python 3.12의 `distutils` 제거 | 직접 의존은 **미확인** | 3.12에서 표준 라이브러리 `distutils`가 제거됐고 setuptools가 대신한다 **확인**. 오래된 패키지(`boto3==1.9.189` 등 production 의존성)가 걸릴 수 있음 **추측** | What's New In Python 3.12 |
| 11 | jQuery 1.12.4, bootstrap.js 3.3.7 | `bakerydemo/templates/base.html:42-43` | 파이썬 버전과 무관한 프런트 문제. ☰ 메뉴를 교체할 때 `keep.md`의 메뉴 항목으로 검증 | 해당 없음(교안 1부) |

예시 (3.0 노트의 지침을 이 저장소에 적용한 가상 예시):
```python
# 현재 (bakerydemo/blog/models.py)
StreamFieldPanel('body'),
# 3.0 노트가 안내하는 방향
FieldPanel('body'),
```
어느 판에서 옛 이름이 완전히 제거되는지는 확인하지 못했다. 8.1에서 실제로 에러가 나는 것을 테스트로 먼저 확인하는 편이 안전하다.

중요한 정정: `wagtail updatemodulepaths`는 Wagtail **1.x → 2.0** 이관용으로 2.0 릴리스 노트에 설명된 도구이고 **확인**, 2.16 → 8.1 이관에는 해당하지 않는다. 이름이 비슷한 이관 도구를 이 이관에서 쓸 수 있는지는 **확인하지 못했다**. 쓰기 전에 대상 판의 Upgrade considerations에서 도구 언급이 있는지 먼저 본다.

---

## 4. 안전한 이관 절차에서 문서를 쓰는 순서

`agent.md` 5절의 단계에 문서를 붙인 것이다.

| 단계 | 무엇을 하나 | 읽을 문서 |
|---|---|---|
| 2부 차이 분석 | 목표 판과 현재 판 사이의 막는 것, 깨질 것을 근거와 함께 표로 정리 | Wagtail 지원 표, Wagtail 8.1 노트, Django 6.0 노트, Python 3.12 What's New |
| 3부 하네스 | 검증 기준과 규칙 작성 | 위 문서의 "깨지는 변경" 목록을 `harness/CONTRACT.md`의 변경 범위에 반영 |
| 4부 기능 고정 | 원본의 실제 출력으로 테스트 작성 | 문서는 불필요. 원본 서버가 기대값의 출처 |
| 4부 한 번에 올리기 | 새 `.venv312`에 설치하고 테스트가 통과할 때까지 수정 | 에러가 나면 해당 판의 Upgrade considerations와 Django 6.0 노트의 제거 항목 확인 |
| 4부 막힘 | 실패가 많아 원인을 가릴 수 없으면 판을 나눠 올림 | Wagtail 지원 표로 중간 판 순서를 정함. 순서 예시는 5절 |

---

## 5. 판을 나눠 올려야 할 때의 순서 (규칙은 확인, 구체 판은 추측)

기준은 교안의 "Wagtail 문서의 지원 표로 순서를 정한다"이다. 아래 구체 판은 **추측**이므로 실제 지원 표에서 각 행을 확인한다.

1. 지원 표에서 현재 Wagtail 2.16이 지원하는 Python·Django 범위를 읽는다.
2. 그 범위 안에서 다음 판이 지원하는 Django·Python이 이어지는 경로를 찾는다. 경로는 표의 각 행이 서로 겹치는 부분을 따라간다.
3. 각 판에서 "Upgrade considerations"를 읽고, 그 판에서 테스트를 통과시킨 뒤 다음으로 간다.
4. Python 3.10에서 3.12로 가는 시점은 Wagtail 8.1의 3.11 이상 요건 이전, 즉 어느 중간 판에서든 가능하다. 이것도 지원 표로 확인한다.

---

## 6. 확인하지 못한 항목 (미확인)

URL을 만들어 넣지 않고 여기에만 적는다.

| 항목 | 이유 | 사용자가 할 일 |
|---|---|---|
| Django "How to upgrade Django to a newer version" 문서 URL | 검색에서 나오지 않았다 | docs.djangoproject.com에서 직접 검색 |
| `wagtailfontawesome`의 새 판 호환성 | 검색하지 않았다 | PyPI 프로젝트 페이지 확인 |
| `django-debug-toolbar`, `django-modelcluster`, `django-taggit`의 지원 판 | 검색하지 않았다 | PyPI에서 확인 |
| `wagtail.core` 제거 판, `modeladmin` 분리 판, 패널 클래스 제거 판 | 확인하지 못했다 | 4.0~8.0 릴리스 노트 확인 |
| 3.0 이후 각 판(4.x~8.0)의 Upgrade considerations 본문 | 본문까지 읽지 않았다 | 해당 판 릴리스 노트 |
| PyPI 개별 페이지, Python 3.11 What's New의 세부 내용 | 검색 결과의 요약만 봤다 | 필요하면 직접 열람 |

참고: 검색 결과 요약에는 서로 충돌하는 부분이 있었다. 같은 사이트의 `stable` 문서 제목이 8.0인데 지원 표가 오래된 행에서 끝난다는 설명이 있었다. 지원 표는 반드시 `latest` 또는 대상 판의 URL에서 직접 열어 확인한다.

---

## 7. 참고 URL & MCP 도구별 설명

### 7-1. 참고 URL (모두 WebSearch로 존재와 내용을 확인)

| URL | 무엇인가 | 어느 단계에서, 왜 쓰나 |
|---|---|---|
| https://docs.wagtail.org/en/latest/releases/upgrading.html | Wagtail 공식 Upgrading 문서. Wagtail 판별 Django·Python 지원 표가 있다. 대상 판 앞뒤 릴리스 노트의 Upgrade considerations를 읽고 스키마가 바뀌면 `makemigrations`를 돌리라고 안내한다 | **2부** 차이 분석에서 "무엇이 올리기를 막나"의 근거. **4부** 막힐 때 판을 나눠 올릴 순서 결정 |
| https://docs.wagtail.org/en/stable/releases/upgrading.html | 같은 문서의 stable 판. 검색 결과 제목이 8.0이라 지원 표가 최신 행을 담는지 보장되지 않는다 | latest와 값이 다르면 latest와 대상 판 URL을 우선한다 |
| https://docs.wagtail.org/en/latest/releases/8.1.html | Wagtail 8.1 릴리스 노트. Python 3.10 지원 종료, v2 API 경고·제거 일정, 관리자 내부 API 변경, `ajax_template`의 Vary 헤더, 리다이렉트 동작 변경 | **2부** 목표 판에서 깨질 항목 찾기, **4부** API 응답이 그대로여야 한다는 완료 조건 3을 검증할 때 v2 API 일정 확인 |
| https://docs.wagtail.org/en/latest/releases/3.0.html | Wagtail 3.0 릴리스 노트. StreamField `use_json_field`, 특수 패널을 `FieldPanel`로 교체 | **2부** `StreamField`·패널 후보(3절 #1, #2)의 근거. **4부** 모델과 마이그레이션 수정 시 |
| https://docs.wagtail.org/en/v2.16.3/releases/2.0.html | Wagtail 2.0 노트. `updatemodulepaths` 설명이 있으나 1.x→2.0용이다 | **참고만**. 이 이관에서 쓰지 않는다는 판단의 근거(3절 정정) |
| https://docs.djangoproject.com/en/6.0/releases/6.0/ | Django 6.0 릴리스 노트. 최소 Python 3.12, `DEFAULT_AUTO_FIELD` 기본값 `BigAutoField`, `forms.URLField` 기본 스킴 https, 오래된 deprecated API 제거 | **2부** 하한과 제거 항목, **4부** 설정·폼 오류가 나면 원인 확인 |
| https://docs.djangoproject.com/en/6.0/releases/4.0/ | Django 4.0 노트를 6.0 문서 사이트에서 보는 페이지. 4.0 이후 5.0~6.0 노트(예: `.../releases/5.0/`, `5.1`, `5.2`)와 함께 4.0→6.0 사이 모든 deprecation을 훑는 데 쓴다 | **2부** 건너뛰는 판들의 제거 항목 목록 작성 |
| https://docs.djangoproject.com/en/6.1/releases/6.1/ | Django 6.1 노트. 이관 목표를 6.0이 아니라 6.1까지 볼 때 JSONField `iexact=None`, 캐시 키 변경 확인 | **2부** 6.1까지 허용할지 결정할 때 (결정은 사용자) |
| https://docs.djangoproject.com/en/dev/internals/release-process/ | Django 릴리스·deprecation 정책. 지원 종료 시점 판단 | **2부** 어느 판으로 정착할지 정할 때 |
| https://docs.python.org/3/whatsnew/3.12.html | Python 3.12 What's New. `distutils` 제거(PEP 632), venv에 setuptools 기본 미포함 | **2부** 오래된 의존성이 `distutils`·setuptools에 기대는지 확인, **4부** 새 `.venv312` 설치 오류 해석 |
| https://docs.python.org/3/whatsnew/3.11.html | Python 3.11 What's New. 중간 판으로 나눠 올릴 때 3.10→3.11 변경점 | **4부** 판을 나눠 올릴 때만 |
| https://pillow.readthedocs.io/en/stable/releasenotes/11.0.0.html | Pillow 11.0.0 노트(3.12 wheel의 macOS 요건 변경) | 참고. Windows 개발 환경에서는 직접 영향이 작다(**추측**) |
| https://pillow.readthedocs.io/en/latest/releasenotes/10.1.0.html | Pillow 10.1.0 노트. Python 3.12 공식 지원 시작 | **2부** "Pillow 9.5에 3.12 wheel이 없다"는 문제의 해결 근거 |
| https://pillow.readthedocs.io/en/stable/installation/python-support.html | Pillow의 Python 지원 표 | **4부** 설치된 Pillow가 3.12를 지원하는지 확인 |

### 7-2. MCP 도구 (이 세션 도구 목록에서 판단. 이번에 실제 호출하지 않음)

이 세션에서 쓸 수 있는 도구 이름과 설명은 시스템 안내에서 확인했다. 아래 판단 중 "쓸모 있음"은 도구 설명에서 추론한 것이므로 첫 사용 시 확인한다.

| 도구 | 이관에서의 쓸모 | 이유와 단계 |
|---|---|---|
| `WebSearch` (내장) | **있음** | 이 문서를 만든 도구. 문서 URL 존재 확인. 2부 차이 분석과 4부 에러 원인 조사 |
| `Agent`의 `web-fetch` 유형 | **있음** | 페이지를 통째로 읽어 질문에 답하는 도구. 위 URL의 지원 표·노트 본문을 읽을 때. 검색 요약만으로는 본문 확인이 안 되었다(6절) |
| `mcp__ide__getDiagnostics` | **있음(조건부)** | VS Code가 열려 있을 때 import 오류·타입 문제를 코드에서 직접 본다. 4부에서 `wagtail.core` 같은 옛 import 위치를 찾는 보조. IDE 연결이 없으면 못 쓴다 |
| `mcp__ide__executeCode` | **제한적** | IDE의 Jupyter 커널에서 코드 실행. 앱의 `.venv312`와 다른 환경일 수 있어 이관 검증에는 부적합(**추측**) |
| `mcp__claude-artifacts__*` | **선택** | 이관 보고서를 페이지로 공유할 때(4부 전후 비교 보고). 이관 자체와는 무관. 본문은 `agents.md`에 따라 비공개 기본 |
| `mcp__claude_ai_Claude_Docs__*` | **선택** | 위와 같이 문서를 공유할 때. 이관 검증에는 불필요 |
| `mcp__claude_ai_Claude_Data__*` | **없음** | 인증된 쿼리와 데이터 공유용. 이 이관과 무관 |
| `mcp__claude_ai_Meetings__*` | **없음** | 회의록 도구. 무관 |
| `Skill`: `upgrade-wagtail`, `tdd` 등 | **있음(키트)** | MCP는 아니지만 `..\optional-skills`에 공개 스킬이 있다고 교안이 안내한다. 3부에서 가져온다 |

### 7-3. 사용 순서 예시 (한 문장으로 이어서)

1. 2부에서 Wagtail 지원 표 URL을 열어 8.1과 2.16의 Python·Django 범위를 적고,
2. 8.1 노트와 Django 6.0 노트에서 이 저장소 후보(3절)에 해당하는 줄을 `notes/gap.md`의 근거로 옮기고,
3. 4부에서 `.venv312`에 설치하다 에러가 나면 에러 원문으로 해당 문서(Python 3.12 What's New의 `distutils`, Pillow 지원 표)를 확인한 뒤,
4. 판을 나눌 필요가 생기면 지원 표로 중간 판을 정한다.
5. 정착 판은 **Django 6.0으로 확정**(사용자 결정, 2026-12-09, `notes/decisions.md`). 6.1은 목표가 아니다. 원본 동작 재현과 새 판 동작 수용의 선택은 계속 사용자가 정한다.

결정할 것: 없음(정착 판 확정). 단, 6.0 확정으로 6.1 전용 항목은 이번 범위 밖이다.
