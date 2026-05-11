from django import forms
from .models import CompteBancaire

class CompteBancaireForm(forms.ModelForm):
    """Formulaire pour ajouter un compte bancaire."""
    class Meta:
        model = CompteBancaire
        fields = ['nom', 'solde', 'devise', 'type_compte']

class ImportCSVForm(forms.Form):
    """Formulaire pour l'import de relevé bancaire."""
    compte = forms.ModelChoiceField(queryset=None, label="Choisir le compte")
    fichier_csv = forms.FileField(label="Fichier CSV")

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['compte'].queryset = CompteBancaire.objects.filter(user=user)
