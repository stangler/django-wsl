from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ArticleForm
from .models import Article


def index(request):
    """公開済みの記事だけを表示する一覧。"""
    articles = Article.objects.published().order_by("-published_at")

    # コレクション操作（map / filter）の例。
    # Django テンプレートでは map / filter を書きにくいので、ビュー側でまとめておく。
    # Laravel の $articles->map(...)->all()、Rails の @articles.map { ... } に対応する。
    titles = [article.title for article in articles]
    # Laravel の $articles->filter(...)、Rails の @articles.select { ... } に対応する。
    long_bodies = [article for article in articles if len(article.body) >= 30]

    return render(
        request,
        "articles/index.html",
        {
            "articles": articles,
            "titles": titles,
            "long_bodies": long_bodies,
        },
    )


def all_articles(request):
    """管理用の全件一覧。公開済みかどうかを区別して表示する。"""
    articles = Article.objects.order_by("-published_at")
    return render(request, "articles/all.html", {"articles": articles})


def create(request):
    form = ArticleForm()
    return render(request, "articles/create.html", {"form": form})


@require_POST
def store(request):
    form = ArticleForm(request.POST)
    if not form.is_valid():
        # NG のときは入力値とエラーを抱えた form をそのまま再描画する
        return render(request, "articles/create.html", {"form": form}, status=422)

    # form.save() は Meta.fields に列挙したフィールドだけ.cleaned_data 経由で代入する。
    # title / body / published_at 以外のキーがリクエストに混ざっていても保存されない。
    article = form.save()
    return redirect("articles:show", pk=article.pk)


def show(request, pk):
    article = get_object_or_404(Article, pk=pk)
    return render(request, "articles/show.html", {"article": article})


def edit(request, pk):
    article = get_object_or_404(Article, pk=pk)
    form = ArticleForm(instance=article)
    return render(request, "articles/edit.html", {"article": article, "form": form})


@require_POST
def update(request, pk):
    article = get_object_or_404(Article, pk=pk)
    # published_at がリクエストに含まれていない場合は「変更なし」とする。
    # ModelForm は「空の値」と「キーがない」を区別せず、キーがない項目は
    # None に上書きするため、元の値を控えておき後で戻す。
    # Laravel の $request->validated() / Rails の params.permit は
    # リクエストにないキーを含まないので、どちらも同じ挙動（保持）になる。
    original_published_at = article.published_at

    form = ArticleForm(request.POST, instance=article)
    if not form.is_valid():
        # NG のときは入力値とエラーを抱えた form をそのまま再描画する
        return render(request, "articles/edit.html", {"article": article, "form": form}, status=422)

    if "published_at" not in request.POST:
        form.instance.published_at = original_published_at

    form.save()
    return redirect("articles:show", pk=article.pk)


@require_POST
def destroy(request, pk):
    article = get_object_or_404(Article, pk=pk)
    article.delete()
    return redirect("articles:index")
