from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
import re

User  = get_user_model()

class CustomSignupForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if "@" not in email:
            raise forms.ValidationError("Email must contain @")
        return email

    def clean_password1(self):
        password = self.cleaned_data.get("password1")

        if len(password) < 8:
            raise forms.ValidationError("Password must be at least 8 characters long.")
        if not password[0].isupper():
            raise forms.ValidationError("Password must start with a capital letter.")
        if not re.search(r"[A-Za-z]", password) or not re.search(r"[0-9]", password):
            raise forms.ValidationError("Password must include both letters and numbers.")

        return password
