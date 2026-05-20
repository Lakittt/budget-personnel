from django.contrib import admin
from .models import CompteBancaire, Transaction

@admin.register(CompteBancaire)
class CompteBancaireAdmin(admin.ModelAdmin):
    list_display = ('nom', 'user', 'solde', 'devise', 'type_compte')
    search_fields = ('nom', 'user__username')
    list_filter = ('type_compte', 'devise')

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('date', 'compte', 'libelle', 'montant', 'type_transaction')
    search_fields = ('libelle',)
    list_filter = ('type_transaction', 'date')
