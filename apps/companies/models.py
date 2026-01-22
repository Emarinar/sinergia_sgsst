from django.db import models
from django.conf import settings


class Company(models.Model):
    """
    Empresa cliente de Sinergia.
    Base para conectar todos los módulos SG-SST.
    """
    NIT_MAX_LENGTH = 20

    name = models.CharField("Nombre de la empresa", max_length=255)
    nit = models.CharField("NIT", max_length=NIT_MAX_LENGTH, unique=True)
    sector = models.CharField("Sector económico", max_length=150, blank=True)
    city = models.CharField("Ciudad", max_length=100, blank=True)
    address = models.CharField("Dirección", max_length=255, blank=True)
    phone = models.CharField("Teléfono", max_length=50, blank=True)
    email = models.EmailField("Correo de contacto", blank=True)

    contact_person = models.CharField(
        "Persona de contacto",
        max_length=150,
        blank=True,
        help_text="Responsable o enlace de SG-SST en la empresa.",
    )

    # 💚 NUEVOS CAMPOS PREMIUM
    logo = models.ImageField(
        "Logo de la empresa",
        upload_to="companies/logos/",
        blank=True,
        null=True,
    )

    brand_color = models.CharField(
        "Color corporativo (HEX)",
        max_length=7,
        blank=True,
        help_text="Ejemplo: #00FFC8",
    )

    rut_file = models.FileField(
        "RUT",
        upload_to="companies/docs/rut/",
        blank=True,
        null=True,
    )

    chamber_of_commerce_file = models.FileField(
        "Certificado Cámara de Comercio",
        upload_to="companies/docs/camara_comercio/",
        blank=True,
        null=True,
    )

    sgsst_progress = models.PositiveIntegerField(
        "Avance SG-SST (%)",
        default=0,
        help_text="Porcentaje aproximado de implementación del SG-SST.",
    )

    is_active = models.BooleanField("Activa", default=True)

    created_at = models.DateTimeField("Creada el", auto_now_add=True)
    updated_at = models.DateTimeField("Actualizada el", auto_now=True)

    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Consultor responsable",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="companies_managed",
    )

class Site(models.Model):
    """Sede / Locación de trabajo de una empresa"""

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="sites",
        verbose_name="Empresa"
    )
    name = models.CharField("Nombre de la sede", max_length=255)
    address = models.CharField("Dirección", max_length=255, blank=True)
    city = models.CharField("Ciudad", max_length=100, blank=True)

    class Meta:
        verbose_name = "Sede"
        verbose_name_plural = "Sedes"
        ordering = ["company", "name"]

    def __str__(self):
        return f"{self.company.name} - {self.name}"
