# apps/sgsst_legales/models.py
from django.db import models
from apps.core.models import TimeStampedModel
from apps.companies.models import Company

class LegalNorm(TimeStampedModel):
    """
    Norma legal general (Decreto, Resolución, Ley, etc.)
    No copiamos el texto completo, solo datos clave.
    """
    NORM_TYPE_CHOICES = [
        ("LEY", "Ley"),
        ("DECRETO", "Decreto"),
        ("RESOLUCION", "Resolución"),
        ("CIRCULAR", "Circular"),
        ("OTRA", "Otra"),
    ]

    norm_type = models.CharField("Tipo de norma", max_length=20, choices=NORM_TYPE_CHOICES)
    code = models.CharField("Número / código", max_length=50)  # Ej: '1072 de 2015'
    title = models.CharField("Título", max_length=255)
    issuing_entity = models.CharField("Entidad que emite", max_length=255, blank=True)
    publication_year = models.PositiveIntegerField("Año de publicación", null=True, blank=True)
    summary = models.TextField("Resumen", blank=True)
    is_active = models.BooleanField("Vigente", default=True)

    class Meta:
        verbose_name = "Norma legal"
        verbose_name_plural = "Normas legales"
        unique_together = ("norm_type", "code")

    def __str__(self):
        return f"{self.norm_type} {self.code} - {self.title}"


class LegalRequirement(TimeStampedModel):
    """
    Requisito concreto de una norma (artículo / obligación específica)
    que se va a aplicar a una empresa.
    """
    norm = models.ForeignKey(LegalNorm, on_delete=models.CASCADE, related_name="requirements")
    article = models.CharField("Artículo / numeral", max_length=100, blank=True)
    description = models.TextField("Descripción del requisito")

    class Meta:
        verbose_name = "Requisito legal"
        verbose_name_plural = "Requisitos legales"

    def __str__(self):
        return f"{self.norm} - {self.article}"


class CompanyLegalRequirement(TimeStampedModel):
    """
    Aplicación de un requisito legal a una empresa específica
    (Matriz de requisitos legales).
    """
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="legal_requirements")
    requirement = models.ForeignKey(LegalRequirement, on_delete=models.PROTECT)

    applicability = models.CharField(
        "Aplicabilidad",
        max_length=10,
        choices=[
            ("APLICA", "Aplica"),
            ("NO_APLICA", "No aplica"),
        ],
        default="APLICA",
    )
    responsible = models.CharField("Responsable", max_length=255, blank=True)
    compliance_level = models.CharField(
        "Nivel de cumplimiento",
        max_length=20,
        choices=[
            ("CUMPLE", "Cumple"),
            ("PARCIAL", "Parcialmente cumple"),
            ("NO_CUMPLE", "No cumple"),
        ],
        default="NO_CUMPLE",
    )
    evidence = models.TextField("Evidencias", blank=True)
    last_review_date = models.DateField("Fecha última revisión", null=True, blank=True)
    next_review_date = models.DateField("Fecha próxima revisión", null=True, blank=True)
    remarks = models.TextField("Observaciones", blank=True)

    class Meta:
        verbose_name = "Requisito legal por empresa"
        verbose_name_plural = "Requisitos legales por empresa"
        unique_together = ("company", "requirement")

    def __str__(self):
        return f"{self.company.name} - {self.requirement}"
