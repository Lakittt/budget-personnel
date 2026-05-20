from django.db import models
from django.contrib.auth.models import User

class CompteBancaire(models.Model):
   
    TYPE_CHOICES = [
        ('COURANT', 'Compte Courant'),
        ('EPARGNE', 'Compte Épargne'),
    ]
    
    DEVISE_CHOICES = [
        ('EUR', 'Euro (€)'),
        ('MAD', 'Dirham Marocain (DH)'),
        ('USD', 'Dollar ($)'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comptes')
    nom = models.CharField(max_length=100)
    solde = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    devise = models.CharField(max_length=3, choices=DEVISE_CHOICES, default='MAD')
    type_compte = models.CharField(max_length=10, choices=TYPE_CHOICES, default='COURANT')

    def __str__(self):
        return f"{self.nom} ({self.user.username})"

class Transaction(models.Model):
    
    TYPE_TRANS = [
        ('DEBIT', 'Débit (-)'),
        ('CREDIT', 'Crédit (+)'),
    ]

    compte = models.ForeignKey(CompteBancaire, on_delete=models.CASCADE, related_name='transactions')
    date = models.DateField()
    libelle = models.CharField(max_length=255)
    montant = models.DecimalField(max_digits=12, decimal_places=2)
    type_transaction = models.CharField(max_length=10, choices=TYPE_TRANS)
    categorie = models.CharField(max_length=100, blank=True, null=True) # Sera géré par Personne 2

    def __str__(self):
        return f"{self.date} - {self.libelle} ({self.montant})"

    
