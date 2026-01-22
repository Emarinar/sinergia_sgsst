from rest_framework import serializers
from .models import CompanyLegalRequirement

class CompanyLegalRequirementSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyLegalRequirement
        fields = '__all__'
