from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Article


class ArticleCrudTest(TestCase):
    """作成・更新・削除のテスト。"""

    def test_creating_an_article_stores_it_and_shows_it_in_the_published_list(self):
        response = self.client.post(
            reverse("articles:store"),
            {
                "title": "ORM基礎",
                "body": "マスアサインメントで保存する",
                "published_at": (timezone.now() - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M"),
            },
        )

        article = Article.objects.order_by("pk").last()
        self.assertRedirects(response, reverse("articles:show", args=[article.pk]))
        self.assertEqual("ORM基礎", article.title)
        self.assertEqual("ORM基礎", Article.objects.get(pk=article.pk).title)

        response = self.client.get(reverse("articles:index"))
        self.assertEqual(200, response.status_code)
        self.assertContains(response, "ORM基礎")

    def test_updating_an_article_reflects_the_change_in_the_list(self):
        article = Article.objects.create(
            title="古いタイトル",
            body="本文",
            published_at=timezone.now() - timedelta(hours=1),
        )

        response = self.client.post(
            reverse("articles:update", args=[article.pk]),
            {
                "title": "新しいタイトル",
                "body": "更新された本文",
            },
        )

        self.assertRedirects(response, reverse("articles:show", args=[article.pk]))
        article.refresh_from_db()
        self.assertEqual("新しいタイトル", article.title)
        self.assertEqual("更新された本文", article.body)

        response = self.client.get(reverse("articles:index"))
        self.assertEqual(200, response.status_code)
        self.assertContains(response, "新しいタイトル")
        self.assertNotContains(response, "古いタイトル")

    def test_deleting_an_article_removes_it_from_the_list(self):
        article = Article.objects.create(
            title="消す記事",
            body="本文",
            published_at=timezone.now() - timedelta(hours=1),
        )

        response = self.client.post(reverse("articles:destroy", args=[article.pk]))

        self.assertRedirects(response, reverse("articles:index"))
        self.assertFalse(Article.objects.filter(pk=article.pk).exists())

        response = self.client.get(reverse("articles:index"))
        self.assertEqual(200, response.status_code)
        self.assertNotContains(response, "消す記事")

    def test_creating_an_article_requires_a_title_and_a_body(self):
        count_before = Article.objects.count()

        response = self.client.post(reverse("articles:store"), {})

        self.assertEqual(422, response.status_code)
        self.assertEqual(count_before, Article.objects.count())
        self.assertTrue(response.context["form"].errors)

    def test_creating_an_article_rejects_a_title_longer_than_100_characters(self):
        count_before = Article.objects.count()

        response = self.client.post(
            reverse("articles:store"),
            {"title": "あ" * 101, "body": "本文"},
        )

        self.assertEqual(422, response.status_code)
        self.assertEqual(count_before, Article.objects.count())

    def test_updating_an_article_with_invalid_attributes_re_renders_the_edit_form(self):
        article = Article.objects.create(
            title="元のタイトル",
            body="本文",
            published_at=timezone.now() - timedelta(hours=1),
        )

        response = self.client.post(
            reverse("articles:update", args=[article.pk]),
            {"title": "", "body": "本文"},
        )

        self.assertEqual(422, response.status_code)
        article.refresh_from_db()
        self.assertEqual("元のタイトル", article.title)

    def test_edit_page_shows_the_current_values(self):
        article = Article.objects.create(title="元のタイトル", body="元の本文")

        response = self.client.get(reverse("articles:edit", args=[article.pk]))

        self.assertEqual(200, response.status_code)
        self.assertContains(response, "元のタイトル")
        self.assertContains(response, "元の本文")

    def test_store_rejects_get_request(self):
        response = self.client.get(reverse("articles:store"))
        self.assertEqual(405, response.status_code)

    def test_destroy_rejects_get_request(self):
        article = Article.objects.create(title="消す記事", body="本文")

        response = self.client.get(reverse("articles:destroy", args=[article.pk]))

        self.assertEqual(405, response.status_code)
        self.assertTrue(Article.objects.filter(pk=article.pk).exists())


class ArticlePublishedScopeTest(TestCase):
    """公開スコープのテスト。"""

    def test_published_scope_includes_articles_published_in_the_past(self):
        article = Article.objects.create(
            title="公開済みの記事",
            body="本文",
            published_at=timezone.now() - timedelta(days=1),
        )

        self.assertIn(article, Article.objects.published())

    def test_published_scope_excludes_articles_scheduled_for_the_future(self):
        Article.objects.create(
            title="公開予定の記事",
            body="本文",
            published_at=timezone.now() + timedelta(days=1),
        )

        self.assertEqual(0, Article.objects.published().count())

    def test_published_scope_excludes_articles_without_a_published_at(self):
        Article.objects.create(title="未公開の記事", body="本文", published_at=None)

        self.assertEqual(0, Article.objects.published().count())

    def test_published_scope_orders_by_published_at_descending(self):
        Article.objects.create(
            title="古い公開",
            body="本文",
            published_at=timezone.now() - timedelta(days=3),
        )
        Article.objects.create(
            title="新しい公開",
            body="本文",
            published_at=timezone.now() - timedelta(hours=1),
        )

        titles = list(
            Article.objects.published().order_by("-published_at").values_list("title", flat=True)
        )

        self.assertEqual(["新しい公開", "古い公開"], titles)

    def test_published_scope_includes_an_article_published_at_the_current_time(self):
        now = timezone.now()
        article = Article.objects.create(title="ちょうど現在時刻", body="本文", published_at=now)

        # published_at が「現在時刻ちょうど」のときはスコープに含まれる（<= で比較する）
        self.assertIn(article, Article.objects.published())

    def test_published_scope_excludes_an_article_published_one_second_in_the_future(self):
        now = timezone.now()
        Article.objects.create(
            title="1秒後の公開",
            body="本文",
            published_at=now + timedelta(seconds=1),
        )

        self.assertEqual(0, Article.objects.published().count())

    def test_published_list_shows_only_published_articles(self):
        Article.objects.create(
            title="公開済みの記事",
            body="本文",
            published_at=timezone.now() - timedelta(days=1),
        )
        Article.objects.create(
            title="公開予定の記事",
            body="本文",
            published_at=timezone.now() + timedelta(days=1),
        )
        Article.objects.create(title="未公開の記事", body="本文", published_at=None)

        response = self.client.get(reverse("articles:index"))

        self.assertEqual(200, response.status_code)
        self.assertContains(response, "公開済みの記事")
        self.assertNotContains(response, "公開予定の記事")
        self.assertNotContains(response, "未公開の記事")

    def test_admin_list_shows_every_article_with_a_status_badge(self):
        Article.objects.create(
            title="公開済みの記事",
            body="本文",
            published_at=timezone.now() - timedelta(days=1),
        )
        Article.objects.create(
            title="公開予定の記事",
            body="本文",
            published_at=timezone.now() + timedelta(days=1),
        )
        Article.objects.create(title="未公開の記事", body="本文", published_at=None)

        response = self.client.get(reverse("articles:all"))

        self.assertEqual(200, response.status_code)
        self.assertContains(response, "公開済みの記事")
        self.assertContains(response, "公開予定の記事")
        self.assertContains(response, "未公開の記事")
        self.assertContains(response, "公開済み")
        self.assertContains(response, "公開予定")
        self.assertContains(response, "未公開")


class ArticleMassAssignmentTest(TestCase):
    """マスアサインメントのテスト。

    ModelForm の Meta.fields には title / body / published_at しか無いので、
    それ以外の属性はリクエストに混ざっていても保存されない。
    """

    def test_creating_an_article_ignores_attributes_that_are_not_permitted(self):
        response = self.client.post(
            reverse("articles:store"),
            {
                "title": "マスアサインメント",
                "body": "本文",
                "id": "9999",
                "created_at": "2000-01-01 00:00:00",
            },
        )

        article = Article.objects.order_by("pk").last()
        self.assertRedirects(response, reverse("articles:show", args=[article.pk]))
        # id は Meta.fields に無いので自動採番の値になる。
        # created_at は Article には存在しないカラムなので無視される。
        self.assertNotEqual(9999, article.pk)
        self.assertEqual("マスアサインメント", article.title)
        self.assertIsNone(article.published_at)

    def test_creating_an_article_stores_the_permitted_published_at(self):
        """Meta.fields に載っている published_at は保存される。"""
        self.client.post(
            reverse("articles:store"),
            {
                "title": "公開日時の記事",
                "body": "本文",
                "published_at": "2020-06-06T13:30",
            },
        )

        article = Article.objects.order_by("pk").last()
        self.assertIsNotNone(article.published_at)
        self.assertEqual(2020, article.published_at.year)

    def test_updating_an_article_ignores_attributes_that_are_not_permitted(self):
        article = Article.objects.create(title="元のタイトル", body="本文")

        self.client.post(
            reverse("articles:update", args=[article.pk]),
            {
                "title": "新しいタイトル",
                "body": "更新された本文",
                "id": "9999",
            },
        )

        article.refresh_from_db()
        self.assertNotEqual(9999, article.pk)
        self.assertEqual("新しいタイトル", article.title)

    def test_creating_an_article_does_not_store_a_permitted_but_unlisted_column(self):
        self.client.post(
            reverse("articles:store"),
            {"title": "外部キー付き", "body": "本文", "id": "9999"},
        )

        self.assertFalse(Article.objects.filter(pk=9999).exists())

    def test_create_manager_has_no_mass_assignment_guard(self):
        """Article.objects.create() には保護が無い。

        ModelForm の Meta.fields はフォーム経由の保存しか守らない。
        Article.objects.create(id=9999, ...) のように直接渡すと、そのまま保存される。
        Laravel の $fillable はモデル側にあるので create() にも効くが、
        Django では保護はフォーム（画面）に閉じる。
        """
        article = Article.objects.create(id=9999, title="直接保存", body="本文")

        self.assertEqual(9999, article.pk)
        self.assertTrue(Article.objects.filter(pk=9999).exists())

    def test_form_meta_fields_limits_the_permitted_attributes(self):
        from .forms import ArticleForm

        self.assertEqual(["title", "body", "published_at"], list(ArticleForm.Meta.fields))
