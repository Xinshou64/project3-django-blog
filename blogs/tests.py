from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import BlogPost


class BlogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.author = user.objects.create_user("author", password="test-only-pass")
        cls.reader = user.objects.create_user("reader")
        cls.first = BlogPost.objects.create(title="海边", text="看日落", owner=cls.author)
        cls.second = BlogPost.objects.create(title="学习", text="Django", owner=cls.reader)
        cls.new = reverse("blogs:new_post")
        cls.detail = reverse("blogs:detail", args=[cls.first.pk])
        cls.edit = reverse("blogs:edit_post", args=[cls.first.pk])

    def test_public_home_and_detail(self):
        page = self.client.get("/")
        self.assertEqual(list(page.context["posts"]), [self.second, self.first])
        self.assertContains(page, "<time", count=2)
        self.assertContains(self.client.get(self.detail), "看日落")
        self.assertEqual(self.client.get("/posts/999/").status_code, 404)

    def test_guest_cannot_write(self):
        for path in (self.new, self.edit):
            for response in (
                self.client.get(path),
                self.client.post(path, {"title": "修改", "text": "正文"}),
            ):
                self.assertRedirects(response, f"/accounts/login/?next={path}")
        self.assertEqual(BlogPost.objects.count(), 2)
        self.first.refresh_from_db()
        self.assertEqual(self.first.title, "海边")

    def test_login_publish_and_logout(self):
        self.client.post("/accounts/login/", {"username": "author", "password": "test-only-pass"})
        self.assertFalse(self.client.get(self.new).context["form"].is_bound)
        data = {"title": "海边", "text": "新的一篇", "owner": self.reader.pk}
        response = self.client.post(self.new, data)
        post = BlogPost.objects.get(text="新的一篇")
        self.assertRedirects(response, reverse("blogs:detail", args=[post.pk]))
        self.assertEqual(post.owner, self.author)
        self.assertEqual(BlogPost.objects.count(), 3)
        self.client.post("/accounts/logout/")
        self.assertContains(self.client.get("/"), "新的一篇")
        self.assertEqual(self.client.get(self.new).status_code, 302)

    def test_edit_updates_same_row(self):
        self.client.force_login(self.author)
        self.assertContains(self.client.get(self.edit), "看日落")
        old_date = self.first.date_added
        data = {"title": "新标题", "text": "新内容", "owner": self.reader.pk}
        self.assertRedirects(self.client.post(self.edit, data), self.detail)
        self.first.refresh_from_db()
        self.assertEqual(self.first.title, "新标题")
        self.assertEqual(self.first.owner, self.author)
        self.assertEqual(self.first.date_added, old_date)
        self.assertEqual(BlogPost.objects.count(), 2)
        self.assertContains(self.client.get("/"), "新标题")
        self.assertContains(self.client.get(self.detail), "新内容")

    def test_non_owner_get_and_post_are_forbidden(self):
        self.client.force_login(self.reader)
        self.assertNotContains(self.client.get(self.detail), self.edit)
        self.assertEqual(self.client.get(self.edit).status_code, 403)
        response = self.client.post(self.edit, {"title": "别人的修改", "text": "覆盖"})
        self.assertContains(response, "无权编辑", status_code=403)
        self.first.refresh_from_db()
        self.assertEqual(self.first.title, "海边")
        self.assertEqual(self.first.text, "看日落")

    def test_invalid_form_keeps_original(self):
        self.client.force_login(self.author)
        for path in (self.new, self.edit):
            result = self.client.post(path, {"title": " ", "text": "未保存的内容"})
            self.assertIn("title", result.context["form"].errors)
            self.assertContains(result, "未保存的内容")
        self.first.refresh_from_db()
        self.assertEqual(self.first.text, "看日落")
        self.assertEqual(BlogPost.objects.count(), 2)

    def test_archive_search(self):
        response = self.client.get("/archive/", {"q": "django"})
        self.assertEqual(list(response.context["posts"]), [self.second])
        self.assertContains(self.client.get("/archive/", {"q": "山顶"}), "没有匹配")

    def test_post_html_is_escaped(self):
        self.first.text = "<b>普通文本</b>"
        self.first.save()
        self.assertContains(self.client.get(self.detail), "&lt;b&gt;普通文本&lt;/b&gt;")
