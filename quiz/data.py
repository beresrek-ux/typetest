# -*- coding: utf-8 -*-
"""
유형테스트 콘텐츠 + 스코어링 데이터 (v2 - 축 기반 스코어링)

스코어링 방식 (MBTI식 axis 기반)
--------------------------------
카테고리마다 2개의 축(A, B)이 있고, 8문항 중 4문항씩 각 축에 배정된다.
각 문항의 보기(A~D)는 그 축 위에서 -2/-1/+1/+2 값을 가진다
(-2 = 그 축의 Low 극단, +2 = High 극단).

8문항 답변이 끝나면:
  avgA = 축A에 배정된 4문항 값의 평균
  avgB = 축B에 배정된 4문항 값의 평균
두 값 다 절댓값이 NEUTRAL_BAND 이하면 -> "중립" 티어(5번째 티어)로 매칭.
아니면 (axisA 고/저, axisB 고/저) 조합으로 4개 티어 중 하나에 매칭.

각 티어는 "quadrant" 값으로 다음 중 하나를 가진다:
  "HH" (A고 B고) / "HL" (A고 B저) / "LH" (A저 B고) / "LL" (A저 B저) / "NEUTRAL"

이 방식의 장점: 답변 조합이 특정 티어 하나로만 쏠리는 구조적 결함이 없고,
"뚜렷한 성향이 없는" 사람이 자연스럽게 5번째(중립) 티어로 가게 된다.
"""

NEUTRAL_BAND = 0.25  # |avgA|, |avgB| 가 이 값 이하면 중립 티어로 판정
# (문항 4개 값 {-2,-1,1,2}의 sum 분포를 계산해 보정한 값:
#  |sum|<=1 즉 |avg|<=0.25 일 때 두 축 동시 중립 확률 ≈ 13%,
#  나머지 4개 분면이 ≈ 22%씩 나눠 가져 5개 티어가 고르게 분포됨)


