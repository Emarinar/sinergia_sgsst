# apps/core/views.py
from django.shortcuts import render
from django.contrib.auth.decorators import login_required


@login_required
def dashboard_home(request):
    """
    Dashboard principal de Sinergia SG-SST.
    Estilo tech/futurista con tarjetas de módulos.
    """
    # Aquí puedes ir pasando datos reales después (indicadores, etc.)
    context = {
        "modules": [
            {
                "name": "Evaluación Inicial SG-SST",
                "description": "Diagnóstico, brechas y plan de acción por empresa.",
                "icon": "fa-clipboard-check",
                "url": "#",  # luego lo conectamos a la vista real
            },
            {
                "name": "IPVR – Matriz de Riesgos",
                "description": "Identificación de peligros, evaluación y control.",
                "icon": "fa-bolt",
                "url": "#",
            },
            {
                "name": "Requisitos Legales",
                "description": "Matriz legal, cumplimiento y alertas de vencimiento.",
                "icon": "fa-scale-balanced",
                "url": "#",
            },
            {
                "name": "Plan de Trabajo Anual",
                "description": "Objetivos, actividades, responsables e indicadores.",
                "icon": "fa-calendar-check",
                "url": "#",
            },
            {
                "name": "Capacitaciones",
                "description": "Plan anual, asistencia y evidencias.",
                "icon": "fa-chalkboard-user",
                "url": "#",
            },
            {
                "name": "Incidentes y Accidentes",
                "description": "Registro, investigación, árbol de causas y AC/AP.",
                "icon": "fa-triangle-exclamation",
                "url": "#",
            },
        ]
    }
    return render(request, "core/dashboard.html", context)
