# apps/sgsst_evaluacion/urls.py
from django.urls import path
from . import views

app_name = "sgsst_evaluacion"

urlpatterns = [
    # 🔹 Plantilla base SG-SST (Excel + PDF genérico)
    path(
        "plantilla/",
        views.evaluation_template_dashboard,
        name="evaluation_template_dashboard",
    ),
    path(
        "plantilla/exportar-pdf/",
        views.export_template_pdf,
        name="evaluation_template_pdf",
    ),

    # 🔹 Flujo por empresa: seleccionar y crear evaluación inicial
    path(
        "seleccionar-empresa/",
        views.select_company,
        name="select_company",
    ),
    path(
        "empresa/<int:company_id>/crear-evaluacion/",
        views.create_initial_evaluation,
        name="create_initial_evaluation",
    ),

    # 🔹 Detalle de la evaluación por empresa
    path(
        "evaluacion/<int:evaluation_id>/",
        views.evaluation_detail,
        name="evaluation_detail",
    ),

    # 🔹 PDF de evaluación por empresa (reporte completo)
    path(
        "evaluacion/<int:evaluation_id>/exportar-pdf/",
        views.export_evaluation_pdf,
        name="evaluation_pdf",
    ),

    # 🔹 PDF de Plan de Acción (dejamos vista básica funcional)
    path(
        "evaluacion/<int:evaluation_id>/plan-accion/",
        views.export_plan_accion_pdf,
        name="pdf_plan_accion",
    ),
]
