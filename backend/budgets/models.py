from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Budget(models.Model):
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='budgets')
    categorie = models.ForeignKey('transactions.Categorie', on_delete=models.CASCADE, null=True, blank=True)
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    mois = models.DateField(default=timezone.now)
    date_debut = models.DateField(default=timezone.now)

    class Meta:
        unique_together = ['utilisateur', 'categorie', 'mois']

    @property
    def depense_actuelle(self):
        from transactions.models import Transaction
        total = Transaction.objects.filter(
            utilisateur=self.utilisateur,
            categorie=self.categorie,
            date__year=self.mois.year,
            date__month=self.mois.month,
            type='depense'
        ).aggregate(total=models.Sum('montant'))['total']
        return float(total or 0)

    @property
    def restant(self):
        return float(self.montant) - self.depense_actuelle

    @property
    def progression(self):
        if self.montant == 0:
            return 0
        return min(100, int((self.depense_actuelle / float(self.montant)) * 100))

    def verifier_depassement(self):
        if self.depense_actuelle > float(self.montant):
            Alerte.objects.create(
                utilisateur=self.utilisateur,
                budget=self,
                message=f"Dépassement du budget '{self.categorie.nom if self.categorie else 'Sans catégorie'}' ! "
                        f"Limité à {self.montant} MAD, déjà {self.depense_actuelle} MAD dépensés.",
                type='danger'
            )

    def __str__(self):
        return f"{self.categorie.nom if self.categorie else 'Sans catégorie'} - {self.montant}€"


class Alerte(models.Model):
    TYPES = [
        ('danger', 'Dépassement'),
        ('warning', 'Attention'),
        ('success', 'Succès'),
        ('info', 'Information'),
    ]
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alertes')
    budget = models.ForeignKey(Budget, on_delete=models.CASCADE, null=True, blank=True, related_name='alertes')
    message = models.TextField()
    type = models.CharField(max_length=20, choices=TYPES, default='warning')
    est_lu = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_type_display()}: {self.message[:50]}"


class ObjectifEpargne(models.Model):
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='objectifs')
    nom = models.CharField(max_length=200)
    montant_cible = models.DecimalField(max_digits=12, decimal_places=2)
    montant_actuel = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    date_cible = models.DateField()
    date_creation = models.DateTimeField(auto_now_add=True)

    @property
    def progression(self):
        if self.montant_cible == 0:
            return 0
        return min(100, int((self.montant_actuel / self.montant_cible) * 100))

    def __str__(self):
        return f"{self.nom}: {self.montant_actuel}/{self.montant_cible}€"


class Rapport(models.Model):
    PERIODES = [
        ('mensuel', 'Mensuel'),
        ('trimestriel', 'Trimestriel'),
        ('annuel', 'Annuel'),
    ]
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rapports')
    periode = models.CharField(max_length=20, choices=PERIODES)
    donnees = models.JSONField(default=dict)
    date_creation = models.DateTimeField(auto_now_add=True)

    def calculer_statistiques(self):
        from transactions.models import Transaction
        from django.db.models import Sum
        from datetime import datetime

        today = timezone.now()
        if self.periode == 'mensuel':
            depenses = Transaction.objects.filter(
                utilisateur=self.utilisateur, type='depense',
                date__year=today.year, date__month=today.month
            ).aggregate(total=Sum('montant'))['total'] or 0
            revenus = Transaction.objects.filter(
                utilisateur=self.utilisateur, type='revenu',
                date__year=today.year, date__month=today.month
            ).aggregate(total=Sum('montant'))['total'] or 0
        elif self.periode == 'trimestriel':
            from datetime import timedelta
            debut = today - timedelta(days=90)
            depenses = Transaction.objects.filter(
                utilisateur=self.utilisateur, type='depense', date__gte=debut
            ).aggregate(total=Sum('montant'))['total'] or 0
            revenus = Transaction.objects.filter(
                utilisateur=self.utilisateur, type='revenu', date__gte=debut
            ).aggregate(total=Sum('montant'))['total'] or 0
        else:
            depenses = Transaction.objects.filter(
                utilisateur=self.utilisateur, type='depense',
                date__year=today.year
            ).aggregate(total=Sum('montant'))['total'] or 0
            revenus = Transaction.objects.filter(
                utilisateur=self.utilisateur, type='revenu',
                date__year=today.year
            ).aggregate(total=Sum('montant'))['total'] or 0

        self.donnees = {
            'total_depenses': float(depenses),
            'total_revenus': float(revenus),
            'solde': float(revenus - depenses),
            'periode': self.periode,
            'genere_le': today.isoformat(),
        }
        return self.donnees

    def generer(self):
        self.calculer_statistiques()
        self.save()
        return self

    def exporter_csv(self):
        import csv
        from io import StringIO

        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(['Métrique', 'Valeur'])
        for key, val in self.donnees.items():
            writer.writerow([key, val])
        return output.getvalue()

    def exporter_pdf(self):
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas
        except ImportError:
            return None

        from io import BytesIO
        buffer = BytesIO()
        c = canvas.Canvas(buffer, pagesize=A4)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, 800, f"Rapport {self.get_periode_display()}")
        y = 750
        c.setFont("Helvetica", 12)
        for key, val in self.donnees.items():
            c.drawString(50, y, f"{key}: {val}")
            y -= 20
        c.save()
        buffer.seek(0)
        return buffer

    def __str__(self):
        return f"Rapport {self.get_periode_display()} - {self.date_creation.strftime('%d/%m/%Y')}"
