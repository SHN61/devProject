import requests

from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import CreateView
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy

from .models import Post
from .forms import PostForm, CommentForm


class SignUpView(CreateView):
    form_class = UserCreationForm
    success_url = reverse_lazy("login")
    template_name = "signup.html"


def timeline(request):
    # 从 URL 查询参数取得 q，并去掉首尾空格
    query = request.GET.get("q", "").strip()

    if query:
        # 有关键词：筛选 content 中包含该字符串的帖子（不区分大小写）
        posts = Post.objects.filter(
            content__icontains=query
        ).order_by("-id")
    else:
        # 没有关键词：显示全部帖子
        posts = Post.objects.all().order_by("-id")

    return render(
        request,
        "timeline.html",
        {"posts": posts, "query": query},
    )


@login_required
def post_create(request):
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect("timeline")
    else:
        form = PostForm()

    return render(request, "post_form.html", {"form": form})


# 评论和点赞
def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)

    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()

        return redirect("post_detail", pk=pk)
    else:
        form = CommentForm()

    return render(
        request,
        "post_detail.html",
        {"post": post, "form": form},
    )


@login_required
def like_post(request, pk):
    post = get_object_or_404(Post, pk=pk)

    if request.user in post.likes.all():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)

    return redirect("post_detail", pk=pk)


def api_home(request):
    context = {}
    service = request.GET.get("service")

    try:
        # API 1：金泽天气
        if service == "weather":
            response = requests.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": 36.59,
                    "longitude": 136.60,
                    "current": "temperature_2m,wind_speed_10m",
                    "timezone": "Asia/Tokyo",
                },
                timeout=10,
            )
            response.raise_for_status()
            current = response.json()["current"]

            context["weather"] = {
                "temperature": current["temperature_2m"],
                "wind_speed": current["wind_speed_10m"],
            }

        # API 2：随机狗狗图片
        elif service == "dog":
            response = requests.get(
                "https://dog.ceo/api/breeds/image/random",
                timeout=10,
            )
            response.raise_for_status()
            context["dog_image"] = response.json()["message"]

        # API 3：宝可梦查询
        elif service == "pokemon":
            name = request.GET.get("pokemon", "pikachu").strip().lower()

            if not name:
                name = "pikachu"

            response = requests.get(
                f"https://pokeapi.co/api/v2/pokemon/{name}/",
                timeout=10,
            )
            response.raise_for_status()
            data = response.json()

            context["pokemon"] = {
                "name": data["name"],
                "height": data["height"],
                "weight": data["weight"],
                "image": data["sprites"]["front_default"],
            }

    except requests.RequestException:
        context["error"] = "APIへの接続に失敗しました。"
    except (KeyError, ValueError):
        context["error"] = "データを読み込めませんでした。"

    return render(request, "api_home.html", context)
