from rest_framework import serializers, viewsets, permissions
from .models import CompteBancaire, Transaction

class CompteBancaireSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompteBancaire
        fields = '__all__'
        read_only_fields = ['id']

class TransactionAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = '__all__'
        read_only_fields = ['id']

class CompteBancaireViewSet(viewsets.ModelViewSet):
    serializer_class = CompteBancaireSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return CompteBancaire.objects.filter(utilisateur=self.request.user)

    def perform_create(self, serializer):
        serializer.save(utilisateur=self.request.user)

class TransactionAccountViewSet(viewsets.ModelViewSet):
    serializer_class = TransactionAccountSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Transaction.objects.filter(compte__utilisateur=self.request.user)
