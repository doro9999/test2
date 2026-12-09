# bakerydemo — 현행 판으로 올리기

목표: Wagtail 8.1 · Django 6 · Python 3.12. 지킬 기능과 데이터는 `notes/request.md`대로다. 풀 문제는 `notes/problems.md`에 있다.

## 폴더

| 폴더 | 역할 | Claude 권한 |
|---|---|---|
| `notes/` | 메모 | 묻지 않고 쓴다 |
| `tests/expected/` | 테스트 기대값 | 고치지 않는다 |
| `requirements/` | 의존 목록 | 묻고 고친다 |
| `.claude/` | 스킬 · 권한 설정 | 묻고 고친다 |

## 실행 환경

가상환경을 활성화하지 않고 가상환경의 Python을 직접 부른다. 명령은 `manage.py`가 있는 이 폴더에서 실행한다.

- 앱 Python: `.\.venv\Scripts\python.exe`
- 서버: `.\.venv\Scripts\python.exe manage.py runserver 8040`
- 테스트: `.\.venv\Scripts\python.exe manage.py test`

## 공통 규칙

- 목표 판으로 한 번에 올린다. 중간 판에 멈추지 않는다.
- 테스트가 실패하면 테스트와 기대값을 고치지 않고 멈춘다. 실패 출력을 그대로 보고한다.
- 커밋과 태그는 사용자가 한다. Claude는 하지 않는다.

## 보고 형식

1. 결론 한 줄
2. 표 하나: 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 사용자가 판단할 것

- 확인하지 못한 것은 「추측」이라고 적는다.
