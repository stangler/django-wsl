from django.urls import path
from . import views

app_name = "articles"

urlpatterns = [
    path("", views.index, name="index"),
    # "all" は <int:pk> より先に定義する。
    # 逆の順だと "all" を pk として解釈しようとして 404 になる（int に変換できない）。
    path("all/", views.all_articles, name="all"),
    path("create/", views.create, name="create"),
    path("store/", views.store, name="store"),
    path("<int:pk>/", views.show, name="show"),
    path("<int:pk>/edit/", views.edit, name="edit"),
    path("<int:pk>/update/", views.update, name="update"),
    path("<int:pk>/destroy/", views.destroy, name="destroy"),
]
