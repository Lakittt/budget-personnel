from django import forms
from .models import Categorie, Transaction, TransactionRecurrente
from accounts.models import CompteBancaire

class CategorieForm(forms.ModelForm):
    class Meta:
        model = Categorie
        fields = ['nom', 'parent', 'mot_cle']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'parent': forms.Select(attrs={'class': 'form-select'}),
            'mot_cle': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['parent'].queryset = Categorie.objects.filter(utilisateur=user)

class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ['compte', 'date', 'description', 'montant', 'type', 'categorie']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['compte'].queryset = CompteBancaire.objects.filter(user=user)
            self.fields['categorie'].queryset = Categorie.objects.filter(utilisateur=user)

class TransactionRecurrenteForm(forms.ModelForm):
    class Meta:
        model = TransactionRecurrente
        fields = ['compte', 'categorie', 'montant', 'date_debut', 'date_fin', 'frequence', 'description', 'type', 'active']
        widgets = {
            'date_debut': forms.DateInput(attrs={'type': 'date'}),
            'date_fin': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['compte'].queryset = CompteBancaire.objects.filter(user=user)
            self.fields['categorie'].queryset = Categorie.objects.filter(utilisateur=user)

# ----- Nouveaux formulaires pour le split -----
class SplitLineForm(forms.Form):
    categorie = forms.ModelChoiceField(queryset=Categorie.objects.none(), required=False, label="Catégorie")
    montant = forms.DecimalField(max_digits=12, decimal_places=2, min_value=0, label="Montant")

class TransactionSplitForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ['compte', 'date', 'description', 'montant', 'type']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['compte'].queryset = CompteBancaire.objects.filter(user=user)