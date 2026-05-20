import json
import csv
from io import BytesIO, StringIO
from datetime import datetime

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, FileResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Sum
from django.utils import timezone
from django.contrib import messages

from .models import Budget, Alerte, ObjectifEpargne, Rapport
from transactions.models import Categorie, Transaction, TransactionRecurrente


@login_required
def dashboard(request):
    return render(request, 'budgets/dashboard.html', {
        'utilisateur': request.user
    })


@login_required
@csrf_exempt
def api_budgets(request):
    if request.method == 'GET':
        budgets = Budget.objects.filter(utilisateur=request.user)
        return JsonResponse([{
            'id': b.id,
            'categorie': b.categorie.nom if b.categorie else 'Sans catégorie',
            'categorie_id': b.categorie.id if b.categorie else None,
            'montant': float(b.montant),
            'depense_actuelle': b.depense_actuelle,
            'restant': b.restant,
            'progression': b.progression,
            'mois': b.mois.strftime('%Y-%m')
        } for b in budgets], safe=False)

    elif request.method == 'POST':
        data = json.loads(request.body)
        nom_categorie = data.get('categorie', '').strip()
        cat = None
        if nom_categorie:
            cat, _ = Categorie.objects.get_or_create(
                nom=nom_categorie,
                utilisateur=request.user,
                defaults={'couleur': '#6366f1'}
            )
        budget, created = Budget.objects.get_or_create(
            utilisateur=request.user,
            categorie=cat,
            mois=timezone.now().replace(day=1),
            defaults={'montant': data['montant']}
        )
        if not created:
            budget.montant = data['montant']
            budget.save()
        budget.verifier_depassement()
        return JsonResponse({'status': 'ok', 'id': budget.id})

    elif request.method == 'PUT':
        data = json.loads(request.body)
        budget = Budget.objects.get(id=data['id'], utilisateur=request.user)
        budget.montant = data['montant']
        budget.save()
        budget.verifier_depassement()
        return JsonResponse({'status': 'ok'})

    elif request.method == 'DELETE':
        data = json.loads(request.body)
        Budget.objects.filter(id=data['id'], utilisateur=request.user).delete()
        return JsonResponse({'status': 'ok'})


@login_required
@csrf_exempt
def api_goals(request):
    if request.method == 'GET':
        goals = ObjectifEpargne.objects.filter(utilisateur=request.user)
        return JsonResponse([{
            'id': g.id,
            'nom': g.nom,
            'montant_cible': float(g.montant_cible),
            'montant_actuel': float(g.montant_actuel),
            'date_cible': g.date_cible.strftime('%Y-%m-%d'),
            'progression': g.progression
        } for g in goals], safe=False)

    elif request.method == 'POST':
        data = json.loads(request.body)
        goal = ObjectifEpargne.objects.create(
            utilisateur=request.user,
            nom=data['nom'],
            montant_cible=data['montant_cible'],
            montant_actuel=data.get('montant_actuel', 0),
            date_cible=data['date_cible']
        )
        return JsonResponse({'status': 'ok', 'id': goal.id})

    elif request.method == 'PUT':
        data = json.loads(request.body)
        goal = ObjectifEpargne.objects.get(id=data['id'], utilisateur=request.user)
        goal.montant_actuel = data['montant_actuel']
        goal.save()

        if goal.montant_actuel >= goal.montant_cible:
            Alerte.objects.create(
                utilisateur=request.user,
                message=f"Félicitations ! Objectif '{goal.nom}' atteint !",
                type='success'
            )
        return JsonResponse({'status': 'ok'})

    elif request.method == 'DELETE':
        data = json.loads(request.body)
        ObjectifEpargne.objects.filter(id=data['id'], utilisateur=request.user).delete()
        return JsonResponse({'status': 'ok'})


@login_required
def api_alerts(request):
    if request.method == 'GET':
        alerts = Alerte.objects.filter(utilisateur=request.user).order_by('-date_creation')
        return JsonResponse([{
            'id': a.id,
            'message': a.message,
            'type': a.type,
            'est_lu': a.est_lu,
            'date_creation': a.date_creation.isoformat()
        } for a in alerts], safe=False)
    return JsonResponse({'status': 'ok'})


@login_required
@csrf_exempt
def api_alerts_clear(request):
    if request.method == 'DELETE':
        Alerte.objects.filter(utilisateur=request.user).delete()
        return JsonResponse({'status': 'ok'})


@login_required
@csrf_exempt
def api_alert_read(request, aid):
    if request.method == 'PUT':
        Alerte.objects.filter(id=aid, utilisateur=request.user).update(est_lu=True)
        return JsonResponse({'status': 'ok'})


