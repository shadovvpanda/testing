from django.urls import path
from . import views

app_name = "meetings"
urlpatterns = [
    path("", views.meeting_list, name="list"),
    path("<int:pk>/", views.meeting_detail, name="detail"),
    path("new/", views.meeting_create, name="create"),
    path("<int:pk>/edit/", views.meeting_edit, name="edit"),
    path("<int:pk>/delete/", views.meeting_delete, name="delete"),
    path("<int:meeting_pk>/notes/upload/", views.note_upload, name="note_upload"),
    path("<int:meeting_pk>/notes/<int:note_pk>/download/", views.note_download, name="note_download"),
]
