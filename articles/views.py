from django.shortcuts import render
from django.http import HttpResponse, Http404
from django.views.decorators.http import require_POST

from .forms import ArticleForm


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
    form = ArticleForm()
    return render(request, "articles/create.html", {"form": form})


@require_POST
def store(request):
    form = ArticleForm(request.POST)
    if not form.is_valid():
        # NG のときは入力値とエラーを抱えた form をそのまま再描画する
        return render(request, "articles/create.html", {"form": form}, status=422)

    return HttpResponse("記事を保存しました")


def edit(request, pk):
    return HttpResponse(f"記事編集フォーム: ID = {pk}")


def update(request, pk):
    return HttpResponse(f"記事を更新しました: ID = {pk}")


def destroy(request, pk):
    return HttpResponse(f"記事を削除しました: ID = {pk}")
