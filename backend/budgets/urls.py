from django.urls import path
from . import views

app_name = 'budgets'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('api/budgets/', views.api_budgets, name='api_budgets'),
    path('api/goals/', views.api_goals, name='api_goals'),
    path('api/alerts/', views.api_alerts, name='api_alerts'),
    path('api/alerts/clear/', views.api_alerts_clear, name='api_alerts_clear'),
    path('api/alerts/<int:aid>/read/', views.api_alert_read, name='api_alert_read'),
    path('api/stats/', views.api_stats, name='api_stats'),
    path('api/previsions/', views.api_previsions, name='api_previsions'),
    path('rapports/', views.rapport_list, name='rapport_list'),
    path('rapports/generer/<str:periode>/', views.rapport_generer, name='rapport_generer'),
    path('rapports/<int:pk>/csv/', views.rapport_export_csv, name='rapport_export_csv'),
    path('rapports/<int:pk>/pdf/', views.rapport_export_pdf, name='rapport_export_pdf'),
    path('export/csv/', views.export_csv, name='export_csv'),
    path('export/pdf/', views.export_pdf, name='export_pdf'),
]
