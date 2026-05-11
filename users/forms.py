from django import forms
from django.contrib.auth.models import User
from .models import Profile

class UserRegisterForm(forms.ModelForm):
    """Formulaire d'inscription avec confirmation du mot de passe."""
    password = forms.CharField(widget=forms.PasswordInput, label="Mot de passe")
    confirm_password = forms.CharField(widget=forms.PasswordInput, label="Confirmer le mot de passe")

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password != confirm_password:
            raise forms.ValidationError("Les mots de passe ne correspondent pas.")
        return cleaned_data

class ProfileUpdateForm(forms.ModelForm):
    """Formulaire pour mettre à jour les préférences du profil."""
    class Meta:
        model = Profile
        fields = ['devise', 'langue', 'notifications', 'theme']

class LoginForm(forms.Form):
    """Formulaire de connexion simple."""
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)
