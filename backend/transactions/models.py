from django.db import models
from django.conf import settings

class Categorie(models.Model):
    nom = models.CharField(max_length=100)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='sous_categories')
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    mot_cle = models.CharField(max_length=100, blank=True, null=True)
    couleur = models.CharField(max_length=7, default='#6366f1', help_text='Code hexadécimal (ex: #FF5733)')

    class Meta:
        unique_together = ('nom', 'utilisateur')

    def __str__(self):
        return self.nom

class Transaction(models.Model):
    TYPE_CHOICES = (('depense', 'Dépense'), ('revenu', 'Revenu'))
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    compte = models.ForeignKey('accounts.CompteBancaire', on_delete=models.CASCADE)
    categorie = models.ForeignKey(Categorie, on_delete=models.SET_NULL, null=True, blank=True)
    montant = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()
    description = models.CharField(max_length=255)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    split_parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='splits')
    est_rapprochee = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.date} - {self.description} ({self.montant})"

class TransactionRecurrente(models.Model):
    FREQUENCES = (
        ('quotidien', 'Quotidien'),
        ('hebdomadaire', 'Hebdomadaire'),
        ('mensuel', 'Mensuel'),
        ('annuel', 'Annuel'),
    )
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    compte = models.ForeignKey('accounts.CompteBancaire', on_delete=models.CASCADE)
    categorie = models.ForeignKey(Categorie, on_delete=models.SET_NULL, null=True)
    montant = models.DecimalField(max_digits=12, decimal_places=2)
    date_debut = models.DateField()
    date_fin = models.DateField(null=True, blank=True)
    frequence = models.CharField(max_length=20, choices=FREQUENCES)
    description = models.CharField(max_length=255)
    type = models.CharField(max_length=10, choices=Transaction.TYPE_CHOICES)  # corrigé
    prochaine_date = models.DateField()
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.description} - {self.frequence}"