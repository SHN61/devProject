import requests

from django.shortcuts import render, get_object_or_404
from .models import Post


def timeline(request):
    query = request.GET.get("q", "").strip()

    if query:
        posts = Post.objects.filter(
            content__icontains=query
        ).order_by("-created_at")
    else:
        posts = Post.objects.all().order_by("-created_at")

    context = {
        "posts": posts,
        "query": query,
    }

    return render(request, "timeline.html", context)


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    return render(request, "post_detail.html", {"post": post})


def api_home(request):
    context = {}
    service = request.GET.get("service")

    try:
        # API 1：查询金泽天气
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

        # API 2：显示随机狗狗图片
        elif service == "dog":
            response = requests.get(
                "https://dog.ceo/api/breeds/image/random",
                timeout=10,
            )
            response.raise_for_status()
            context["dog_image"] = response.json()["message"]

        # API 3：查询宝可梦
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
        context["error"] = (
            "APIに接続できませんでした。時間をおいて、もう一度試してください。"
        )
    except (KeyError, ValueError):
        context["error"] = (
            "データを読み込めませんでした。入力内容を確認してください。"
        )

    return render(request, "api_home.html", context)