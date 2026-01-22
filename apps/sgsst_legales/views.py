from rest_framework import viewsets, permissions
from .models import CompanyLegalRequirement
from .serializers import CompanyLegalRequirementSerializer

class CompanyLegalRequirementViewSet(viewsets.ModelViewSet):
    queryset = CompanyLegalRequirement.objects.all()
    serializer_class = CompanyLegalRequirementSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_cliente():
            return CompanyLegalRequirement.objects.filter(company__in=user.companies.all())
        return super().get_queryset()
