# Django 学習リポジトリ（WSL環境）

Django 学び直し用のリポジトリです。WSL 上の環境構築手順と、学習ダッシュボードで進めた内容のメモをここに残します。あとから見直して復習するための記録です。

- 学習の進め方：ダッシュボードのモジュール順に、1日1時間ペースを目安
- 進捗サマリ：**5 / 14 モジュール完了**（フェーズ1 進行中）

---

## セットアップ手順（モジュール1の詳細記録）

### 1. 前提

- WSL2（Ubuntu）がセットアップ済みであること
- mise と uv がインストール済みであること

### 2. Python（mise 経由）

```bash
mise use python@3.12
python --version
```

`mise use python@3.12`（@区切り）が正しい書式。`mise use python 3.12`（スペース区切り）は不正。

### 3. プロジェクトの作成

```bash
cd ~/projects
mkdir django-wsl && cd django-wsl
uv venv && uv pip install django
```

`startproject` の末尾の `.` は「今のディレクトリに作る」指定なので、先に作業ディレクトリを用意しておく。以降のコマンドは、uv で作った仮想環境の中で実行する（`uv run` を付けるか、仮想環境を有効にする）。

```bash
uv run django-admin startproject config .
uv run python manage.py startapp articles
```

### 4. アプリの登録

`config/settings.py` の `INSTALLED_APPS` に `articles` を追加する。

```python
INSTALLED_APPS = [
    # ...
    "articles",
]
```

追加しないと、テンプレートが見つからず `TemplateDoesNotExist` になる。

### 5. 開発サーバーの起動

```bash
uv run python manage.py runserver
```

ブラウザで `http://127.0.0.1:8000` にアクセスすると、Django のウェルカムページが表示されます。

---

## 学習メモ

モジュールごとに「やったこと」「他フレームワークとの違い」「つまずいた点」を残します。新しいモジュールが終わるたびに、下に追記していきます。

> このリポジトリは `db.sqlite3` を Git 管理に含めていません。クローン後は、仮想環境を用意してから `uv run python manage.py migrate` を実行して DB を作成してから `runserver` を起動してください。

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

---

### 4. バリデーションとフォーム — 2026-12-06 ✅ 完了

**やったこと**

- `articles/forms.py` に `ArticleForm`（`forms.Form`）を作成。`title` は `max_length=100`（空は `CharField` の既定で必須）、`body` は `Textarea` ウィジェット付きの `CharField`
- 記事はまだ DB に保存していないので `ModelForm` ではなく `forms.Form` を使った
- `articles/views.py` の `create` で空の `ArticleForm()` をテンプレートに渡し、`store` を `@require_POST` にして `ArticleForm(request.POST)` → `form.is_valid()` で検証する形に変更
- NG のときは `render(request, "articles/create.html", {"form": form}, status=422)` で、入力値とエラーを抱えた `form` を同じテンプレートに返す（入力値は `form` が自動で保持する）
- `articles/templates/articles/create.html` を作成。`{% csrf_token %}` を入れ、エラーは全体の一覧と項目ごとの両方で表示
- `config/settings.py` の `LANGUAGE_CODE = 'ja'` と `TIME_ZONE = 'Asia/Tokyo'` に変更（`USE_I18N = True` は既定のまま）
- 空送信・title 101文字・title 100文字ちょうど・正常値の4パターンを curl で確認（結果は下の「手を動かす課題」の手順6）

**他フレームワークとの違いメモ**

- **バリデーションの置き場所が「フォームクラス」**というのが Django の特徴。Laravel は FormRequest（`rules()`）、Rails はモデル（`validates`）に書くが、Django は `forms.Form` / `ModelForm` の**フィールド定義そのもの**がバリデーションになる。`CharField(max_length=100)` と書いた時点で「必須・最大100文字」が決まり、別にルールを列挙する必要がない
- Django のフォームは **HTML の生成まで担う**。`{{ form.title }}` で `<input>` が出力され、`value` に旧入力、`aria-invalid` と `aria-describedby` にエラー状態が入る。Laravel / Rails でもフォームビルダーはあるが、Django はテンプレート側の記述が最も少なくて済む
- **Strong Parameters / `$fillable` に相当する仕組みが要らない**。Django はフォームクラスに定義したフィールド以外の入力を受け取らない（`form.cleaned_data` に載らない）。Laravel は `$fillable` で一括代入を守り、Rails は `permit` で許可するが、Django はフォームのフィールド定義がそのまま許可リストになる
- **FormRequest の `authorize()` に相当するものはフォームに無い**。認可は `@login_required` や `user_passes_test` などのデコレータ、あるいは `PermissionRequiredMixin` で行う。Django のフォームは「入力の検証」だけに責務を絞っている
- 検証失敗時の応答は、Django は `render(..., status=422)` で同じテンプレートを描き直す（Rails と同じ）。Laravel は 302 リダイレクト＋セッションに旧入力を持たせる違いがある
- エラーメッセージの日本語化は、Django が `LANGUAGE_CODE = 'ja'` を設定するだけで **Django 同梱の翻訳（`django/conf/locale/ja/`）が効く**。メッセージを自分で書く必要はない。Laravel は `lang/ja/validation.php` を用意し、Rails は `config/locales/ja.yml` を書く（rails-i18n で補完）必要がある
- `TIME_ZONE = 'Asia/Tokyo'` は、`USE_TZ = True` のとき「表示時のタイムゾーン」になる。DB には UTC で保存される