CATEGORIES = [
    {
        "slug": "love",
        "title": "너의 연애 방어기제 유형은?",
        "short_title": "연애/관계 스타일",
        "emoji": "💘",
        "intro": "썸, 연애, 이별... 그 안에서 너는 어떤 식으로 나를 지키고 있을까?",
        "axes": {
            "A": {"name": "감정표현 강도", "high": "적극적으로 표현", "low": "잘 안 드러냄"},
            "B": {"name": "관계 개입도", "high": "적극적으로 개입/행동", "low": "소극적/관망"},
        },
        "tiers": [
            {
                "code": "T1",
                "emoji": "🕵️",
                "name": "냉철 분석형",
                "desc": "감정보다 상황 파악이 먼저. 상대의 패턴을 분석하고 전략적으로 접근해.",
                "quadrant": "LH",
            },
            {
                "code": "T2",
                "emoji": "🔥",
                "name": "올인 직진형",
                "desc": "좋으면 좋다고 바로 표현. 밀당 못 함, 상처도 잘 받지만 후회는 없어.",
                "quadrant": "HH",
            },
            {
                "code": "T3",
                "emoji": "🌊",
                "name": "잔잔 회피형",
                "desc": "갈등이 무서워서 피해. 마음은 있는데 표현이 서툴러.",
                "quadrant": "LL",
            },
            {
                "code": "T4",
                "emoji": "🎭",
                "name": "밀당 고수형",
                "desc": "감정 컨트롤의 달인. 상대가 먼저 다가오게 만드는 타입.",
                "quadrant": "HL",
            },
            {
                "code": "T5",
                "emoji": "🌙",
                "name": "혼자가 편한형",
                "desc": "연애보다 나 자신이 우선. 상대에게 기대하지 않아서 상처도 덜 받아.",
                "quadrant": "NEUTRAL",
            },
        ],
        "questions": [
            {
                "text": "썸 타는 상대가 답장이 늦으면?",
                "axis": "B",
                "choices": [
                    ("A", "바쁜가보다 하고 기다린다", -2),
                    ("B", "왜 늦지 계속 신경쓰인다", -1),
                    ("C", "나도 늦게 보낸다", 1),
                    ("D", "먼저 무슨 일 있냐고 물어본다", 2),
                ],
            },
            {
                "text": "좋아하는 마음을 먼저 표현하는 편?",
                "axis": "A",
                "choices": [
                    ("A", "티 안 나게 숨긴다", -2),
                    ("B", "은근히 티 낸다", 1),
                    ("C", "직진해서 고백한다", 2),
                    ("D", "친구들한테만 말한다", -1),
                ],
            },
            {
                "text": "이별 후 SNS에서 상대를 어떻게 하나요?",
                "axis": "B",
                "choices": [
                    ("A", "바로 차단/삭제", 2),
                    ("B", "그냥 둔다 (안 보려고 노력)", -2),
                    ("C", "가끔 몰래 본다", -1),
                    ("D", "팔로우 유지, 아무렇지 않은 척", 1),
                ],
            },
            {
                "text": "연인이 답장을 안 하면?",
                "axis": "A",
                "choices": [
                    ("A", "화가 난다", 2),
                    ("B", "무슨 일 있나 걱정된다", 1),
                    ("C", "나도 안 한다", -1),
                    ("D", "신경 안 쓴다", -2),
                ],
            },
            {
                "text": "다툰 후 화해는 누가 먼저?",
                "axis": "B",
                "choices": [
                    ("A", "내가 먼저 (관계가 더 중요)", 2),
                    ("B", "상대가 먼저 해야 (자존심)", -1),
                    ("C", "시간이 해결해준다", -2),
                    ("D", "바로 대화로 푼다", 1),
                ],
            },
            {
                "text": "상대의 과거 연애사가 궁금한가요?",
                "axis": "B",
                "choices": [
                    ("A", "안 궁금하다", -2),
                    ("B", "조금 궁금하지만 안 물어본다", -1),
                    ("C", "직접 물어본다", 2),
                    ("D", "은근슬쩍 캐본다", 1),
                ],
            },
            {
                "text": "기념일을 챙기는 스타일은?",
                "axis": "A",
                "choices": [
                    ("A", "철저히 챙긴다", 2),
                    ("B", "상대가 챙기면 나도 챙긴다", 1),
                    ("C", "잊어버리는 편", -2),
                    ("D", "특별한 이벤트보다 평소가 중요하다", -1),
                ],
            },
            {
                "text": "좋아하는 사람이 다른 사람과 친하게 지내면?",
                "axis": "A",
                "choices": [
                    ("A", "질투나지만 티는 안 낸다", -1),
                    ("B", "대놓고 서운함을 표현한다", 2),
                    ("C", "신경 안 쓴다", -2),
                    ("D", "나도 다른 사람 만난다", 1),
                ],
            },
        ],
        "share_copy": {
            "friendly": "나 연애할 때 이런 타입이래 😳 너도 해봐!",
            "meme": "내 연애 정체 들켰음... 이거 실화냐ㅋㅋ",
        },
    },
    {
        "slug": "work",
        "title": "너의 직장 생존 유형은?",
        "short_title": "직장/노동 가치관",
        "emoji": "💼",
        "intro": "월급, 워라밸, 상사... 회사에서 진짜 너의 생존 방식은?",
        "axes": {
            "A": {"name": "목소리/대응 강도", "high": "직접 표현/대응", "low": "조용히 넘어감"},
            "B": {"name": "몰입/노력 투입도", "high": "적극적으로 투입", "low": "최소한만 투입"},
        },
        "tiers": [
            {
                "code": "T1",
                "emoji": "🛡️",
                "name": "워라밸 사수형",
                "desc": "정시 출퇴근은 국룰. 일과 삶의 경계가 명확해.",
                "quadrant": "HL",
            },
            {
                "code": "T2",
                "emoji": "⚡",
                "name": "사이다 직진형",
                "desc": "부당한 건 못 참음. 할 말은 하는 스타일.",
                "quadrant": "HH",
            },
            {
                "code": "T3",
                "emoji": "🐢",
                "name": "조용한 반항형",
                "desc": "겉으론 순응, 속으론 딴생각. 최소한만 해.",
                "quadrant": "LL",
            },
            {
                "code": "T4",
                "emoji": "🚀",
                "name": "열정 올인형",
                "desc": "일이 곧 자아실현. 성과에 진심이야.",
                "quadrant": "LH",
            },
            {
                "code": "T5",
                "emoji": "🍃",
                "name": "프리라이더형",
                "desc": "최소 노력 최대 효율. 눈치껏 묻어가기 달인.",
                "quadrant": "NEUTRAL",
            },
        ],
        "questions": [
            {
                "text": "퇴근 5분 전 업무 요청이 오면?",
                "axis": "B",
                "choices": [
                    ("A", "일단 처리하고 간다", 2),
                    ("B", "내일 하겠다고 말한다", -1),
                    ("C", "못 들은 척 퇴근한다", -2),
                    ("D", "상황 봐서 판단", 1),
                ],
            },
            {
                "text": "회식 참석 vs 칼퇴?",
                "axis": "B",
                "choices": [
                    ("A", "웬만하면 참석", 2),
                    ("B", "눈치껏 참석", 1),
                    ("C", "무조건 칼퇴", -2),
                    ("D", "분위기 봐서 결정", -1),
                ],
            },
            {
                "text": "월급이 곧 열정이라고 생각하나요?",
                "axis": "B",
                "choices": [
                    ("A", "그렇다, 받는 만큼만 일한다", -2),
                    ("B", "아니다, 일은 일대로 열심히", 2),
                    ("C", "상황에 따라 다르다", 1),
                    ("D", "잘 모르겠다", -1),
                ],
            },
            {
                "text": "상사의 부당한 지시에는?",
                "axis": "A",
                "choices": [
                    ("A", "일단 따른다", -2),
                    ("B", "논리적으로 반박한다", 2),
                    ("C", "조용히 무시한다", -1),
                    ("D", "동료들과 상의 후 대응", 1),
                ],
            },
            {
                "text": "동료가 힘들어하면?",
                "axis": "B",
                "choices": [
                    ("A", "적극적으로 도와준다", 2),
                    ("B", "필요하면 돕는다", 1),
                    ("C", "내 일이 우선", -2),
                    ("D", "눈치껏 살핀다", -1),
                ],
            },
            {
                "text": "이직 고민, 얼마나 자주 하나요?",
                "axis": "A",
                "choices": [
                    ("A", "거의 안 한다", -2),
                    ("B", "가끔 한다", -1),
                    ("C", "매일 한다", 1),
                    ("D", "기회 되면 바로", 2),
                ],
            },
            {
                "text": "업무 성과를 어떻게 어필하나요?",
                "axis": "A",
                "choices": [
                    ("A", "티 안 내고 묵묵히", -2),
                    ("B", "적극적으로 어필한다", 2),
                    ("C", "딱히 어필 안 한다", -1),
                    ("D", "결과로 보여준다", 1),
                ],
            },
            {
                "text": "점심시간, 나는?",
                "axis": "A",
                "choices": [
                    ("A", "동료들과 함께", -2),
                    ("B", "혼자 조용히", -1),
                    ("C", "최대한 길게 쓴다", 2),
                    ("D", "빠르게 먹고 개인시간", 1),
                ],
            },
        ],
        "share_copy": {
            "friendly": "내 직장 유형 나왔는데 소름... 너도 확인해봐",
            "meme": "회사에서 나 이런 사람이었냐 ㅋㅋㅋ 팩폭 오지네",
        },
    },
    {
        "slug": "friends",
        "title": "우리 무리 속 내 포지션은?",
        "short_title": "친구 관계 포지션",
        "emoji": "👥",
        "intro": "단톡방, 모임, 갈등 상황... 우리 무리에서 진짜 너의 역할은?",
        "axes": {
            "A": {"name": "외향성/텐션", "high": "사교적/텐션 높음", "low": "조용함/내향적"},
            "B": {"name": "개입 적극성", "high": "적극 개입", "low": "관찰/거리두기"},
        },
        "tiers": [
            {
                "code": "T1",
                "emoji": "🦸",
                "name": "해결사형",
                "desc": "무리에 문제가 생기면 나서서 해결해. 다들 의지하는 존재.",
                "quadrant": "HH",
            },
            {
                "code": "T2",
                "emoji": "🎉",
                "name": "리액션 요정형",
                "desc": "분위기 메이커. 텐션 담당, 다들 신나게 만들어.",
                "quadrant": "HL",
            },
            {
                "code": "T3",
                "emoji": "🌫️",
                "name": "잠수 전문형",
                "desc": "있는 듯 없는 듯. 필요할 때만 나타나.",
                "quadrant": "LL",
            },
            {
                "code": "T4",
                "emoji": "👂",
                "name": "조용한 관찰자형",
                "desc": "말은 적지만 다 알고 있어. 은근히 예리해.",
                "quadrant": "LH",
            },
            {
                "code": "T5",
                "emoji": "🧭",
                "name": "분위기 조율형",
                "desc": "갈등 상황에서 중재자 역할. 다들 편하게 여겨.",
                "quadrant": "NEUTRAL",
            },
        ],
        "questions": [
            {
                "text": "단톡방에서 나는?",
                "axis": "A",
                "choices": [
                    ("A", "리액션 담당", 1),
                    ("B", "정보 공유 담당", -1),
                    ("C", "조용히 읽기만", -2),
                    ("D", "대화 주도", 2),
                ],
            },
            {
                "text": "친구가 힘들다고 연락하면?",
                "axis": "B",
                "choices": [
                    ("A", "바로 달려간다", 2),
                    ("B", "통화로 들어준다", 1),
                    ("C", "텍스트로 위로한다", -1),
                    ("D", "일단 상황부터 파악", -2),
                ],
            },
            {
                "text": "약속 취소는 먼저 말하는 편?",
                "axis": "B",
                "choices": [
                    ("A", "미리 확실히 말한다", 2),
                    ("B", "눈치 보다 말한다", -1),
                    ("C", "최대한 안 취소한다", 1),
                    ("D", "당일에 말하는 편", -2),
                ],
            },
            {
                "text": "모임에서 장소/시간 정하는 사람은?",
                "axis": "A",
                "choices": [
                    ("A", "내가 주도한다", 2),
                    ("B", "의견 내지만 결정은 안 함", 1),
                    ("C", "따라간다", -2),
                    ("D", "상황 따라 다름", -1),
                ],
            },
            {
                "text": "친구가 잘못했을 때?",
                "axis": "B",
                "choices": [
                    ("A", "솔직하게 말해준다", 2),
                    ("B", "돌려서 말한다", -1),
                    ("C", "그냥 넘어간다", -2),
                    ("D", "다른 친구와 상의", 1),
                ],
            },
            {
                "text": "새로운 사람과 친해지는 속도는?",
                "axis": "A",
                "choices": [
                    ("A", "빠르다", 2),
                    ("B", "시간이 좀 걸린다", -1),
                    ("C", "아주 오래 걸린다", -2),
                    ("D", "상황에 따라 다르다", 1),
                ],
            },
            {
                "text": "친구 사이 갈등이 생기면?",
                "axis": "B",
                "choices": [
                    ("A", "중재하려고 한다", 2),
                    ("B", "지켜본다", -1),
                    ("C", "피한다", -2),
                    ("D", "한쪽 편을 든다", 1),
                ],
            },
            {
                "text": "SNS에 친구들과 찍은 사진을 얼마나 올리나요?",
                "axis": "A",
                "choices": [
                    ("A", "자주 올린다", 2),
                    ("B", "가끔 올린다", 1),
                    ("C", "거의 안 올린다", -2),
                    ("D", "친구가 태그하면 그때", -1),
                ],
            },
        ],
        "share_copy": {
            "friendly": "나 우리 무리에서 이 포지션이었대 ㅋㅋ 친구들아 인정?",
            "meme": "내 친구 포지션 실화냐... 완전 나잖아",
        },
    },
    {
        "slug": "money",
        "title": "너의 돈 쓰는 스타일은?",
        "short_title": "소비/돈 성향",
        "emoji": "💰",
        "intro": "월급, 소비, 투자... 너의 진짜 돈 쓰는 스타일은 뭘까?",
        "axes": {
            "A": {"name": "소비 지향", "high": "쓰는 것 우선", "low": "모으는/불리는 것 우선"},
            "B": {"name": "즉흥성/과감함", "high": "즉흥적/과감", "low": "신중/계획적"},
        },
        "tiers": [
            {
                "code": "T1",
                "emoji": "💎",
                "name": "플렉스형",
                "desc": "지를 땐 화끈하게. 순간의 행복이 우선이야.",
                "quadrant": "HL",
            },
            {
                "code": "T2",
                "emoji": "🐿️",
                "name": "짠테크형",
                "desc": "티끌 모아 태산. 절약이 곧 취미야.",
                "quadrant": "LL",
            },
            {
                "code": "T3",
                "emoji": "📊",
                "name": "계획적 소비형",
                "desc": "예산 세우고 그 안에서 소비. 흔들림 없어.",
                "quadrant": "NEUTRAL",
            },
            {
                "code": "T4",
                "emoji": "🎢",
                "name": "즉흥 지름신형",
                "desc": "예쁘면 삽니다. 계획은 그때그때.",
                "quadrant": "HH",
            },
            {
                "code": "T5",
                "emoji": "📈",
                "name": "투자 올인형",
                "desc": "소비보다 자산 증식이 우선. 돈이 일하게 만들어.",
                "quadrant": "LH",
            },
        ],
        "questions": [
            {
                "text": "월급 받으면 제일 먼저?",
                "axis": "A",
                "choices": [
                    ("A", "저축부터 한다", -2),
                    ("B", "갖고 싶던 거 산다", 1),
                    ("C", "계획한 대로 쓴다", -1),
                    ("D", "일단 쓰고 본다", 2),
                ],
            },
            {
                "text": "친구가 비싼 걸 사면?",
                "axis": "B",
                "choices": [
                    ("A", "부럽지만 나는 안 산다", -2),
                    ("B", "나도 사고 싶어진다", 2),
                    ("C", "별생각 없다", 1),
                    ("D", "왜 샀는지 궁금해서 물어본다", -1),
                ],
            },
            {
                "text": "무지출 챌린지 vs 탕진잼?",
                "axis": "A",
                "choices": [
                    ("A", "무지출파", -2),
                    ("B", "탕진파", 2),
                    ("C", "둘 다 안 함", -1),
                    ("D", "상황 따라", 1),
                ],
            },
            {
                "text": "충동구매, 얼마나 자주?",
                "axis": "B",
                "choices": [
                    ("A", "거의 안 한다", -2),
                    ("B", "가끔 한다", -1),
                    ("C", "자주 한다", 1),
                    ("D", "후회하면서도 또 한다", 2),
                ],
            },
            {
                "text": "가계부/자산 관리 앱을 쓰나요?",
                "axis": "B",
                "choices": [
                    ("A", "꼼꼼히 기록한다", -2),
                    ("B", "가끔 확인만", 1),
                    ("C", "안 쓴다", 2),
                    ("D", "필요성은 느끼지만 안 함", -1),
                ],
            },
            {
                "text": "큰 소비 전 고민 시간은?",
                "axis": "B",
                "choices": [
                    ("A", "오래 고민한다", -2),
                    ("B", "적당히 고민", 1),
                    ("C", "바로 산다", 2),
                    ("D", "다른 사람 의견부터 물어본다", -1),
                ],
            },
            {
                "text": "투자에 대한 생각은?",
                "axis": "A",
                "choices": [
                    ("A", "적극적으로 한다", -2),
                    ("B", "관심은 있지만 안 함", -1),
                    ("C", "관심 없다", 2),
                    ("D", "무서워서 안 한다", 1),
                ],
            },
            {
                "text": "카드값 명세서 확인할 때 기분은?",
                "axis": "A",
                "choices": [
                    ("A", "담담하다", -2),
                    ("B", "살짝 긴장된다", -1),
                    ("C", "안 본다", 2),
                    ("D", "볼 때마다 놀란다", 1),
                ],
            },
        ],
        "share_copy": {
            "friendly": "나 돈 쓰는 스타일 나왔다 ㅋㅋ 너는 뭐일 것 같아?",
            "meme": "내 소비 습관 완전 들켰음... 이거 못 숨김",
        },
    },
]


