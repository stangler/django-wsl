from django.contrib import admin

from .models import Article


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ["id", "title", "published_at", "status_label"]
    list_filter = ["published_at"]
    search_fields = ["title", "body"]
