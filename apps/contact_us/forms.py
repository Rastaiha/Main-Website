from django import forms

from .models import UserFeedback


class ContactUsForm(forms.ModelForm):
    class Meta:
        model = UserFeedback
        fields = ["name", "type", "email", "text"]
        labels = {
            "name": "نام و نام خانوادگی",
            "type": "نقش شما",
            "email": "ایمیل",
            "text": "پیام شما (تا ۲۰۰ نویسه)",
        }
        widgets = {
            "text": forms.Textarea(attrs={"rows": 5}),
            "email": forms.EmailInput(attrs={"dir": "ltr"}),
        }