def get_category(slug):
    for cat in CATEGORIES:
        if cat["slug"] == slug:
            return cat
    return None


def score_answers(category, answers):
    """
    answers: list of 8 strings, each 'A'/'B'/'C'/'D', in question order.

    returns: (tier, axis_result, tier_scores)
      tier        : 매칭된 티어 dict
      axis_result : {"avgA": float, "avgB": float, "poleA": "high"/"low",
                     "poleB": "high"/"low", "is_neutral": bool}
      tier_scores : [(tier, pct), ...] 결과 화면 막대그래프용 상대 친화도(0~100)
    """
    sums = {"A": 0, "B": 0}
    counts = {"A": 0, "B": 0}

    for q, ans in zip(category["questions"], answers):
        axis = q["axis"]
        for letter, _text, value in q["choices"]:
            if letter == ans:
                sums[axis] += value
                counts[axis] += 1
                break

    avgA = sums["A"] / counts["A"] if counts["A"] else 0
    avgB = sums["B"] / counts["B"] if counts["B"] else 0

    is_neutral = abs(avgA) <= NEUTRAL_BAND and abs(avgB) <= NEUTRAL_BAND
    poleA = "high" if avgA >= 0 else "low"
    poleB = "high" if avgB >= 0 else "low"

    if is_neutral:
        winning_quadrant = "NEUTRAL"
    else:
        winning_quadrant = ("H" if poleA == "high" else "L") + ("H" if poleB == "high" else "L")

    tier = next(t for t in category["tiers"] if t["quadrant"] == winning_quadrant)

    # 결과 화면 막대그래프용: 각 티어가 이 사용자의 axis 위치와 얼마나 "친화적"인지 계산
    #
    # 주의: quadrant 티어의 친화도(signA*avgA + signB*avgB, 범위 대략 -4~+4)와
    # NEUTRAL 티어의 친화도(-(|avgA|+|avgB|), 범위 0~-4)는 부호가 반대라
    # 같은 척도로 min-max 정규화하면 "승자로 뽑힌 티어인데 막대는 제일 짧은"
    # 모순이 항상 생긴다 (둘이 사실상 서로의 음수 관계이기 때문).
    # 그래서 승자 티어는 항상 100%로 고정하고, 나머지 4개 티어끼리만
    # min-max 정규화해서 "얼마나 근접했는지"를 0~88% 사이에 보여준다.
    def affinity(quadrant):
        if quadrant == "NEUTRAL":
            return -(abs(avgA) + abs(avgB))  # 중심에 가까울수록 0에 가까움(최대)
        signA = 1 if quadrant[0] == "H" else -1
        signB = 1 if quadrant[1] == "H" else -1
        return signA * avgA + signB * avgB

    raw = {t["code"]: affinity(t["quadrant"]) for t in category["tiers"]}
    other_values = [v for code, v in raw.items() if code != tier["code"]]
    lo, hi = (min(other_values), max(other_values)) if other_values else (0, 0)
    span = (hi - lo) or 1  # 전부 동일값(랜덤이지만 우연히 동점 등) 방지

    tier_scores = []
    for t in category["tiers"]:
        if t["code"] == tier["code"]:
            pct = 100
        else:
            pct = round((raw[t["code"]] - lo) / span * 88)
        tier_scores.append((t, pct))

    axis_result = {
        "avgA": round(avgA, 2),
        "avgB": round(avgB, 2),
        "poleA": poleA,
        "poleB": poleB,
        "is_neutral": is_neutral,
    }

    return tier, axis_result, tier_scores


