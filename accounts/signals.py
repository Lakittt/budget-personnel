from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Transaction

@receiver(post_save, sender=Transaction)
def update_balance_on_save(sender, instance, created, **kwargs):
    """Met à jour le solde du compte lors de la création ou modification d'une transaction."""
    compte = instance.compte
    if created:
        if instance.type_transaction == 'CREDIT':
            compte.solde += instance.montant
        else:
            compte.solde -= instance.montant
    else:
        # Si c'est une modification, on recalcule tout pour être sûr
        recalculate_balance(compte)
    compte.save()

@receiver(post_delete, sender=Transaction)
def update_balance_on_delete(sender, instance, **kwargs):
    """Met à jour le solde du compte lors de la suppression d'une transaction."""
    compte = instance.compte
    if instance.type_transaction == 'CREDIT':
        compte.solde -= instance.montant
    else:
        compte.solde += instance.montant
    compte.save()

def recalculate_balance(compte):
    """Recalcule le solde total à partir de zéro (utile en cas de grosse modification)."""
    transactions = Transaction.objects.filter(compte=compte)
    # On repart du solde initial (si vous voulez gérer un solde de départ, sinon 0)
    nouveau_solde = 0 
    for t in transactions:
        if t.type_transaction == 'CREDIT':
            nouveau_solde += t.montant
        else:
            nouveau_solde -= t.montant
    compte.solde = nouveau_solde
