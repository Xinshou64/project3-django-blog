from django import forms
from .models import BlogPost


class PostForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = ["title", "text"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "给文章取个标题", "autofocus": True}),
            "text": forms.Textarea(attrs={"placeholder": "从这里开始写…", "rows": 12}),
        }
