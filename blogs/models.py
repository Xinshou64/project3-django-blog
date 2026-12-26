from django.conf import settings
from django.db import models


class BlogPost(models.Model):
    title = models.CharField("标题", max_length=160)
    text = models.TextField("正文")
    date_added = models.DateTimeField("发布时间", auto_now_add=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="作者", on_delete=models.CASCADE
    )

    class Meta:
        ordering = ["-date_added", "-pk"]
        verbose_name = verbose_name_plural = "博文"

    def __str__(self):
        return self.title

    @property
    def excerpt(self):
        return self.text.partition("\n")[0].strip()

    @property
    def cover(self):
        """按标题选用本地插画，无需上传图片。"""
        if any(word in self.title.lower() for word in ("python", "django", "代码", "编程")):
            return "desk"
        if any(word in self.title for word in ("海", "湾", "日落", "夕阳")):
            return "sunset"
        return "hills"
