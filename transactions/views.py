from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta
from .models import Categorie, Transaction, TransactionRecurrente
from .forms import CategorieForm, TransactionForm, TransactionRecurrenteForm, TransactionSplitForm, SplitLineForm
from accounts.models import CompteBancaire
from django.forms import formset_factory
import csv
from django.http import HttpResponse
from django.db import IntegrityError

# --- Fonction utilitaire de catégorisation automatique ---
def auto_categoriser(description, user):
    categories = Categorie.objects.filter(utilisateur=user)
    desc_lower = description.lower()
    for cat in categories:
        if cat.mot_cle:
            mots = [m.strip().lower() for m in cat.mot_cle.split(',')]
            for mot in mots:
                if mot and mot in desc_lower:
                    return cat
    return None

# --- Gestion des catégories ---
@login_required
def categorie_list(request):
    categories = Categorie.objects.filter(utilisateur=request.user)
    return render(request, 'transactions/categorie_list.html', {'categories': categories})

@login_required
def categorie_create(request):
    if request.method == 'POST':
        form = CategorieForm(request.POST, user=request.user)
        if form.is_valid():
            c = form.save(commit=False)
            c.utilisateur = request.user
            try:
                c.save()
                messages.success(request, "Catégorie créée.")
                return redirect('transactions:categorie_list')
            except IntegrityError:
                messages.error(request, "Une catégorie avec ce nom existe déjà pour cet utilisateur.")
        else:
            messages.error(request, "Formulaire invalide.")
    else:
        form = CategorieForm(user=request.user)
    return render(request, 'transactions/categorie_form.html', {'form': form, 'title': 'Nouvelle catégorie'})

@login_required
def categorie_edit(request, pk):
    cat = get_object_or_404(Categorie, pk=pk, utilisateur=request.user)
    if request.method == 'POST':
        form = CategorieForm(request.POST, instance=cat, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Catégorie modifiée.")
            return redirect('transactions:categorie_list')
    else:
        form = CategorieForm(instance=cat, user=request.user)
    return render(request, 'transactions/categorie_form.html', {'form': form, 'title': 'Modifier catégorie'})

@login_required
def categorie_delete(request, pk):
    cat = get_object_or_404(Categorie, pk=pk, utilisateur=request.user)
    if request.method == 'POST':
        cat.delete()
        messages.success(request, "Catégorie supprimée.")
        return redirect('transactions:categorie_list')
    return render(request, 'transactions/categorie_confirm_delete.html', {'categorie': cat})

# --- Gestion des transactions ---
@login_required
def transaction_list(request):
    transactions = Transaction.objects.filter(utilisateur=request.user).order_by('-date')
    search_query = request.GET.get('q', '')
    date_min = request.GET.get('date_min', '')
    date_max = request.GET.get('date_max', '')
    categorie_id = request.GET.get('categorie', '')
    type_trans = request.GET.get('type', '')
    compte_id = request.GET.get('compte', '')
    
    if search_query:
        transactions = transactions.filter(
            Q(description__icontains=search_query) | Q(compte__nom__icontains=search_query)
        )
    if date_min:
        transactions = transactions.filter(date__gte=date_min)
    if date_max:
        transactions = transactions.filter(date__lte=date_max)
    if categorie_id:
        transactions = transactions.filter(categorie_id=categorie_id)
    if type_trans:
        transactions = transactions.filter(type=type_trans)
    if compte_id:
        transactions = transactions.filter(compte_id=compte_id)
    
    categories = Categorie.objects.filter(utilisateur=request.user)
    comptes = CompteBancaire.objects.filter(user=request.user)
    
    context = {
        'transactions': transactions,
        'categories': categories,
        'comptes': comptes,
        'search_query': search_query,
        'date_min': date_min,
        'date_max': date_max,
        'selected_categorie': categorie_id,
        'selected_type': type_trans,
        'selected_compte': compte_id,
    }
    return render(request, 'transactions/transaction_list.html', context)

@login_required
def transaction_create(request):
    if request.method == 'POST':
        form = TransactionForm(request.POST, user=request.user)
        if form.is_valid():
            t = form.save(commit=False)
            t.utilisateur = request.user
            if not t.categorie and t.description:
                cat = auto_categoriser(t.description, request.user)
                if cat:
                    t.categorie = cat
                    messages.info(request, f"Catégorie '{cat.nom}' assignée automatiquement.")
            t.save()
            messages.success(request, "Transaction ajoutée.")
            return redirect('transactions:transaction_list')
    else:
        form = TransactionForm(user=request.user)
    return render(request, 'transactions/transaction_form.html', {'form': form, 'title': 'Nouvelle transaction'})

@login_required
def transaction_edit(request, pk):
    t = get_object_or_404(Transaction, pk=pk, utilisateur=request.user)
    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=t, user=request.user)
        if form.is_valid():
            updated = form.save(commit=False)
            if not updated.categorie and updated.description:
                cat = auto_categoriser(updated.description, request.user)
                if cat:
                    updated.categorie = cat
                    messages.info(request, f"Catégorie '{cat.nom}' assignée automatiquement.")
            updated.save()
            messages.success(request, "Transaction modifiée.")
            return redirect('transactions:transaction_list')
    else:
        form = TransactionForm(instance=t, user=request.user)
    return render(request, 'transactions/transaction_form.html', {'form': form, 'title': 'Modifier transaction'})

