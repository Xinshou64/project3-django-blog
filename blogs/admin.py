from django.contrib import admin
from .models import BlogPost


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "date_added")
    search_fields = ("title", "text")
    # 后台只用于管理员准备数据。已有文章同样受作者权限限制。
    def has_change_permission(self, request, obj=None):
        allowed = super().has_change_permission(request, obj)
        return allowed and (obj is None or obj.owner_id == request.user.pk)

    def get_readonly_fields(self, request, obj=None):
        return ("owner",) if obj else ()
