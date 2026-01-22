from rest_framework import viewsets, permissions
from .models import RiskAssessment
from .serializers import RiskAssessmentSerializer

class RiskAssessmentViewSet(viewsets.ModelViewSet):
    queryset = RiskAssessment.objects.all()
    serializer_class = RiskAssessmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_cliente():
            return RiskAssessment.objects.filter(company__in=user.companies.all())
        return super().get_queryset()
