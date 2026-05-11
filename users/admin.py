from django.contrib import admin
from .models import Profile

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'devise', 'langue', 'tentatives_connexion', 'est_bloque')
    search_fields = ('user__username', 'user__email')
    list_filter = ('devise', 'est_bloque')