**つまずいた点・注意点**

- `LANGUAGE_CODE = 'ja'` にして `USE_I18N = True` が有効なら、Django 同梱の日本語訳がそのまま使われる。`USE_I18N = False` にすると英語のままになるので注意
- `form.errors` は `ErrorDict` で、**キーはフィールド名、値はその項目のエラーリスト**。件数を出したいときは `form.errors|length`（エラーのある項目数）か、`form.errors.values` を回して合計する
- `form.is_valid()` を呼ばないと `form.errors` は空のまま（検証が走らない）。`request.POST` を渡しただけでは検証されない
- `store` に `@require_POST` を付けると GET は 405 になる。付ける前に GET でアクセスすると「記事を保存しました」が返っていたので、明示的に制限した
- `{% csrf_token %}` を忘れると POST が 403 で弾かれる。curl で試すときは、`create/` を一度 GET して `csrfmiddlewaretoken` を取得し、Cookie と一緒に送る
- `CharField` の既定は `required=True`（空文字を弾く）。`required=False` にすると必須でなくなる
- `body` は `CharField` のままなので長さ制限がない。上限を設けるなら `max_length` を追加する
- `LANGUAGE_CODE = 'ja'` にすると `django.contrib.admin` の管理画面も日本語になる

#### 手を動かす課題：記事投稿フォームに forms.Form でバリデーションを入れ、エラー時に入力値を残す

**1. フォームクラスを作成（`articles/forms.py`）**

```python
from django import forms


class ArticleForm(forms.Form):
    """記事投稿フォーム。

    記事はまだ DB に保存していないので ModelForm ではなく forms.Form を使う。
    ここで定義したバリデーション（必須・最大文字数）は is_valid() で検証される。
    """

    title = forms.CharField(
        label="タイトル",
        max_length=100,
    )
    body = forms.CharField(
        label="本文",
        widget=forms.Textarea(attrs={"rows": 6}),
    )
```

**2. ロケール設定（`config/settings.py`）**

```python
# Internationalization
# https://docs.djangoproject.com/en/6.1/topics/i18n/

LANGUAGE_CODE = 'ja'

TIME_ZONE = 'Asia/Tokyo'

USE_I18N = True

USE_TZ = True
```

**3. ビューを更新（`articles/views.py`）**

```python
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
```

**4. 投稿フォーム（`articles/templates/articles/create.html`）**

```html
{% extends "layouts/base.html" %}

{% block title %}記事作成{% endblock %}

{% block content %}
  <h1>記事作成</h1>

  {% if form.errors %}
    <div class="alert-error">
      <p>{{ form.errors|length }} 件の項目にエラーがあります。</p>
      <ul>
        {% for field, errors in form.errors.items %}
          {% for error in errors %}
            <li>{{ error }}</li>
          {% endfor %}
        {% endfor %}
      </ul>
    </div>
  {% endif %}

  <form method="post" action="{% url "articles:store" %}">
    {% csrf_token %}

    <div class="field">
      <label for="{{ form.title.id_for_label }}">{{ form.title.label }}</label>
      {{ form.title }}
      {% for error in form.title.errors %}
        <p class="error-message">{{ error }}</p>
      {% endfor %}
    </div>

    <div class="field">
      <label for="{{ form.body.id_for_label }}">{{ form.body.label }}</label>
      {{ form.body }}
      {% for error in form.body.errors %}
        <p class="error-message">{{ error }}</p>
      {% endfor %}
    </div>

    <button type="submit">保存する</button>
  </form>

  <p><a href="{% url "articles:index" %}">一覧へ戻る</a></p>
{% endblock %}
```

