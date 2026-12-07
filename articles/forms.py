from django import forms

from .models import Article


class ArticleForm(forms.ModelForm):
    """記事投稿フォーム。

    モジュール5以降は Module4 の forms.Form から ModelForm に置き換えた。
    ModelForm はモデルのバリデーション（max_length など）をそのまま引き継ぎ、
    Meta.fields に列挙したフィールドだけが許可される。

    マスアサインメントの保護は ModelForm の Meta.fields で行う。
    Laravel の $fillable（モデル側で許可する属性を宣言）、Rails の
    Strong Parameters（コントローラ側で permit する属性を宣言）と同じ役割だが、
    Django はフォーム側で宣言するのが特徴。
    """

    class Meta:
        model = Article
        # ここに無い属性（id や created_at など）はリクエストに混ざっていても
        # フォームの cleaned_data に載らないので、モデルには代入されない。
        fields = [
            "title",
            "body",
            "published_at",
        ]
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
