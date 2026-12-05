# Django 学習リポジトリ（WSL環境）

Django 学び直し用のリポジトリです。WSL 上の環境構築手順と、学習ダッシュボードで進めた内容のメモをここに残します。あとから見直して復習するための記録です。

- 学習の進め方：ダッシュボードのモジュール順に、1日1時間ペースを目安
- 進捗サマリ：**3 / 14 モジュール完了**（フェーズ1 進行中）

---

## 学習メモ

モジュールごとに「やったこと」「他フレームワークとの違い」「つまずいた点」を残します。新しいモジュールが終わるたびに、下に追記していきます。

### 1. 環境構築と全体像 — 2026-12-05 ✅ 完了

**やったこと**

- WSL2（Ubuntu）上で、mise を使って Python 3.12 をインストール
- `mkdir django-wsl` で作業ディレクトリを作成し、`cd` で移動
- uv で仮想環境を作成し、Django をインストール
- `django-admin startproject config .` でプロジェクト作成、`python manage.py startapp articles` でアプリ作成
- `settings.py` に `articles` を `INSTALLED_APPS` に追加
- `python manage.py shell` で User モデルを1件作成し、取得・削除まで行った
- `python manage.py runserver` で開発サーバーを起動し、ウェルカムページの表示を確認

**他フレームワークとの違いメモ**

- バージョン管理は mise（Python は `mise install python@3.12`）、パッケージ管理は uv（`uv pip install django`）
- プロジェクト作成は Laravel が `composer create-project laravel/laravel <app_name>`、Rails が `rails new <app_name>`、Django が `django-admin startproject <project_name> .`。Laravel・Rails は新しいディレクトリを自動で作るが、Django の末尾 `.` は「今のディレクトリに作る」指定なので、先に `mkdir` と `cd` で作業ディレクトリを用意する（`.` を付けないと `config/` の中にさらに `config/` ができる入れ子になる）
- `python manage.py` が Laravel の `php artisan` / Rails の `rails` に相当する
- Django は「プロジェクト」と「アプリ」の2層構造。プロジェクトは `startproject`、アプリは `startapp` で作成
- デフォルトで SQLite を使用するため、学習用途では追加設定なしで使える

**つまずいた点・注意点**

- `mise use python 3.12`（スペース区切り）ではなく `mise use python@3.12`（@区切り）が正しい書式
- `settings.py` の `INSTALLED_APPS` に `articles` を追加しないと、テンプレートが見つからない（TemplateDoesNotExist）
- `sed` での改行含む置換は `s` コマンドではなく `a`（append）コマンドを使う

#### 手を動かす課題：shell で User モデルを1件作って取得する

**1. shell を起動**

```bash
uv run python manage.py shell
```

**2. User を 1 件作成**

```python
from django.contrib.auth.models import User

user = User.objects.create_user(
    username="testuser",
    email="test@example.com",
    password="password"
)
```

**3. 作成した User を取得・確認**

```python
User.objects.first()
User.objects.all()
```

**4. User を削除**

```python
user.delete()
```

**5. 削除を確認**

```python
User.objects.count()  # 0 なら削除成功
```

**6. shell を終了**

```python
exit()
```

#### Django と他フレームワークの対応表

| 項目 | Laravel | Rails | Django |
|------|---------|-------|--------|
| プロジェクト作成 | `composer create-project laravel/laravel <app_name>` | `rails new <app_name>` | `django-admin startproject <project_name> .`（事前に `mkdir` / `cd`） |
| アプリ作成 | 組み込み | 組み込み | `python manage.py startapp` |
| 開発サーバー | `php artisan serve` | `rails server` | `python manage.py runserver` |
| シェル | `php artisan tinker` | `rails console` | `python manage.py shell` |
| マイグレーション | `php artisan migrate` | `rails db:migrate` | `python manage.py migrate` |

---

### 2. ルーティングとコントローラ — 2026-12-05 ✅ 完了

**やったこと**

- `articles/urls.py` を手書きで作成し、記事CRUDの7ルートを定義
- `config/urls.py` に `path("articles/", include("articles.urls"))` を追加
- `articles/views.py` に7つのアクション（関数ベースビュー）を実装
- ブラウザで `/articles/`、`/articles/create/`、`/articles/1/` などにアクセスし、各アクションが呼ばれることを確認