@login_required
def api_stats(request):
    month = request.GET.get('mois', timezone.now().strftime('%Y-%m'))

    budgets = Budget.objects.filter(
        utilisateur=request.user,
        mois__year=month[:4],
        mois__month=month[5:]
    )
    categories = [b.categorie.nom if b.categorie else 'Sans catégorie' for b in budgets]
    budget_vals = [float(b.montant) for b in budgets]
    actual_vals = [b.depense_actuelle for b in budgets]

    goals = ObjectifEpargne.objects.filter(utilisateur=request.user)
    avg_progress = sum([g.progression for g in goals]) / len(goals) if goals else 0

    return JsonResponse({
        'categories': categories,
        'budget': budget_vals,
        'actual': actual_vals,
        'total_budget': sum(budget_vals),
        'total_expenses': sum(actual_vals),
        'avg_progress': avg_progress,
        'pieLabels': categories,
        'pieData': actual_vals
    })


@login_required
def api_previsions(request):
    today = timezone.now().date()
    recurring = TransactionRecurrente.objects.filter(
        utilisateur=request.user, active=True,
        prochaine_date__gte=today
    ).order_by('prochaine_date')[:20]

    previsions = []
    for r in recurring:
        previsions.append({
            'date': r.prochaine_date.strftime('%d/%m/%Y'),
            'description': r.description,
            'montant': float(r.montant),
            'type': r.type,
            'compte': r.compte.nom,
        })

    return JsonResponse(previsions, safe=False)


@login_required
def rapport_list(request):
    rapports = Rapport.objects.filter(utilisateur=request.user).order_by('-date_creation')
    return render(request, 'budgets/rapport_list.html', {'rapports': rapports})


@login_required
def rapport_generer(request, periode):
    rapport = Rapport(utilisateur=request.user, periode=periode)
    rapport.generer()
    messages.success(request, f"Rapport {rapport.get_periode_display()} généré avec succès.")
    return redirect('budgets:rapport_list')


@login_required
def rapport_export_csv(request, pk):
    rapport = get_object_or_404(Rapport, pk=pk, utilisateur=request.user)
    csv_content = rapport.exporter_csv()
    return FileResponse(
        BytesIO(csv_content.encode('utf-8')),
        as_attachment=True,
        filename=f'rapport_{rapport.periode}_{rapport.date_creation.strftime("%Y%m%d")}.csv'
    )


@login_required
def rapport_export_pdf(request, pk):
    rapport = get_object_or_404(Rapport, pk=pk, utilisateur=request.user)
    pdf = rapport.exporter_pdf()
    if pdf is None:
        messages.error(request, "ReportLab n'est pas installé.")
        return redirect('budgets:rapport_list')
    return FileResponse(
        pdf,
        as_attachment=True,
        filename=f'rapport_{rapport.periode}_{rapport.date_creation.strftime("%Y%m%d")}.pdf'
    )


@login_required
@csrf_exempt
def export_csv(request):
    month = request.GET.get('mois', timezone.now().strftime('%Y-%m'))

    budgets = Budget.objects.filter(
        utilisateur=request.user,
        mois__year=month[:4],
        mois__month=month[5:]
    )

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["Catégorie", "Budget (€)", "Dépensé (€)", "Écart (€)"])

    for b in budgets:
        writer.writerow([
            b.categorie.nom if b.categorie else 'Sans catégorie',
            float(b.montant), b.depense_actuelle, b.restant
        ])

    output_bytes = BytesIO()
    output_bytes.write(output.getvalue().encode('utf-8'))
    output_bytes.seek(0)

    return FileResponse(
        output_bytes, as_attachment=True,
        filename=f'budget_report_{month}.csv'
    )


@login_required
@csrf_exempt
def export_pdf(request):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
    except ImportError:
        return JsonResponse({'error': 'reportlab not installed'}, status=500)

    month = request.GET.get('mois', timezone.now().strftime('%Y-%m'))

    budgets = Budget.objects.filter(
        utilisateur=request.user,
        mois__year=month[:4],
        mois__month=month[5:]
    )
    goals = ObjectifEpargne.objects.filter(utilisateur=request.user)

    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 50

    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, f"Rapport financier - {month}")
    y -= 30

    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Budgets :")
    y -= 20

    c.setFont("Helvetica", 10)
    for b in budgets:
        nom_cat = b.categorie.nom if b.categorie else 'Sans catégorie'
        line = f"{nom_cat}: {b.montant} € (dépensé: {b.depense_actuelle} €)"
        c.drawString(60, y, line)
        y -= 15
        if y < 50:
            c.showPage()
            y = height - 50

    y -= 20
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Objectifs d'épargne :")
    y -= 20

    c.setFont("Helvetica", 10)
    for g in goals:
        line = f"{g.nom}: {g.montant_actuel}/{g.montant_cible} € ({g.progression}%)"
        c.drawString(60, y, line)
        y -= 15
        if y < 50:
            c.showPage()
            y = height - 50

    c.save()
    buffer.seek(0)
    return FileResponse(
        buffer, as_attachment=True,
        filename=f'rapport_{month}.pdf'
    )
