from django.urls import path
from . import views

app_name = 'transactions'
urlpatterns = [
    # Catégories
    path('categories/', views.categorie_list, name='categorie_list'),
    path('categories/ajouter/', views.categorie_create, name='categorie_create'),
    path('categories/<int:pk>/modifier/', views.categorie_edit, name='categorie_edit'),
    path('categories/<int:pk>/supprimer/', views.categorie_delete, name='categorie_delete'),
    # Transactions
    path('', views.transaction_list, name='transaction_list'),
    path('ajouter/', views.transaction_create, name='transaction_create'),
    path('<int:pk>/modifier/', views.transaction_edit, name='transaction_edit'),
    path('<int:pk>/supprimer/', views.transaction_delete, name='transaction_delete'),
    path('recurrences/', views.recurrence_list, name='recurrence_list'),
    path('recurrences/ajouter/', views.recurrence_create, name='recurrence_create'),
    path('recurrences/<int:pk>/modifier/', views.recurrence_edit, name='recurrence_edit'),
    path('recurrences/<int:pk>/supprimer/', views.recurrence_delete, name='recurrence_delete'),
    path('generer/', views.generate_recurrences, name='generate_recurrences'),
    path('split/', views.transaction_split_create, name='transaction_split_create'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('export/', views.export_csv, name='export_csv'),
]