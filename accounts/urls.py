from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('account/<int:pk>/', views.account_detail, name='account_detail'),
    path('add-account/', views.add_account, name='add_account'),
    path('import/', views.import_csv, name='import_csv'),
]
