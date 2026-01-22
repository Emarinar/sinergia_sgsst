from django.db import models

# from django.contrib.auth.models import AbstractUser

# from apps.companies.models import Company


# class User(AbstractUser):
#     """
#     Usuario del sistema Sinergia.

#     Roles:
#     - ADMIN_SINERGIA: administra todo el sistema.
#     - CONSULTOR_INTERNO: consultor/analista SG-SST de Sinergia.
#     - CLIENTE_EMPRESA: usuario que pertenece a una o varias empresas cliente.
#     """
#     ADMIN_SINERGIA = "ADMIN_SINERGIA"
#     CONSULTOR_INTERNO = "CONSULTOR_INTERNO"
#     CLIENTE_EMPRESA = "CLIENTE_EMPRESA"

#     ROLE_CHOICES = [
#         (ADMIN_SINERGIA, "Administrador Sinergia"),
#         (CONSULTOR_INTERNO, "Consultor interno"),
#         (CLIENTE_EMPRESA, "Cliente (empresa)"),
#     ]

#     role = models.CharField(
#         max_length=32,
#         choices=ROLE_CHOICES,
#         default=CLIENTE_EMPRESA,
#     )

#     companies = models.ManyToManyField(
#         Company,
#         related_name="users",
#         blank=True,
#         help_text="Empresas a las que está asociado este usuario (multiempresa).",
#     )

#     phone = models.CharField("Teléfono", max_length=50, blank=True)
#     position = models.CharField("Cargo", max_length=150, blank=True)

#     def is_sinergia_admin(self):
#         return self.role == self.ADMIN_SINERGIA

#     def is_consultor(self):
#         return self.role == self.CONSULTOR_INTERNO

#     def is_cliente(self):
#         return self.role == self.CLIENTE_EMPRESA
