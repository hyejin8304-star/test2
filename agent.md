# agent.md — bakerydemo 현대화 챌린지

출처: `lab-guide/modernize-챌린지.html` (1부 현재 상황, 3~4부 워크플로우)

## 1. 현황

- **사이트**: Wagtail 공식 예제 빵집 사이트 "The Wagtail Bakery" (bakerydemo `64a1021`, 2022-04-11). 태그 `legacy-start`.
- **사용자/범위**: 유저 화면(`/`)과 외부 연동 API(`/api/v2/pages/`)만 다룬다. 관리 화면(`/admin/`)은 범위 밖.
- **현재 판 (`setup/lock-2022.txt`, 설치 목록 38개, `.venv`)**

| 구성 | 지금 | 상태 |
|---|---|---|
| Python | 3.10.22 | 목표 Wagtail 8.1은 Python 3.11+ 지원 |
| Django | 4.0.10 | Wagtail 5.0부터 Django 4.0 미지원 |
| Wagtail | 2.16.3 | Python 3.12 지원은 Wagtail 5.2부터 |
| 화면 JS | jQuery 1.12.4, bootstrap.js 3.3.7, html5shiv, respond | 지원 종료. ☰ 모바일 메뉴가 jQuery/bootstrap.js에 의존 |
| 아이콘 | FontAwesome 글꼴 | 글꼴 글자로 아이콘 표시 |

- **저장소에 없는 것**: CLAUDE.md, 권한 파일, 스킬, 테스트 (모두 이 챌린지에서 만든다).
- **환경**: Windows / PowerShell. 가상환경은 활성화하지 않고 경로로 호출 (`.\.venv\Scripts\python.exe manage.py …`). 키트 Python은 `..\.tools\python\cpython-3.12.16-*`.

## 2. 겪는 문제

| 문제 | 왜 문제인가 | 이 사이트의 예 |
|---|---|---|
| 보안(알려진 취약점) | 공격법이 알려진 판을 그대로 사용 | 설치된 판에 알려진 취약점 100건 이상, 절반은 Pillow (2026-12-05 기준) |
| 묶인 의존성 | 한 패키지 제약이 다른 패키지 상향을 막아 하나만 올리면 깨짐 | Wagtail 2.16이 Pillow<10으로 묶고, Pillow 9.5는 Python 3.12용 설치 파일이 없음 |
| 지원 끝난 프런트 | 고쳐진 판이 안 나오는 JS에 동작이 의존 | ☰ 메뉴 접기가 jQuery 1.12.4 + bootstrap.js 3.3.7에 의존 |
| 테스트 0개 | 올리다 깨져도 무엇이 깨졌는지 모름 | 유저 화면도 API도 테스트로 보호되지 않음 |

넷은 연쇄: 보안 때문에 올려야 하는데 → 의존성이 묶여 따로 못 올리고 → 테스트가 없어 깨짐을 모른다.

## 3. 목표와 완료 조건

**목표**: Wagtail 8.1 · Django 6.0 · Python 3.12로 올리되, 유저가 쓰는 기능은 그대로.

완료 조건 (넷 모두 참이어야 끝):

| # | 조건 | 확인 방법 |
|---|---|---|
| 1 | Wagtail 8.1 · Django 6.0 · Python 3.12로 동작 | `.\.venv312\Scripts\python.exe -m pip show wagtail django`, `--version` |
| 2 | 유저 기능 그대로: 기능 중심 테스트 전부 통과(테스트 수 감소 없음), 화면이 원본과 동일 | 테스트 명령, 새 서버에서 화면 재확인 |
| 3 | API 응답과 DB 데이터 그대로 | 같은 테스트, 페이지·이미지 수 올리기 전후 비교 |
| 4 | 기준점과 올린 결과가 커밋됨 | `git log --oneline`, `git status` 깨끗 |

## 4. 유지할 기능 (`notes/request.md`의 기초 목록, 2부에서 보강)

- 메뉴: 홈과 상단 메뉴로 모든 화면 이동, 좁은 화면에서 ☰ 단추로 메뉴 열림
- 블로그: 글 목록 순서 유지, 태그 클릭 시 해당 태그 글만 표시
- 빵: 빵마다 원산지·종류 표시
- 매장: 영업시간과 영업 상태 문구 표시
- 검색: `/search/?q=bread`가 맞는 글·빵·매장 반환
- 문의: `/contact-us/` 제출 시 감사 화면
- 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값 유지
- 데이터: DB의 페이지·이미지 유지

## 5. 설계 (작업 방식)

