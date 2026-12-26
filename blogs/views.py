from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PostForm
from .models import BlogPost


def home(request):
    posts = BlogPost.objects.select_related("owner").all()
    return render(request, "blogs/home.html", {"posts": posts})


def archive(request):
    query = request.GET.get("q", "").strip()
    posts = BlogPost.objects.select_related("owner").all()
    if query:
        posts = posts.filter(Q(title__icontains=query) | Q(text__icontains=query))
    return render(request, "blogs/archive.html", {"posts": posts, "query": query})


def about(request):
    return render(request, "blogs/about.html")


def detail(request, pk):
    post = get_object_or_404(BlogPost, pk=pk)
    return render(request, "blogs/detail.html", {"post": post})


@login_required
def new_post(request):
    form = PostForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        # 作者取自当前会话，不能由浏览器指定。
        post = form.save(commit=False)
        post.owner = request.user
        post.save()
        return redirect("blogs:detail", pk=post.pk)
    return render(request, "blogs/new_post.html", {"form": form})


@login_required
def edit_post(request, pk):
    post = get_object_or_404(BlogPost, pk=pk)
    # 展示编辑页和保存表单之前都要检查作者。
    if post.owner != request.user:
        raise PermissionDenied

    if request.method == "POST":
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect("blogs:detail", pk=post.pk)
    else:
        form = PostForm(instance=post)
    return render(request, "blogs/edit_post.html", {"form": form, "post": post})
