from django.db import models
from django.contrib.auth.models import User

class Post(models.Model):
    title = models.CharField(max_length=100)
    content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    # =========新增点赞多对多字段=========
    likes = models.ManyToManyField(
        User,
        related_name='liked_posts',
        blank=True
    )

class Comment(models.Model):
    # =========新增评论模型（一对多）=========
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='sns_posts'
    )
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
