from django.urls import path
from . import views

urlpatterns = [
    path("", views.timeline, name="timeline"),
    path("create/", views.post_create, name="post_create"),
    path("signup/", views.SignUpView.as_view(), name="signup"),
    path("post/<int:pk>/", views.post_detail, name="post_detail"),
    path("post/<int:pk>/like/", views.like_post, name="like_post"),
    path("api-home/", views.api_home, name="api_home"),
]