**他フレームワークとの違いメモ**

- Django には `Route::resource()` や `resources` のような一括定義がない。7ルートを手書きで定義する
- Django では「コントローラ」という概念はなく、「ビュー」がそれに相当する
- 関数ベースビュー（FBV）を使うと、他フレームワークのコントローラアクションとの対応が分かりやすい
- URL パラメータは `path("<int:pk>/", ...)` のように型付きで定義する

**つまずいた点・注意点**

- Django のルート確認コマンド（`route:list` 相当）は標準ではない。`django-extensions` を入れると `show_urls` が使える
- ルート `/` には何も定義していないので、`/articles/` からアクセスする必要がある

#### 手を動かす課題：記事CRUDのルートを手書きで定義する

**1. articles/urls.py を作成**

```python
from django.urls import path
from . import views

app_name = "articles"

urlpatterns = [
    path("", views.index, name="index"),
    path("create/", views.create, name="create"),
    path("store/", views.store, name="store"),
    path("<int:pk>/", views.show, name="show"),
    path("<int:pk>/edit/", views.edit, name="edit"),
    path("<int:pk>/update/", views.update, name="update"),
    path("<int:pk>/destroy/", views.destroy, name="destroy"),
]
```

**2. config/urls.py に include を追加**

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("articles/", include("articles.urls")),
]
```

**3. articles/views.py にアクションを実装**

```python
from django.shortcuts import render
from django.http import HttpResponse


def index(request):
    return HttpResponse("記事一覧ページ")


def create(request):
    return HttpResponse("記事作成フォーム")


def store(request):
    return HttpResponse("記事を保存しました")


def show(request, pk):
    return HttpResponse(f"記事詳細: ID = {pk}")


def edit(request, pk):
    return HttpResponse(f"記事編集フォーム: ID = {pk}")


def update(request, pk):
    return HttpResponse(f"記事を更新しました: ID = {pk}")


def destroy(request, pk):
    return HttpResponse(f"記事を削除しました: ID = {pk}")
```

**4. ブラウザで動作確認**

```bash
uv run python manage.py runserver
```

- `http://127.0.0.1:8000/articles/` → "記事一覧ページ"
- `http://127.0.0.1:8000/articles/create/` → "記事作成フォーム"
- `http://127.0.0.1:8000/articles/1/` → "記事詳細: ID = 1"

#### Django と他フレームワークの対応表

| 項目 | Laravel | Rails | Django |
|------|---------|-------|--------|
| ルート定義 | `routes/web.php` | `config/routes.rb` | `urls.py` |
| resource ルート | `Route::resource()` | `resources` | 手書き（7ルート） |
| コントローラ | クラスメソッド | クラスメソッド | 関数ベースビュー |
| パラメータ取得 | 引数で受け取る | `params[:id]` | 引数で受け取る |
| ルート確認 | `php artisan route:list` | `rails routes` | `show_urls`（拡張） |

---

### 3. ビュー・テンプレート（Django Template） — 2026-12-05 ✅ 完了

**やったこと**

- `articles/templates/layouts/base.html` に共通レイアウトを作成（`{% block %}` で差し込み位置を指定）
- `articles/templates/components/card.html` にコンポーネントを作成
- `articles/templates/articles/index.html`（一覧）と `show.html`（詳細）を `{% extends %}` / `{% block %}` で作成
- `articles/views.py` の `index` / `show` を `render()` でテンプレートを返すよう変更（記事データは配列で固定）
- 存在しない ID は `Http404` を `raise` して 404 にする
- ブラウザで `/articles/`、`/articles/1/`、`/articles/999/`（404）を確認

**他フレームワークとの違いメモ**

- Django Template の `{% extends %}` / `{% block %}` は、Blade の `@extends` / `@section` や ERB の `yield` / `content_for` に相当する
- 値の出力は `{{ }}` が自動エスケープ、`{{ x|safe }}` がエスケープなし（Blade の `{!! !!}`、ERB の `raw` に相当）
- ルートURLは `{% url "articles:show" article.id %}` で生成（Blade の `route()`、ERB の `article_path` に相当）
- テンプレートの探索パスは `INSTALLED_APPS` に登録されたアプリの `templates/` ディレクトリ

