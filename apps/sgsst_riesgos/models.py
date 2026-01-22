# apps/sgsst_riesgos/models.py
from django.db import models
from apps.core.models import TimeStampedModel
from apps.companies.models import Company, Site

class RiskCategory(TimeStampedModel):
    """Categoría general de riesgo (Ergonómico, Físico, Químico, etc.)."""
    name = models.CharField("Nombre de la categoría", max_length=100)
    description = models.TextField("Descripción", blank=True)

    class Meta:
        verbose_name = "Categoría de riesgo"
        verbose_name_plural = "Categorías de riesgo"

    def __str__(self):
        return self.name


class RiskFactor(TimeStampedModel):
    """Factor de riesgo específico dentro de una categoría."""
    category = models.ForeignKey(RiskCategory, on_delete=models.CASCADE, related_name="factors")
    name = models.CharField("Nombre del factor", max_length=150)
    description = models.TextField("Descripción", blank=True)

    class Meta:
        verbose_name = "Factor de riesgo"
        verbose_name_plural = "Factores de riesgo"

    def __str__(self):
        return f"{self.category.name} - {self.name}"


class RiskAssessment(TimeStampedModel):
    """
    Registro IPVR por actividad/peligro.
    """
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="risk_assessments")
    site = models.ForeignKey(Site, on_delete=models.SET_NULL, null=True, blank=True)
    area = models.CharField("Área", max_length=150, blank=True)
    process = models.CharField("Proceso", max_length=150, blank=True)
    task = models.CharField("Tarea/actividad", max_length=255)
    position = models.CharField("Cargo asociado", max_length=150, blank=True)

    risk_factor = models.ForeignKey(
        RiskFactor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assessments"
    )
    hazard_description = models.TextField("Descripción del peligro")
    possible_consequences = models.TextField("Consecuencias posibles", blank=True)
    existing_controls = models.TextField("Controles existentes", blank=True)

    probability = models.PositiveIntegerField("Probabilidad", default=1)
    consequence = models.PositiveIntegerField("Consecuencia", default=1)
    risk_level = models.PositiveIntegerField("Nivel de riesgo", default=1)
    risk_level_text = models.CharField("Nivel de riesgo (texto)", max_length=50, blank=True)

    risk_acceptability = models.CharField(
        "Aceptabilidad del riesgo",
        max_length=20,
        choices=[
            ("ACEPTABLE", "Aceptable"),
            ("TOLERABLE", "Tolerable"),
            ("NO_ACEPTABLE", "No aceptable"),
        ],
        default="TOLERABLE",
    )

    additional_measures = models.TextField("Medidas adicionales propuestas", blank=True)
    responsible = models.CharField("Responsable de la acción", max_length=255, blank=True)
    due_date = models.DateField("Fecha compromiso", null=True, blank=True)
    status = models.CharField(
        "Estado de la acción",
        max_length=20,
        choices=[
            ("PENDIENTE", "Pendiente"),
            ("EN_PROCESO", "En proceso"),
            ("CERRADO", "Cerrado"),
        ],
        default="PENDIENTE",
    )

    class Meta:
        verbose_name = "Evaluación de riesgo (IPVR)"
        verbose_name_plural = "Evaluaciones de riesgo (IPVR)"

    def __str__(self):
        return f"{self.company.name} - {self.area} - {self.task}"
