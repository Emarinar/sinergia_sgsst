from django import forms
from .models import Company


class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = [
            "name",
            "nit",
            "sector",
            "address",
            "city",
            "phone",
            "email",
            "contact_person",
            "logo",
            "brand_color",
            "rut_file",
            "chamber_of_commerce_file",
            "sgsst_progress",
        ]

        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control neon-input"}),
            "nit": forms.TextInput(attrs={"class": "form-control neon-input"}),
            "sector": forms.TextInput(attrs={"class": "form-control neon-input"}),
            "address": forms.TextInput(attrs={"class": "form-control neon-input"}),
            "city": forms.TextInput(attrs={"class": "form-control neon-input"}),
            "phone": forms.TextInput(attrs={"class": "form-control neon-input"}),
            "email": forms.EmailInput(attrs={"class": "form-control neon-input"}),
            "contact_person": forms.TextInput(attrs={"class": "form-control neon-input"}),
            "brand_color": forms.TextInput(
                attrs={"class": "form-control neon-input", "placeholder": "#00FFC8"}
            ),
            "sgsst_progress": forms.NumberInput(
                attrs={"class": "form-control neon-input", "min": 0, "max": 100}
            ),
        }
