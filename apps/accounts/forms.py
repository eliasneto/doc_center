from django import forms
from django.contrib.auth.forms import AuthenticationForm


_INPUT_CLASS = (
    "w-full p-4 bg-gray-50 border border-gray-100 rounded-2xl "
    "outline-none font-medium text-gray-800 login-input"
)


class DocControlAuthenticationForm(AuthenticationForm):
    username = forms.CharField(
        label="Usuario",
        widget=forms.TextInput(
            attrs={
                "autocomplete": "username",
                "placeholder": "ex: usuario",
                "class": _INPUT_CLASS,
            }
        ),
    )
    password = forms.CharField(
        label="Senha de acesso",
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                "autocomplete": "current-password",
                "placeholder": "Digite sua senha",
                "class": _INPUT_CLASS,
            }
        ),
    )
