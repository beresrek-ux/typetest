# -*- coding: utf-8 -*-
from django.http import Http404
from django.shortcuts import render, redirect
from django.templatetags.static import static
from django.urls import reverse

from .data import CATEGORIES, build_ideal_answers, get_category, score_answers


def index(request):
    """4개 카테고리 랜딩 카드 페이지"""
    return render(request, "quiz/index.html", {"categories": CATEGORIES})


def category_landing(request, slug):
    """카테고리별 인트로 (테스트 시작 페이지)"""
    category = get_category(slug)
    if category is None:
        raise Http404("존재하지 않는 테스트입니다.")
    return render(request, "quiz/landing.html", {"category": category})


def quiz(request, slug):
    """질문 화면 (한 페이지에서 JS로 8문항 진행 후 결과로 POST)"""
    category = get_category(slug)
    if category is None:
        raise Http404("존재하지 않는 테스트입니다.")

    if request.method == "POST":
        n_questions = len(category["questions"])
        partial_answers = [request.POST.get(f"q{i}") for i in range(n_questions)]
        missing_index = next(
            (i for i, a in enumerate(partial_answers) if a not in ("A", "B", "C", "D")),
            None,
        )
        if missing_index is not None:
            # 터치 오차/네트워크 지연 등으로 문항 하나가 안 잡혀도 8개를
            # 처음부터 다시 하게 만들지 않고, 이미 잡힌 답변은 그대로 두고
            # 누락된 문항부터 재개시킨다.
            return render(
                request,
                "quiz/quiz.html",
                {
                    "category": category,
                    "error": "일부 문항이 저장되지 않았어! 이어서 답해줘.",
                    "resume_index": missing_index,
                    "initial_answers": partial_answers,
                },
            )
        answers = partial_answers

        # 답변은 URL 쿼리파라미터(?a=ABCDABCD)에 실어서 넘긴다.
        # 세션에도 같이 저장해두지만(동일 브라우저 내 새로고침 등 대비),
        # 세션은 카카오톡 인앱브라우저 -> 크롬 등 "다른 브라우저로 열기"
        # 상황에서 공유가 안 돼서(웹뷰마다 쿠키 저장소가 분리됨) 결과 페이지
        # URL 자체가 답변을 갖고 있어야 어느 브라우저로 열어도 같은 결과가
        # 재현된다.
        answer_param = "".join(answers)
        request.session[f"result_{slug}"] = {"answers": answers}
        return redirect(f"{reverse('quiz:result', args=[slug])}?a={answer_param}")

    return render(
        request,
        "quiz/quiz.html",
        {
            "category": category,
            "resume_index": 0,
            "initial_answers": [None] * len(category["questions"]),
        },
    )


def result(request, slug):
    """결과 페이지"""
    category = get_category(slug)
    if category is None:
        raise Http404("존재하지 않는 테스트입니다.")

    n_questions = len(category["questions"])
    answer_param = request.GET.get("a", "")
    valid_chars = set("ABCD")

    if len(answer_param) == n_questions and set(answer_param) <= valid_chars:
        # URL에 답변이 실려있으면 세션 없이도 바로 채점 (다른 브라우저로
        # 열어도, 공유받은 링크를 처음 여는 사람도 항상 동일하게 동작)
        answers = list(answer_param)
    else:
        saved = request.session.get(f"result_{slug}")
        if not saved or len(saved.get("answers", [])) != n_questions:
            # URL 파라미터도 없고 세션에도 없으면 (직접 URL 접근 등) 퀴즈부터 다시
            return redirect("quiz:quiz", slug=slug)
        answers = saved["answers"]

    tier, axis_result, tier_scores = score_answers(category, answers)

    # 티어별 상대 친화도 (막대그래프용) - 1등 티어를 표시에서 구분하기 위해 is_best 플래그 추가
    score_bars = [
        {"tier": t, "pct": pct, "is_best": t["quadrant"] == tier["quadrant"]}
        for t, pct in tier_scores
    ]

    # 공유 카피 A/B: 세션 고정 (같은 사용자는 항상 같은 버전을 보도록)
    ab_key = "share_copy_variant"
    variant = request.session.get(ab_key)
    if variant not in ("friendly", "meme"):
        import random

        variant = random.choice(["friendly", "meme"])
        request.session[ab_key] = variant

    other_categories = [c for c in CATEGORIES if c["slug"] != slug]

    og_image_path = f"quiz/og/{slug}-{tier['code'].lower()}.png"
    og_image_url = request.build_absolute_uri(static(og_image_path))

    return render(
        request,
        "quiz/result.html",
        {
            "category": category,
            "tier": tier,
            "score_bars": score_bars,
            "share_text": category["share_copy"][variant],
            "share_variant": variant,
            "other_categories": other_categories,
            "og_image_url": og_image_url,
        },
    )


def og_preview(request, slug, tier_code):
    """카카오톡 등 링크 미리보기 카드용 og:image를 만들기 위한 렌더 전용 뷰.
    quiz/data.py에 있는 20개(4카테고리x5티어) 조합을 각각 1200x630으로
    캡처해서 quiz/static/quiz/og/에 정적 파일로 저장해두고 실제로는 그 정적
    파일을 서빙한다 (og:image는 매 요청마다 동적 렌더링할 필요 없음).
    캡처 스크립트: scripts/generate_og_images.py 참고.
    """
    category = get_category(slug)
    if category is None:
        raise Http404("존재하지 않는 테스트입니다.")
    tier = next((t for t in category["tiers"] if t["code"] == tier_code), None)
    if tier is None:
        raise Http404("존재하지 않는 티어입니다.")

    # 실제 사용자 답변이 없으니, 이 티어를 가장 확실하게 대표하는 답변으로
    # 채점 로직을 그대로 돌려서 그래프 비율을 만든다 (숫자를 임의로 지어내지 않음)
    ideal_answers = build_ideal_answers(category, tier)
    _tier, _axis_result, tier_scores = score_answers(category, ideal_answers)
    score_bars = [
        {"tier": t, "pct": pct, "is_best": t["quadrant"] == tier["quadrant"]}
        for t, pct in tier_scores
    ]

    return render(
        request,
        "quiz/og_card.html",
        {"category": category, "tier": tier, "score_bars": score_bars},
    )
