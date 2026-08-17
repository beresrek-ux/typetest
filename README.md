# 유형테스트 (typetest_site)

`유형테스트_콘텐츠초안.md`(v1) 기반 Django 앱. 4개 카테고리(연애/직장/친구/소비) →
랜딩 페이지 → 8문항 질문 화면 → 스코어링 → 결과 페이지 구조.

## 실행

```bash
cd typetest_site
python manage.py migrate
python manage.py runserver
```

브라우저에서 http://127.0.0.1:8000/ 접속.

## 구조

- `quiz/data.py` — 콘텐츠(질문/보기/티어/공유카피) + 스코어링 매트릭스
  전부 여기 하나에 모여 있음. 문항/티어 텍스트 수정은 이 파일만 고치면 됨.
- `quiz/views.py` — index / 카테고리 랜딩 / 퀴즈(GET+POST) / 결과
- `quiz/templates/quiz/` — 4개 템플릿 (base/index/landing/quiz/result)
- `quiz/static/quiz/` — CSS 전부, JS는 quiz.html/result.html 안에 인라인

## 스코어링 로직 (v2 - 축 기반, MBTI식)

~~답변 1개 = 티어 1개 직접 매칭~~ 방식(v1)은 5번째 티어가 통계적으로
지나치게 희귀해지는 문제가 있어서(카테고리에 따라 3%대) 축(axis) 기반으로
재설계했다.

- 카테고리마다 축 A/B 2개가 있고, 8문항 중 4문항씩 각 축에 배정된다
  (`quiz/data.py`의 각 question에 `"axis": "A"/"B"` 필드).
- 각 보기는 그 축 위에서 `-2/-1/+1/+2` 값을 가진다.
- 축A 평균(avgA), 축B 평균(avgB)을 계산해서:
  - 둘 다 `NEUTRAL_BAND`(=0.25) 이내로 중립이면 → 5번째(중립) 티어
  - 아니면 (축A 고/저, 축B 고/저) 조합으로 4개 티어 중 하나 매칭
- 각 티어는 `"quadrant"` 값(`"HH"/"HL"/"LH"/"LL"/"NEUTRAL"`)으로 어느
  분면에 해당하는지 표시돼 있다.

`NEUTRAL_BAND=0.25`는 4문항 값 분포를 직접 계산해서 잡은 값 — 랜덤 답변
2만 회 시뮬레이션 기준 5개 티어가 12.6%~26.8% 범위로 고르게 나옴
(모든 티어가 나올 확률이 있고, 특정 티어가 절대 안 나오거나 압도적으로
쏠리지 않는지 검증 완료). 축/분면/보기 값은 문항 뉘앙스를 읽고 직접
설계한 것이라, 문항/티어 문구가 바뀌면 `quiz/data.py`의 axis·quadrant·
value도 같이 재검토 필요.

결과 페이지 막대그래프는 "티어별 점수"가 아니라 사용자의 축 위치와
각 티어 분면 사이의 상대적 친화도를 0~100%로 정규화한 값이며, 1등 티어는
👑 표시 + 다른 색상으로 강조된다 (`score_answers()`의 `tier_scores` 참고).

공유 카피 A/B([친근형]/[병맛형])는 결과 페이지 최초 진입 시 세션에
랜덤 고정되어 같은 사용자에게는 항상 같은 버전이 보임
(`views.result()`의 `ab_key` 부분).

## 배포 (Railway)

**환경변수** (Railway 프로젝트 Variables에 설정):

| 변수 | 값 | 비고 |
|---|---|---|
| `DJANGO_SECRET_KEY` | 랜덤 문자열 | `python -c "import secrets; print(secrets.token_urlsafe(50))"`로 생성 |
| `DJANGO_DEBUG` | `False` | 필수 — 안 정하면 기본값 `True`로 로컬처럼 동작함 |
| `DJANGO_ALLOWED_HOSTS` | (보통 비워둬도 됨) | Railway 도메인은 `RAILWAY_PUBLIC_DOMAIN`으로 자동 인식. 커스텀 도메인 쓰면 여기에 콤마로 추가 |

Postgres 플러그인을 붙이면 `DATABASE_URL`이 자동 주입되어 자동으로 그걸 씀
(안 붙이면 sqlite로 동작 — 이 앱은 세션도 DB를 안 쓰므로(아래 참고) 굳이
Postgres 없이도 잘 돌아감. admin 계정 등 실제로 뭔가 영구 저장할 게
생기면 그때 붙이는 걸 추천).

**배포 흐름**: `Procfile` 하나로 처리 —
```
web: python manage.py migrate --noinput && python manage.py collectstatic --noinput && gunicorn typetest_site.wsgi --log-file -
```
Railway가 Nixpacks로 `requirements.txt`를 인식해서 자동 빌드하고, 위 명령으로 마이그레이션 → 정적파일 수집 → gunicorn 실행까지 한 번에 처리한다.

**로컬에서 프로덕션 설정 검증한 방법** (gunicorn은 Windows에서 `fcntl` 모듈이
없어서 못 돌림 — Railway의 리눅스 컨테이너에서만 실행 가능. 그래서 로컬에선
`runserver`에 프로덕션 환경변수를 줘서 대신 검증함):
```bash
DJANGO_DEBUG=False DJANGO_SECRET_KEY=<임시키> DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost python manage.py runserver 8011
```
확인한 것: WhiteNoise가 `/static/...` 정상 서빙, `SECURE_SSL_REDIRECT`로 HTTP→HTTPS
리다이렉트 동작(301), `X-Forwarded-Proto: https` 헤더로 프록시 뒤 HTTPS 인식,
CSRF+세션(서명 쿠키) 포함한 퀴즈 전체 플로우 정상, `ALLOWED_HOSTS`에 없는
Host 헤더는 400으로 거부.

**세션을 DB가 아니라 서명 쿠키에 저장하도록 바꿈** (`SESSION_ENGINE =
'django.contrib.sessions.backends.signed_cookies'`, `settings.py`) — 이유는
1) gunicorn이 여러 워커로 뜨면 sqlite 동시 쓰기 충돌 위험이 있고,
2) Railway 컨테이너는 재배포 시 파일시스템이 초기화돼서 sqlite에 저장된
세션(퀴즈 답변, 공유카피 A/B 배정)이 날아갈 수 있어서. 이 앱 세션 데이터가
문항 답변 8개 + A/B 문자열 정도로 작아서 쿠키에 넣어도 부담 없음.

**`python manage.py check --deploy`로 확인한 것**: 시크릿 키를 제대로 된
랜덤 값으로 넣으면 필수 경고 없음. `SECURE_HSTS_INCLUDE_SUBDOMAINS`,
`SECURE_HSTS_PRELOAD`는 일부러 안 켜뒀음 (서브도메인 운영 계획 없고,
프리로드 등록은 사실상 되돌리기 어려운 조치라 신중하게 나중에 필요할 때 켜는 걸 추천).

## 아직 안 한 것 (원본 TODO 중 미착수)

- [ ] 결제 잠금 A안(990원 심화분석) / B안(보상형 광고) 라우팅
- [ ] 공유 카피 A/B 노출·클릭 트래킹 (현재는 세션 고정만 되어 있고 집계 없음)
- [ ] 결과 페이지 티어별 이미지/카테고리 색상 테마 분리 (현재는 카테고리 공통 톤 하나)
- [ ] 관리자용 콘텐츠 편집 UI (현재는 `data.py` 직접 수정)
