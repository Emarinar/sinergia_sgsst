from django.db import models
from django.utils import timezone
from apps.companies.models import Company


class InitialEvaluation(models.Model):
    """
    Una evaluación inicial por empresa y año.
    Ej: Evaluación inicial SG-SST 2025 para Sinergia.
    """
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="initial_evaluations",
        verbose_name="Empresa"
    )
    year = models.PositiveIntegerField(
        default=timezone.now().year,
        verbose_name="Año de la evaluación"
    )
    date = models.DateField(
        default=timezone.now,
        verbose_name="Fecha de evaluación"
    )

    total_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        verbose_name="Puntaje total (%)"
    )
    level = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Nivel de cumplimiento"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Creado el"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Actualizado el"
    )

    class Meta:
        verbose_name = "Evaluación inicial"
        verbose_name_plural = "Evaluaciones iniciales"
        ordering = ["-year", "-date"]

    def __str__(self):
        return f"Eval inicial {self.year} - {self.company.name}"


class EvaluationItem(models.Model):
    """
    Ítem evaluado dentro de una evaluación inicial.
    Aquí mapearemos los estándares mínimos del archivo Excel.
    """
    STATUS_CHOICES = [
        ("CUMPLE", "Cumple"),
        ("PARCIAL", "Parcialmente cumple"),
        ("NO_CUMPLE", "No cumple"),
        ("NO_APLICA", "No aplica"),
    ]

    evaluation = models.ForeignKey(
        InitialEvaluation,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Evaluación inicial",
        null=True,         # 👉 permite que sea nulo
        blank=True,        # 👉 no obligatorio en formularios
    )

    # Campos base que vienen del Excel
    domain = models.CharField(
        max_length=150,
        verbose_name="Dominio / Eje (Ej: PLANEAR, HACER, VERIFICAR, ACTUAR)"
    )
    component = models.CharField(
        max_length=255,
        verbose_name="Componente (Ej: 'Gestión integral del SG-SST')"
    )
    numeral = models.CharField(
        max_length=50,
        verbose_name="Numeral (Ej: '2.3.1')"
    )
    requirement = models.CharField(
        max_length=500,
        verbose_name="Requisito / Estándar"
    )
    legal_basis = models.CharField(
        max_length=500,
        blank=True,
        verbose_name="Soporte legal"
    )
    weight = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        verbose_name="Peso (%)"
    )

    # Campos de la calificación
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="NO_CUMPLE",
        verbose_name="Estado"
    )
    score_obtained = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        verbose_name="Puntaje obtenido (%)"
    )

    evidence = models.TextField(
        blank=True,
        verbose_name="Evidencia"
    )
    action = models.TextField(
        blank=True,
        verbose_name="Acción requerida"
    )
    responsible = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Responsable"
    )
    due_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Fecha compromiso"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Creado el"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Actualizado el"
    )

    class Meta:
        verbose_name = "Ítem de evaluación"
        verbose_name_plural = "Ítems de evaluación"

    def __str__(self):
        return f"{self.numeral} - {self.requirement[:60]}..."
