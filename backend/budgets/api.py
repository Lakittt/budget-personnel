from rest_framework import serializers, viewsets, permissions
from .models import Budget, Alerte, ObjectifEpargne, Rapport

class BudgetSerializer(serializers.ModelSerializer):
    categorie_nom = serializers.SerializerMethodField()
    depense_actuelle = serializers.SerializerMethodField()
    progression = serializers.SerializerMethodField()
    restant = serializers.SerializerMethodField()

    class Meta:
        model = Budget
        fields = '__all__'
        read_only_fields = ['id']

    def get_categorie_nom(self, obj):
        return obj.categorie.nom if obj.categorie else 'Sans catégorie'
    def get_depense_actuelle(self, obj):
        return obj.depense_actuelle
    def get_progression(self, obj):
        return obj.progression
    def get_restant(self, obj):
        return obj.restant

class AlerteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Alerte
        fields = '__all__'
        read_only_fields = ['id']

class ObjectifEpargneSerializer(serializers.ModelSerializer):
    class Meta:
        model = ObjectifEpargne
        fields = '__all__'
        read_only_fields = ['id']

class RapportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rapport
        fields = '__all__'
        read_only_fields = ['id']

class BudgetViewSet(viewsets.ModelViewSet):
    serializer_class = BudgetSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Budget.objects.filter(utilisateur=self.request.user)

    def perform_create(self, serializer):
        serializer.save(utilisateur=self.request.user)

class AlerteViewSet(viewsets.ModelViewSet):
    serializer_class = AlerteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Alerte.objects.filter(utilisateur=self.request.user)

    def perform_create(self, serializer):
        serializer.save(utilisateur=self.request.user)

class ObjectifEpargneViewSet(viewsets.ModelViewSet):
    serializer_class = ObjectifEpargneSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ObjectifEpargne.objects.filter(utilisateur=self.request.user)

    def perform_create(self, serializer):
        serializer.save(utilisateur=self.request.user)

class RapportViewSet(viewsets.ModelViewSet):
    serializer_class = RapportSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Rapport.objects.filter(utilisateur=self.request.user)

    def perform_create(self, serializer):
        serializer.save(utilisateur=self.request.user)
