# -*- coding: utf-8 -*-
from django.urls import path

from . import views

app_name = "quiz"

urlpatterns = [
    path("", views.index, name="index"),
    path("<slug:slug>/", views.category_landing, name="landing"),
    path("<slug:slug>/test/", views.quiz, name="quiz"),
    path("<slug:slug>/result/", views.result, name="result"),
    path("<slug:slug>/og/<str:tier_code>/", views.og_preview, name="og_preview"),
]
