from django import forms
from .models import InitialEvaluation


class InitialEvaluationForm(forms.ModelForm):
    class Meta:
        model = InitialEvaluation
        fields = ["responsible_name"]
        labels = {
            "responsible_name": "Responsable de la evaluación",
        }
        widgets = {
            "responsible_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Nombre de quien realiza la evaluación",
                }
            ),
        }
