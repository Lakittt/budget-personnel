from rest_framework.routers import DefaultRouter
from users.api import UserViewSet, ProfileViewSet
from accounts.api import CompteBancaireViewSet, TransactionAccountViewSet
from transactions.api import CategorieViewSet, BudgetTransactionViewSet, TransactionRecurrenteViewSet
from budgets.api import BudgetViewSet, AlerteViewSet, ObjectifEpargneViewSet, RapportViewSet

router = DefaultRouter()

router.register(r'users', UserViewSet, basename='api-user')
router.register(r'profiles', ProfileViewSet, basename='api-profile')
router.register(r'comptes', CompteBancaireViewSet, basename='api-compte')
router.register(r'transactions-account', TransactionAccountViewSet, basename='api-transaction-account')
router.register(r'categories', CategorieViewSet, basename='api-categorie')
router.register(r'transactions', BudgetTransactionViewSet, basename='api-transaction')
router.register(r'recurrences', TransactionRecurrenteViewSet, basename='api-recurrence')
router.register(r'budgets', BudgetViewSet, basename='api-budget')
router.register(r'alertes', AlerteViewSet, basename='api-alerte')
router.register(r'objectifs', ObjectifEpargneViewSet, basename='api-objectif')
router.register(r'rapports', RapportViewSet, basename='api-rapport')

urlpatterns = router.urls
