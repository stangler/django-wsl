from django.shortcuts import render
from django.http import HttpResponse, Http404


ARTICLES = [
    {"id": 1, "title": "Djangoテンプレートの基本", "body": "レイアウト継承は {% extends %} を使う"},
    {"id": 2, "title": "テンプレートタグ", "body": "{% for %} と {% if %} で繰り返しと分岐"},
    {"id": 3, "title": "フィルタ", "body": "{{ value|safe }} でエスケープ解除"},
]


def index(request):
    return render(request, "articles/index.html", {"articles": ARTICLES})


def show(request, pk):
    article = next((a for a in ARTICLES if a["id"] == pk), None)
    if article is None:
        raise Http404("記事が見つかりません")
    return render(request, "articles/show.html", {"article": article})


def create(request):
    return HttpResponse("記事作成フォーム")


def store(request):
    return HttpResponse("記事を保存しました")


def edit(request, pk):
    return HttpResponse(f"記事編集フォーム: ID = {pk}")


def update(request, pk):
    return HttpResponse(f"記事を更新しました: ID = {pk}")


def destroy(request, pk):
    return HttpResponse(f"記事を削除しました: ID = {pk}")
