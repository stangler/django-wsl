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