@login_required
def transaction_delete(request, pk):
    t = get_object_or_404(Transaction, pk=pk, utilisateur=request.user)
    if request.method == 'POST':
        t.delete()
        messages.success(request, "Transaction supprimée.")
        return redirect('transactions:transaction_list')
    return render(request, 'transactions/transaction_confirm_delete.html', {'transaction': t})

# --- Gestion des récurrences ---
@login_required
def recurrence_list(request):
    recurrences = TransactionRecurrente.objects.filter(utilisateur=request.user)
    return render(request, 'transactions/recurrence_list.html', {'recurrences': recurrences})

@login_required
def recurrence_create(request):
    if request.method == 'POST':
        form = TransactionRecurrenteForm(request.POST, user=request.user)
        if form.is_valid():
            r = form.save(commit=False)
            r.utilisateur = request.user
            r.prochaine_date = r.date_debut
            r.save()
            messages.success(request, "Récurrence créée.")
            return redirect('transactions:recurrence_list')
    else:
        form = TransactionRecurrenteForm(user=request.user)
    return render(request, 'transactions/recurrence_form.html', {'form': form, 'title': 'Nouvelle récurrence'})

@login_required
def recurrence_edit(request, pk):
    rec = get_object_or_404(TransactionRecurrente, pk=pk, utilisateur=request.user)
    if request.method == 'POST':
        form = TransactionRecurrenteForm(request.POST, instance=rec, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Récurrence modifiée.")
            return redirect('transactions:recurrence_list')
    else:
        form = TransactionRecurrenteForm(instance=rec, user=request.user)
    return render(request, 'transactions/recurrence_form.html', {'form': form, 'title': 'Modifier récurrence'})

@login_required
def recurrence_delete(request, pk):
    rec = get_object_or_404(TransactionRecurrente, pk=pk, utilisateur=request.user)
    if request.method == 'POST':
        rec.delete()
        messages.success(request, "Récurrence supprimée.")
        return redirect('transactions:recurrence_list')
    return render(request, 'transactions/recurrence_confirm_delete.html', {'recurrence': rec})

@login_required
def generate_recurrences(request):
    aujourdhui = date.today()
    recurrentes = TransactionRecurrente.objects.filter(active=True, prochaine_date__lte=aujourdhui)
    generated = 0
    for rec in recurrentes:
        Transaction.objects.create(
            utilisateur=rec.utilisateur,
            compte=rec.compte,
            categorie=rec.categorie,
            montant=rec.montant,
            date=rec.prochaine_date,
            description=rec.description,
            type=rec.type,
        )
        if rec.frequence == 'quotidien':
            rec.prochaine_date += timedelta(days=1)
        elif rec.frequence == 'hebdomadaire':
            rec.prochaine_date += timedelta(weeks=1)
        elif rec.frequence == 'mensuel':
            rec.prochaine_date += relativedelta(months=1)
        elif rec.frequence == 'annuel':
            rec.prochaine_date += relativedelta(years=1)
        if rec.date_fin and rec.prochaine_date > rec.date_fin:
            rec.active = False
        rec.save()
        generated += 1
    messages.success(request, f"{generated} transaction(s) générée(s).")
    return redirect('transactions:recurrence_list')

# --- Split ---
@login_required
def transaction_split_create(request):
    SplitFormSet = formset_factory(SplitLineForm, extra=3, can_delete=True)
    if request.method == 'POST':
        form = TransactionSplitForm(request.POST, user=request.user)
        formset = SplitFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            parent = form.save(commit=False)
            parent.utilisateur = request.user
            parent.type = 'depense'
            parent.save()
            total_split = 0
            for split_form in formset:
                if split_form.cleaned_data and not split_form.cleaned_data.get('DELETE', False):
                    cat = split_form.cleaned_data.get('categorie')
                    mont = split_form.cleaned_data.get('montant')
                    if cat and mont:
                        Transaction.objects.create(
                            utilisateur=request.user,
                            compte=parent.compte,
                            categorie=cat,
                            montant=mont,
                            date=parent.date,
                            description=parent.description,
                            type='depense',
                            split_parent=parent
                        )
                        total_split += mont
            if total_split != parent.montant:
                parent.delete()
                messages.error(request, f"La somme des splits ({total_split}) ne correspond pas au montant total ({parent.montant}).")
                return redirect('transactions:transaction_split_create')
            messages.success(request, "Transaction avec split ajoutée.")
            return redirect('transactions:transaction_list')
        else:
            messages.error(request, "Formulaire invalide.")
    else:
        form = TransactionSplitForm(user=request.user)
        formset = SplitFormSet()
        for f in formset:
            f.fields['categorie'].queryset = Categorie.objects.filter(utilisateur=request.user)
    return render(request, 'transactions/transaction_split_form.html', {'form': form, 'formset': formset})

# --- Tableau de bord ---
@login_required
def dashboard(request):
    depenses = Transaction.objects.filter(
        utilisateur=request.user, type='depense'
    ).values('categorie__nom').annotate(total=Sum('montant')).order_by('-total')
    revenus = Transaction.objects.filter(
        utilisateur=request.user, type='revenu'
    ).values('categorie__nom').annotate(total=Sum('montant')).order_by('-total')
    
    categories_dep = [item['categorie__nom'] or 'Sans catégorie' for item in depenses]
    montants_dep = [float(item['total']) for item in depenses]
    categories_rev = [item['categorie__nom'] or 'Sans catégorie' for item in revenus]
    montants_rev = [float(item['total']) for item in revenus]
    
    context = {
        'depenses': depenses,
        'revenus': revenus,
        'categories_depenses': categories_dep,
        'montants_depenses': montants_dep,
        'categories_revenus': categories_rev,
        'montants_revenus': montants_rev,
    }
    return render(request, 'transactions/dashboard.html', context)

# --- Export CSV ---
@login_required
def export_csv(request):
    transactions = Transaction.objects.filter(utilisateur=request.user).order_by('-date')
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="transactions.csv"'
    writer = csv.writer(response)
    writer.writerow(['Date', 'Description', 'Compte', 'Catégorie', 'Montant', 'Type'])
    for t in transactions:
        writer.writerow([t.date, t.description, t.compte.nom, t.categorie.nom if t.categorie else '', t.montant, t.type])
    return response