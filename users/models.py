from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    """
    Modèle étendant l'utilisateur par défaut de Django.
    Stocke les préférences et gère la sécurité des tentatives de connexion.
    """
    DEVISE_CHOICES = [
        ('EUR', 'Euro (€)'),
        ('MAD', 'Dirham Marocain (DH)'),
        ('USD', 'Dollar ($)'),
    ]
    
    LANGUE_CHOICES = [
        ('FR', 'Français'),
        ('EN', 'Anglais'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    devise = models.CharField(max_length=3, choices=DEVISE_CHOICES, default='MAD')
    langue = models.CharField(max_length=2, choices=LANGUE_CHOICES, default='FR')
    notifications = models.BooleanField(default=True)
    theme = models.CharField(max_length=20, default='light') # light, dark
    
    # Sécurité (Personne 1)
    tentatives_connexion = models.PositiveIntegerField(default=0)
    est_bloque = models.BooleanField(default=False)

    def __str__(self):
        return f"Profil de {self.user.username}"

    # Explication pour la soutenance :
    # OneToOneField lie chaque User à exactement un Profile.
    # CASCADE signifie que si l'User est supprimé, le Profile l'est aussi.