**5. レイアウトにエラー表示用のスタイルを追記（`articles/templates/layouts/base.html` の `<style>` 内）**

```css
.field { margin-bottom: 16px; }
.field label { display: block; font-weight: bold; margin-bottom: 4px; }
.field input[type="text"], .field textarea { width: 100%; box-sizing: border-box; padding: 8px; border: 1px solid #ccc; border-radius: 4px; font: inherit; }
.error-message { color: #d32f2f; font-size: 0.9rem; margin: 4px 0 0; }
.alert-error { border: 1px solid #d32f2f; background: #fdecea; color: #d32f2f; border-radius: 8px; padding: 12px 16px; margin-bottom: 16px; }
.alert-error ul { margin: 8px 0 0; padding-left: 20px; }
```

**6. ブラウザで動作確認**

```bash
uv run python manage.py runserver
```

- `http://127.0.0.1:8000/articles/create/` → フォームが表示される
- 空のまま送信 → 422 で「このフィールドは必須です。」が2件
- タイトルに101文字入れて送信 → 「この値は 100 文字以下でなければなりません( 101 文字になっています)。」が表示され、入力した101文字と本文がフォームに残る
- タイトル100文字ちょうど → 「記事を保存しました」
- 正常な値 → 「記事を保存しました」

#### Django と他フレームワークの対応表（バリデーション）

| 項目 | Laravel | Rails | Django |
|------|---------|-------|--------|
| 検証の記述場所 | FormRequest の `rules()` | モデルの `validates` | フォームクラスのフィールド定義 |
| 必須 | `'required'` | `presence: true` | `CharField`（既定で `required=True`） |
| 最大文字数 | `'max:100'` | `length: { maximum: 100 }` | `CharField(max_length=100)` |
| 許可する属性の制限 | モデルの `$fillable` / `$guarded` | Strong Parameters（`permit`） | フォームに定義したフィールドのみ |
| 認可 | FormRequest の `authorize()` | Pundit / CanCanCan | `@login_required` などのデコレータ |
| 検証済みデータの取得 | `$request->validated()` | `article_params` | `form.cleaned_data` |
| 検証の呼び出し | アクション引数の型で自動 | `save` / `valid?` | `form.is_valid()` |
| 検証失敗時の応答 | 302 リダイレクト＋セッション | `render :new, status: :unprocessable_content` | `render(..., status=422)` |
| 入力値の復元 | `old('title')` を明示 | `form_with` が自動 | `{{ form.title }}` が自動 |
| エラーの参照 | `$errors->first('title')` | `@article.errors.full_messages_for(:title)` | `form.title.errors` |
| エラーの日本語化 | `lang/ja/validation.php` を自作 | `config/locales/ja.yml` を自作 | `LANGUAGE_CODE = 'ja'`（同梱の翻訳） |
| ロケール設定 | `APP_LOCALE=ja` | `config.i18n.default_locale = :ja` | `LANGUAGE_CODE = 'ja'` |

---

### 5. Eloquent基礎 — 2026-12-06 ✅ 完了

**やったこと**

- `articles` テーブル（Article モデル）を新規作成した。`title: CharField(100)`、`body: TextField`、`published_at: DateTimeField(null=True, blank=True)` に `db_index=True` を付けたマイグレーション `articles/migrations/0001_initial.py` を `makemigrations` で生成し、`migrate` で適用
- `articles/models.py` に `ArticleQuerySet.published()` を定義し、`Article.objects = ArticleQuerySet.as_manager()` で使えるようにした（`published_at` が null でなく、現在時刻以前のものだけを `filter` で抽出）
- `articles/forms.py` を `forms.Form` から `ModelForm` に書き換え、`Meta.fields = ['title', 'body', 'published_at']` でマスアサインメントの保護を行う。バリデーション（title 必須・最大100文字、body 必須）はモデルのフィールド定義から引き継ぎ、モジュール4のルールは壊さない
- `articles/views.py` を全面的に ORM ベースに書き換え。`create` / `update` / `destroy` は `ArticleForm`（`form.save()`）経由で動作させ、`edit` を新設
- `/articles/`（公開済みだけ）を `Article.objects.published().order_by('-published_at')` で取得。`/articles/all/`（管理用の全件一覧、公開状態バッジ付き）を追加。`articles/urls.py` で `/articles/all/` を `<int:pk>` のパターンより先に定義
- 一覧画面にコレクション操作の例（`map` でタイトルを配列化、`filter` で本文30文字以上の記事を抽出）を入れる。Django テンプレートでは map / filter が書きにくいため、ビュー側で内包表記でまとめてテンプレートに渡す
- テストを3グループ（CRUD / 公開スコープ / マスアサインメント）追加。テストで生成されたファイルはテスト DB（メモリ上）なのでファイルに残らない

