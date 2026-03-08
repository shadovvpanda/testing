from django.urls import path
from . import views

app_name = "core"
urlpatterns = [
    path("", views.home, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("poll-carousel/", views.poll_carousel, name="poll_carousel"),
    path("gallery/", views.gallery_list, name="gallery_list"),
]
