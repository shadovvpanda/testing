from django.urls import path
from . import views

app_name = "forum"
urlpatterns = [
    path("", views.topic_list, name="topic_list"),
    path("topic/new/", views.topic_create, name="topic_create"),
    path("topic/<slug:slug>/edit/", views.topic_edit, name="topic_edit"),
    path("<slug:slug>/", views.thread_list, name="thread_list"),
    path("<slug:slug>/new/", views.thread_create, name="thread_create"),
    path("<slug:slug>/<int:thread_pk>/", views.thread_detail, name="thread_detail"),
    path("<slug:slug>/<int:thread_pk>/reply/", views.reply_create, name="reply_create"),
    path("<slug:slug>/<int:thread_pk>/edit/", views.thread_edit, name="thread_edit"),
    path("<slug:slug>/<int:thread_pk>/delete/", views.thread_delete, name="thread_delete"),
]