**他フレームワークとの違いメモ**

- **ORM とアプリ構成**。Laravel は `php artisan make:model Article --factory`、Rails は `rails generate model Article` でモデルを作る。Django は `makemigrations` / `migrate` でマイグレーションを生成・適用する。Django のモデルは `models.Model` を継承し、アプリに `models.py` を置くだけ（`Article.objects` は Manager）
- **マスアサインメントの保護**。Laravel はモデルの `$fillable`（許可リスト）が `create()` / `update()` に効く。Rails はコントローラの `params.permit()`（Strong Parameters）。Django はフォーム（`ModelForm`）の `Meta.fields` で許可列を決める。**フォーム以外（`Article.objects.create(**kwargs)`）には保護が無い**ため、直接モデルに保存すると `id` などもそのまま代入されてしまう。これは「画面からの入力だけを守る」Django の設計（バリデーション・許可列はフォームに閉じる）
- **スコープ**。Rails は `scope :published, -> { ... }`、Laravel は `scopePublished()`、Django は `ArticleQuerySet.published()` + `as_manager()` で「呼び出したクエリにだけ効く」ローカルスコープを実現する。`Article.objects.all()` が自動で公開済みだけになることはない
- **コレクション操作**。Laravel は `$articles->map(...)` / `->filter(...)`、Rails は `@articles.map { ... }` / `select { ... }` をテンプレート側で直接書ける。Django テンプレートには map / filter 相当がないので、ビュー側で Python の内包表記（`[... for ...]`）を使って配列化・抽出してからテンプレートに渡す
- **日時の扱い**。Laravel / Rails は `datetime` キャストで自動的に Carbon / Time オブジェクトになる。Django は `published_at` がナイブ／アウェアな datetime で返る（`USE_TZ = True` なら DB は UTC、表示は Asia/Tokyo）。`datetime-local` 入力は `YYYY-MM-DDTHH:MM` 形式で、`DateTimeInput(format="%Y-%m-%dT%H:%M")` でパースする

**つまずいた点・注意点**

- **`published_at` を更新しないまま `form.save()` すると `None` に上書きされる**。ModelForm は「空の値」と「キーがない」を区別しないので、編集フォームで `published_at` を送らない場合は `form.cleaned_data` から `published_at` を削除するか、元の値を戻してから保存する（`views.py` で対応）
- **境界値の比較は `<=`**。`published_at` が現在時刻ちょうどの記事はスコープに含まれる（含めたい）。1秒後は除外される。テストでは `timezone.now()` を固定して確認
- **`Article.objects.create()` にはマスアサインメント保護が無い**。`Article.objects.create(id=9999, ...)` のように `id` を渡すとそのまま保存されてしまう。保護は `ModelForm`（画面経由）に閉じるので、Laravel / Rails の「モデル/コントローラ側でガード」とは置き場所が違う
- **テンプレートに map / filter が無い**。コレクション操作を一覧画面に入れたい場合はビュー側でリスト内包表記を使って配列化・抽出し、テンプレートでは `{% for %}` で回すだけにする
- **URL の順序**。`/articles/all/` は `<int:pk>` のパターンより先に書く。逆だと `all` が `pk` として解釈されようとして 404 になる（`int` に変換できないため）
- **`__pycache__` / `db.sqlite3` は `.gitignore` で追跡対象外**。`git status` に出ない

**手を動かす課題：Article モデルに CRUD と公開済みスコープを実装する**

**1. Article モデルとマイグレーションを新規作成**

```bash
uv run python manage.py makemigrations articles
uv run python manage.py migrate
```

`articles/migrations/0001_initial.py`

```python
# Generated by Django 6.1.4 on 2026-12-06 07:18

from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Article',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=100, verbose_name='タイトル')),
                ('body', models.TextField(verbose_name='本文')),
                ('published_at', models.DateTimeField(blank=True, db_index=True, null=True, verbose_name='公開日時')),
            ],
        ),
    ]
```

**2. `ArticleQuerySet.published()` と Manager を定義（`articles/models.py`）**

