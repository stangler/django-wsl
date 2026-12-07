from django.db import models
from django.utils import timezone


class ArticleQuerySet(models.QuerySet):
    def published(self):
        """公開済みの記事だけを取り出すスコープ。

        published_at が null（未公開）ではなく、現在時刻以前のものだけを対象にする。
        スコープは呼び出したクエリにだけ効く（例: Article.objects.published().order_by("-published_at")）ため、
        管理画面などで全件を取りたいときはスコープを使わずにクエリを書く。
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

    @property
    def status(self):
        """公開状態を "draft" / "scheduled" / "published" で返す。"""
        if self.published_at is None:
            return "draft"
        if self.published_at > timezone.now():
            return "scheduled"
        return "published"

    @property
    def status_label(self):
        """公開状態を日本語ラベルで返す（テンプレートのバッジ表示用）。"""
        return {
            "draft": "未公開",
            "scheduled": "公開予定",
            "published": "公開済み",
        }[self.status]

    def __str__(self):
        return self.title