def build_ideal_answers(category, tier):
    """주어진 티어의 quadrant를 극단적으로 만족하는 답변 조합을 만든다.

    실제 사용자 답변이 아니라, og:image 미리보기 카드처럼 "이 티어가 나오면
    점수 그래프가 대략 이런 모양이다"를 보여주기 위한 대표값이 필요할 때 쓴다.
    (og:image는 문항 조합별로 매번 만들 수 없어서 4카테고리x5티어 = 20장을
    미리 캡처해두는데, 그때 각 티어를 "가장 확실하게" 나타내는 답변으로
    score_answers()를 돌리면 실제 스코어링 로직과 어긋나지 않는 그래프가 나온다)
    """
    axis_questions = {"A": [], "B": []}
    for i, q in enumerate(category["questions"]):
        axis_questions[q["axis"]].append(i)

    quadrant = tier["quadrant"]
    if quadrant == "NEUTRAL":
        want = {"A": "N", "B": "N"}
    else:
        want = {"A": quadrant[0], "B": quadrant[1]}

    answers = [None] * len(category["questions"])
    for axis in ("A", "B"):
        idxs = axis_questions[axis]
        if want[axis] == "N":
            # 절반은 +2, 절반은 -2로 골라서 평균이 0 근처(중립)가 되게 함
            picks = (["H", "L"] * len(idxs))[: len(idxs)]
        elif want[axis] == "H":
            picks = ["H"] * len(idxs)
        else:
            picks = ["L"] * len(idxs)

        for qi, pick in zip(idxs, picks):
            q = category["questions"][qi]
            target_value = 2 if pick == "H" else -2
            letter = next(l for l, _text, v in q["choices"] if v == target_value)
            answers[qi] = letter

    return answers
