from django.contrib import admin
from .models import Categorie, Transaction, TransactionRecurrente

@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ('nom', 'parent', 'utilisateur', 'mot_cle')
    list_filter = ('utilisateur',)
    search_fields = ('nom',)

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('date', 'description', 'compte', 'categorie', 'montant', 'type')
    list_filter = ('type', 'categorie', 'compte')
    search_fields = ('description',)

@admin.register(TransactionRecurrente)
class TransactionRecurrenteAdmin(admin.ModelAdmin):
    list_display = ('description', 'compte', 'montant', 'frequence', 'prochaine_date', 'active')
    list_filter = ('active', 'frequence')