### 원칙
1. **기능을 먼저 고정**: 판을 올리기 전에 기능 중심 테스트(특성 테스트)를 만든다. 기대값은 "옳은 동작"이 아니라 2022년 원본이 **실제로 내는 출력**이다. 원본의 버그도 지키고 표시만 한다.
2. **한 번에 올린다**: 새 가상환경 `.venv312`에 목표 판을 설치하고 테스트가 모두 통과할 때까지 고친다. **테스트와 기대값은 고치지 않는다.**
3. **돌아갈 기준점**: 올리기 전에 테스트를 커밋·태그하고 DB를 `..\bakerydemodb.before`로 복사한다. 막히면 기준점으로 돌아가 Wagtail 지원 표 순서로 판을 나눠 올린다.
4. 판단은 사람이 한다: 커밋·태그는 사용자가 하고, 결정은 `notes/decisions.md`에 까닭과 함께 한 줄씩 기록한다.

### 단계
| 부 | 하는 일 | 산출물 |
|---|---|---|
| 2부 | 지킬 기능 체크리스트, 차이 분석(올리기를 막는 것, 깨질 수 있는 기능을 파일:줄 근거로), 풀 문제 선정 | `notes/keep.md`, `notes/gap.md`, `notes/problems.md` |
| 3부 | 하네스 구축 | `CLAUDE.md`, `.claude/settings.json`, `.claude/skills/`, `harness/CONTRACT.md` |
| 4부 | 기능 고정 → 한 번에 올리기 → 실제 DB 올리기 → 전후 비교 | `tests/`, `tests/expected/`, 올린 커밋, `notes/report.md` |

각 장의 흐름: 먼저 묻는다 → 답을 읽는다 → 내 말로 맡긴다 → 결과를 직접 확인한다.

### 폴더 구성
```
bakerydemo/
├── agent.md                ← 이 문서
├── CLAUDE.md               ← 대화마다 읽히는 규칙(목표, 실행 명령, 폴더 규칙, 공통 규칙, 보고 형식)
├── .claude/settings.json   ← 권한(allow/ask/deny)
├── .claude/skills/         ← 분석·기능 테스트·수정·리뷰, upgrade-wagtail, tdd
├── harness/CONTRACT.md     ← 검증 기준(목표, 유지 기능, 완료 기준, 변경 범위)
├── notes/                  ← request · keep · gap · problems · decisions · report
└── tests/ (expected/)      ← 기능 중심 테스트와 기대값
```

### 권한 설계
| 구분 | 대상 |
|---|---|
| allow | git 조회, `manage.py test/check/makemigrations --check --dry-run`, `notes/` 쓰기 |
| ask | `pip install`/`kituv.py`, 가상환경 생성, `requirements/`·`.claude/` 수정 |
| deny | `git commit/tag/push`, `git reset --hard`, `git clean`, `tests/expected/` 수정(명령으로 쓰는 길 포함), 원본 `.venv`·`bakerydemodb` 변경 |

Windows이므로 명령 규칙은 Bash·PowerShell 두 벌로 둔다. 공용은 `settings.json`, PC 전용은 `settings.local.json`.

### 막혔을 때
| 상황 | 판단 |
|---|---|
| 테스트 실패 | 테스트·기대값은 그대로 두고 원인부터 파악 |
| 새 판이 원본 버그를 고쳐 결과가 달라짐 | 원본 동작 재현 vs 기대값 수정을 사람이 결정, `decisions.md`에 기록 |
| 지원 중단 경고 | 지금 고칠지, 남길지 결정 (`-Wa`로 경고 표시) |
| 실패가 너무 많아 원인 불명 | 기준점 복귀 후 판을 나눠 올림 |
| 에러 | 원문을 붙여 원인·근거부터 묻고, 고치기는 그다음 |

참고: git은 가상환경과 DB를 되돌리지 못한다. DB는 복사해 둔 파일로 복원한다.

### 보고 형식
결론 한 줄, 근거(명령 출력)가 있는 표, 사람이 판단할 것. 확인하지 못한 것은 "추측"으로 표시.

## 6. 명령 모음 (PowerShell, `modernize\bakerydemo`에서)

| 하는 일 | 명령 |
|---|---|
| 서버 | `.\.venv\Scripts\python.exe manage.py runserver 8040` → http://127.0.0.1:8040/ |
| 테스트 | `.\.venv\Scripts\python.exe manage.py test` (경고 포함은 `-Wa`) |
| 점검 | `manage.py check`, `manage.py makemigrations --check --dry-run` |
| 새 가상환경 | `& (Get-ChildItem ..\.tools\python\cpython-3.12.16-*\python.exe).FullName -m venv .venv312` |
| DB 백업/복원 | `Copy-Item bakerydemodb ..\bakerydemodb.before` / `Copy-Item ..\bakerydemodb.before bakerydemodb -Force` |
