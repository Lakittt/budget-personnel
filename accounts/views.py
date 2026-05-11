import csv
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import CompteBancaire, Transaction
from .forms import CompteBancaireForm, ImportCSVForm

@login_required
def dashboard(request):
    """Vue principale : liste des comptes et solde total."""
    comptes = CompteBancaire.objects.filter(user=request.user)
    solde_total = sum(c.solde for c in comptes)
    return render(request, 'accounts/dashboard.html', {
        'comptes': comptes,
        'solde_total': solde_total
    })

@login_required
def account_detail(request, pk):
    """Vue pour consulter les mouvements d'un compte spécifique."""
    compte = get_object_or_404(CompteBancaire, pk=pk, user=request.user)
    transactions = Transaction.objects.filter(compte=compte).order_by('-date')
    return render(request, 'accounts/account_detail.html', {
        'compte': compte,
        'transactions': transactions
    })

@login_required
def add_account(request):
    """Ajouter un nouveau compte bancaire."""
    if request.method == 'POST':
        form = CompteBancaireForm(request.POST)
        if form.is_valid():
            compte = form.save(commit=False)
            compte.user = request.user
            compte.save()
            messages.success(request, f"Compte {compte.nom} ajouté.")
            return redirect('dashboard')
    else:
        form = CompteBancaireForm()
    return render(request, 'accounts/add_account.html', {'form': form})

@login_required
def import_csv(request):
    """Importer des transactions depuis un fichier CSV."""
    if request.method == 'POST':
        form = ImportCSVForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            compte = form.cleaned_data['compte']
            fichier = request.FILES['fichier_csv']
            
            # Lecture du CSV
            try:
                from decimal import Decimal
                decoded_file = fichier.read().decode('utf-8').splitlines()
                reader = csv.DictReader(decoded_file)
                
                count = 0
                for row in reader:
                    # Nettoyage des données (suppression des espaces)
                    date = row['date'].strip()
                    libelle = row['libelle'].strip()
                    montant = Decimal(row['montant'].strip().replace(',', '.'))
                    type_trans = row['type'].strip().upper()

                    # Création de la transaction
                    # (Le signal dans signals.py mettra à jour le solde automatiquement)
                    Transaction.objects.create(
                        compte=compte,
                        date=date,
                        libelle=libelle,
                        montant=montant,
                        type_transaction=type_trans
                    )
                    count += 1
                
                messages.success(request, f"{count} transactions importées avec succès.")
                return redirect('account_detail', pk=compte.pk)
            except Exception as e:
                messages.error(request, f"Erreur lors de l'import : {e}")
    else:
        form = ImportCSVForm(user=request.user)
    return render(request, 'accounts/import_csv.html', {'form': form})
