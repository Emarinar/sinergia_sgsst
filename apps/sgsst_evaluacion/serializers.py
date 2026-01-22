from rest_framework import serializers
from .models import InitialEvaluation, EvaluationItem


class EvaluationItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = EvaluationItem
        fields = [
            "id",
            "evaluation",
            "domain",
            "component",
            "numeral",
            "requirement",
            "legal_basis",
            "weight",
            "status",
            "score_obtained",
            "evidence",
            "action",
            "responsible",
            "due_date",
            "created_at",
            "updated_at",
        ]


class InitialEvaluationSerializer(serializers.ModelSerializer):
    items = EvaluationItemSerializer(many=True, read_only=True)

    class Meta:
        model = InitialEvaluation
        fields = [
            "id",
            "company",
            "year",
            "date",
            "total_score",
            "level",
            "created_at",
            "updated_at",
            "items",
        ]
