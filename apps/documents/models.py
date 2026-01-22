# apps/documents/models.py
from django.db import models
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType

from apps.core.models import TimeStampedModel
from apps.companies.models import Company

class EvidenceFile(TimeStampedModel):
    """
    Adjuntos (evidencias) asociados a cualquier registro de la plataforma.
    Uso de GenericForeignKey para reutilizar.
    """
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="evidences")

    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    related_object = GenericForeignKey("content_type", "object_id")

    file = models.FileField(upload_to="evidences/%Y/%m/")
    description = models.CharField("Descripción", max_length=255, blank=True)

    class Meta:
        verbose_name = "Evidencia"
        verbose_name_plural = "Evidencias"

    def __str__(self):
        return f"Evidencia {self.company} - {self.file.name}"