**つまずいた点・注意点**

- `INSTALLED_APPS` に `articles` を追加しないとテンプレートが見つからない（TemplateDoesNotExist）
- `raise Http404(...)` で 404 を返す（Laravel の `abort(404)`、Rails の `head :not_found` に相当）
- `safe` フィルタは信頼できる HTML にだけ使う。ユーザー入力を出すと XSS の原因になる

#### 手を動かす課題：記事一覧・詳細画面を共通レイアウト付きで作る

**1. ディレクトリを作成**

```bash
mkdir -p articles/templates/articles
mkdir -p articles/templates/layouts
mkdir -p articles/templates/components
```

**2. 共通レイアウト（`articles/templates/layouts/base.html`）**

```html
<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}{% endblock %} | Articles</title>
  <style>
    body { font-family: sans-serif; margin: 0; color: #222; }
    header { background: #092e20; padding: 12px 24px; }
    header a { color: #fff; font-weight: bold; text-decoration: none; }
    main { max-width: 720px; margin: 24px auto; padding: 0 16px; }
    footer { text-align: center; color: #888; padding: 24px; }
    .card { border: 1px solid #ddd; border-radius: 8px; padding: 16px; }
  </style>
</head>
<body>
  <header><a href="{% url "articles:index" %}">Articles</a></header>
  <main>{% block content %}{% endblock %}</main>
  <footer>django-wsl</footer>
</body>
</html>
```

**3. コンポーネント（`articles/templates/components/card.html`）**

```html
<div class="card">
  <h2>{{ title }}</h2>
  <div>{{ content }}</div>
</div>
```

**4. 一覧（`articles/templates/articles/index.html`）**

```html
{% extends "layouts/base.html" %}

{% block title %}記事一覧{% endblock %}

{% block content %}
  <h1>記事一覧</h1>
  {% if articles %}
    <ul>
      {% for article in articles %}
        <li><a href="{% url "articles:show" article.id %}">{{ article.title }}</a></li>
      {% endfor %}
    </ul>
  {% else %}
    <p>記事なし</p>
  {% endif %}
{% endblock %}
```

**5. 詳細（`articles/templates/articles/show.html`）**

```html
{% extends "layouts/base.html" %}

{% block title %}{{ article.title }}{% endblock %}

{% block content %}
  {% include "components/card.html" with title=article.title content=article.body %}
  <p><a href="{% url "articles:index" %}">一覧へ戻る</a></p>
{% endblock %}
```

**6. ビューを更新（`articles/views.py`）**

```python
from django.shortcuts import render
from django.http import Http404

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
```

**7. ブラウザで動作確認**

```bash
uv run python manage.py runserver
```

- `http://127.0.0.1:8000/articles/` → 一覧（3件表示、リンクあり）
- `http://127.0.0.1:8000/articles/1/` → 詳細（ID=1の内容がカード表示）
- `http://127.0.0.1:8000/articles/999/` → 404（記事が見つかりません）

#### Django と他フレームワークの対応表（ビュー）

| 項目 | Laravel (Blade) | Rails (ERB) | Django (Template) |
|------|-----------------|-------------|-------------------|
| レイアウト継承 | `@extends` | 自動（同名レイアウト） | `{% extends %}` |
| 差し込み位置 | `@yield` / `@section` | `yield` / `content_for` | `{% block %}` |
| 出力（エスケープあり） | `{{ $x }}` | `<%= %>` | `{{ x }}` |
| 出力（エスケープなし） | `{!! $x !!}` | `raw` | `{{ x\|safe }}` |
| 繰り返し | `@foreach` | `.each` | `{% for %}` |
| 条件分岐 | `@if` | `if` | `{% if %}` |
| ルートURL | `route()` | `article_path` | `{% url %}` |
| 部分テンプレート | `@include` | `render partial:` | `{% include %}` |
| 404返却 | `abort(404)` | `head :not_found` | `raise Http404(...)` |