```python
from django.db import models
from django.utils import timezone


class ArticleQuerySet(models.QuerySet):
    def published(self):
        """公開済みの記事だけを取り出すスコープ。

        published_at が null（未公開）ではなく、現在時刻以前のものだけを対象にする。
        """
        return self.filter(
            published_at__isnull=False,
            published_at__lte=timezone.now(),
        )


class Article(models.Model):
    title = models.CharField("タイトル", max_length=100)
    body = models.TextField("本文")
    published_at = models.DateTimeField("公開日時", null=True, blank=True, db_index=True)

    objects = ArticleQuerySet.as_manager()

    def __str__(self):
        return self.title
```

**3. `ModelForm` に書き換えてマスアサインメント保護を入れる（`articles/forms.py`）**

```python
from django import forms

from .models import Article


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        # title / body / published_at だけを許可。Laravel の $fillable や Rails の
        # Strong Parameters と同じ「許可する属性の制限」。ただし Django はフォーム
        # 側で宣言するのが特徴。
        fields = ["title", "body", "published_at"]
        widgets = {
            "body": forms.Textarea(attrs={"rows": 6}),
            "published_at": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
        }
        labels = {
            "published_at": "公開日時（空欄なら未公開）",
        }
```

**4. ビューを ORM ベースに書き換え、edit / all / create / update / destroy を実装（`articles/views.py`）**

```python
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ArticleForm
from .models import Article


def index(request):
    articles = Article.objects.published().order_by("-published_at")
    titles = [article.title for article in articles]
    long_bodies = [article for article in articles if len(article.body) >= 30]
    return render(request, "articles/index.html", {
        "articles": articles, "titles": titles, "long_bodies": long_bodies,
    })


def all_articles(request):
    articles = Article.objects.order_by("-published_at")
    return render(request, "articles/all.html", {"articles": articles})


def create(request):
    form = ArticleForm()
    return render(request, "articles/create.html", {"form": form})


@require_POST
def store(request):
    form = ArticleForm(request.POST)
    if not form.is_valid():
        return render(request, "articles/create.html", {"form": form}, status=422)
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
    form = ArticleForm(request.POST, instance=article)
    if not form.is_valid():
        return render(request, "articles/edit.html", {"article": article, "form": form}, status=422)
    if "published_at" not in request.POST:
        form.instance.published_at = article.published_at
    form.save()
    return redirect("articles:show", pk=article.pk)


@require_POST
def destroy(request, pk):
    article = get_object_or_404(Article, pk=pk)
    article.delete()
    return redirect("articles:index")
```

**5. ルートを追加（`articles/urls.py`）**

`/articles/all/` を `<int:pk>` より先に定義する。

```python
from django.urls import path
from . import views

app_name = "articles"

urlpatterns = [
    path("", views.index, name="index"),
    path("all/", views.all_articles, name="all"),
    path("create/", views.create, name="create"),
    path("store/", views.store, name="store"),
    path("<int:pk>/", views.show, name="show"),
    path("<int:pk>/edit/", views.edit, name="edit"),
    path("<int:pk>/update/", views.update, name="update"),
    path("<int:pk>/destroy/", views.destroy, name="destroy"),
]
```

**6. テンプレートを作成・更新**

- `articles/templates/articles/index.html`：`Article.objects.published()` の一覧とコレクション操作の例（map / filter）
- `articles/templates/articles/all.html`：管理用全件一覧＋公開状態バッジ
- `articles/templates/articles/create.html` / `edit.html`：`_form_fields.html` を共通化
- `articles/templates/articles/show.html`：削除フォーム（確認ダイアログ付き POST）
- `articles/templates/layouts/base.html`：バッジとテーブルのスタイルを追記

**7. テストを追加（`articles/tests.py`）**

- CRUD：作成・更新・削除、バリデーション（必須・最大100文字）
- 公開スコープ：過去（表示）/ 未来（非表示）/ null（非表示）/ 現在時刻ちょうど（表示）/ 1秒後（非表示）
- マスアサインメント：`id` や関係ないキーを混ぜても保存されない、`Article.objects.create()` には保護がない

**8. 動作確認**

```bash
uv run python manage.py runserver
uv run python manage.py test
```

- `http://127.0.0.1:8000/articles/` → 公開済みのみ
- `http://127.0.0.1:8000/articles/all/` → 全件＋バッジ
- 作成 → 一覧に表示 / 更新 → 反映 / 削除 → 消える
- 許可していない項目（`id` など）を混ぜても保存されない

**9. 開発サーバーを停止し、`db.sqlite3` の変更は元に戻す**（`.gitignore` で追跡対象外なので `git status` に出ないことを確認）

