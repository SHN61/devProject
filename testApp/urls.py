from django.urls import path
from . import views

urlpatterns = [
    path("", views.timeline, name="timeline"),
    path("post/<int:pk>/", views.post_detail, name="post_detail"),
    path("api-home/", views.api_home, name="api_home"),
]