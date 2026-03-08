from django.urls import path
from . import views

app_name = "documents"
urlpatterns = [
    path("", views.document_list, name="list"),
    path("<int:pk>/", views.document_detail, name="detail"),
    path("<int:pk>/download/", views.document_download, name="download"),
    path("upload/", views.document_upload, name="upload"),
    path("<int:pk>/edit/", views.document_edit, name="edit"),
    path("<int:pk>/access/", views.document_access, name="access"),
    path("<int:pk>/delete/", views.document_delete, name="delete"),
]
