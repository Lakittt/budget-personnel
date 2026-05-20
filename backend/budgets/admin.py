from django.contrib import admin
from .models import Budget, Alerte, ObjectifEpargne, Rapport

@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ['categorie_nom', 'montant', 'progression', 'mois', 'utilisateur']
    list_filter = ['mois', 'utilisateur']

    def categorie_nom(self, obj):
        return obj.categorie.nom if obj.categorie else '-'
    categorie_nom.short_description = 'Catégorie'

@admin.register(Alerte)
class AlerteAdmin(admin.ModelAdmin):
    list_display = ['message', 'type', 'est_lu', 'budget', 'date_creation']
    list_filter = ['type', 'est_lu']

@admin.register(ObjectifEpargne)
class ObjectifEpargneAdmin(admin.ModelAdmin):
    list_display = ['nom', 'montant_cible', 'montant_actuel', 'progression', 'date_cible']

@admin.register(Rapport)
class RapportAdmin(admin.ModelAdmin):
    list_display = ['utilisateur', 'periode', 'date_creation']
    list_filter = ['periode', 'date_creation']
