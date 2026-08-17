# -*- coding: utf-8 -*-
from django.http import Http404
from django.shortcuts import render, redirect
from django.templatetags.static import static

from .data import CATEGORIES, get_category, score_answers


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
        answers = []
        for i in range(len(category["questions"])):
            ans = request.POST.get(f"q{i}")
            if ans not in ("A", "B", "C", "D"):
                # 답 안 한 문항이 있으면 다시 퀴즈 화면으로
                return render(
                    request,
                    "quiz/quiz.html",
                    {"category": category, "error": "모든 문항에 답해줘!"},
                )
            answers.append(ans)

        # 세션에는 답변만 저장, 채점은 결과 페이지에서 매번 다시 계산
        request.session[f"result_{slug}"] = {"answers": answers}
        return redirect("quiz:result", slug=slug)

    return render(request, "quiz/quiz.html", {"category": category})


def result(request, slug):
    """결과 페이지"""
    category = get_category(slug)
    if category is None:
        raise Http404("존재하지 않는 테스트입니다.")

    saved = request.session.get(f"result_{slug}")
    if not saved or len(saved.get("answers", [])) != len(category["questions"]):
        # 세션에 결과가 없으면 (직접 URL 접근 등) 퀴즈부터 다시
        return redirect("quiz:quiz", slug=slug)

    tier, axis_result, tier_scores = score_answers(category, saved["answers"])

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
    return render(request, "quiz/og_card.html", {"category": category, "tier": tier})
