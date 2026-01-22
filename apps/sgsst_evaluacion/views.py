import io

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Sum
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import get_template, render_to_string
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST

from xhtml2pdf import pisa

from apps.companies.models import Company
from .models import InitialEvaluation, EvaluationItem


# ---------------------------------------------------------------------
# Helper: determinar 7 / 21 / 60 estándares según tamaño y riesgo
# ---------------------------------------------------------------------
def _determine_standards_count(company: Company) -> int:
    """
    Determina si aplicar 7 / 21 / 60 estándares según número de
    trabajadores y riesgo de la empresa (Resolución 0312).
    Ajusta los nombres de campos según tu modelo Company.
    """
    # ADAPTA ESTOS CAMPOS a tu modelo si los nombres son distintos:
    num_workers = getattr(company, "num_workers", None) or getattr(
        company, "numero_trabajadores", 0
    )
    risk_level = getattr(company, "risk_level", None) or getattr(
        company, "clase_riesgo", ""
    )

    # Normalizar riesgo
    risk_str = str(risk_level).strip().upper()
    is_low_risk = risk_str in ["I", "II", "III", "1", "2", "3"]
    is_high_risk = risk_str in ["IV", "V", "4", "5"]

    try:
        num_workers = int(num_workers)
    except (TypeError, ValueError):
        num_workers = 0

    # Lógica 7 / 21 / 60
    if num_workers <= 10 and is_low_risk:
        return 7
    elif 11 <= num_workers <= 50 and is_low_risk:
        return 21
    else:
        # >50 o riesgo IV–V
        return 60


# ---------------------------------------------------------------------
# 1) Seleccionar empresa
# ---------------------------------------------------------------------
@login_required
def select_company(request):
    """
    Vista para seleccionar la empresa sobre la cual se va a realizar /
    continuar la Evaluación Inicial SG-SST.
    """
    companies = Company.objects.all().order_by("name")
    return render(
        request,
        "sgsst_evaluacion/select_company.html",
        {"companies": companies},
    )


# ---------------------------------------------------------------------
# 2) Crear evaluación inicial (clonar plantilla base con 7/21/60 ítems)
# ---------------------------------------------------------------------
@login_required
@transaction.atomic
def create_initial_evaluation(request, company_id):
    """
    Crea (o reutiliza) una evaluación inicial para la empresa indicada.
    Aplica lógica de 7 / 21 / 60 estándares según tamaño y riesgo.
    Clona ítems de la plantilla base (evaluation IS NULL).
    """
    company = get_object_or_404(Company, pk=company_id)

    evaluation, created = InitialEvaluation.objects.get_or_create(
        company=company,
        defaults={
            "status": "EN_PROCESO",
        },
    )

    # Si ya tiene ítems, no volvemos a clonarlos
    if evaluation.items.exists():
        return redirect("sgsst_evaluacion:evaluation_detail", evaluation_id=evaluation.id)

    # Cantidad de estándares según Resolución 0312
    standards_count = _determine_standards_count(company)

    # Plantilla base (ítems sin evaluación asociada)
    base_items = (
        EvaluationItem.objects.filter(evaluation__isnull=True)
        .order_by("domain", "component", "numeral")
    )

    base_items = base_items[:standards_count]

    clones = []
    for item in base_items:
        clones.append(
            EvaluationItem(
                evaluation=evaluation,
                domain=item.domain,
                component=item.component,
                numeral=item.numeral,
                requirement=item.requirement,
                legal_basis=item.legal_basis,
                weight=item.weight,
                status="NO_CUMPLE",
                score_obtained=0,
                action="",
                responsible="",
                evidence="",
            )
        )

    EvaluationItem.objects.bulk_create(clones)

    return redirect("sgsst_evaluacion:evaluation_detail", evaluation_id=evaluation.id)


# ---------------------------------------------------------------------
# 3) Detalle de evaluación (formulario editable)
# ---------------------------------------------------------------------
@login_required
def evaluation_detail(request, evaluation_id):
    """
    Detalle de una evaluación inicial:
    - Permite editar estado, puntaje, responsable, fecha y plan de acción.
    - Calcula resumen de puntajes y porcentaje de cumplimiento.
    """
    evaluation = get_object_or_404(InitialEvaluation, pk=evaluation_id)
    company = evaluation.company

    # Ítems de esta evaluación
    items = (
        evaluation.items.all()
        .order_by("domain", "component", "numeral")
    )

    # Choices de estado para el <select>
    status_field = EvaluationItem._meta.get_field("status")
    status_choices = status_field.choices

    if request.method == "POST":
        for item in items:
            prefix = f"item_{item.id}_"

            status_val = request.POST.get(prefix + "status")
            score_val = request.POST.get(prefix + "score_obtained")
            action_val = request.POST.get(prefix + "action")
            responsible_val = request.POST.get(prefix + "responsible")
            due_date_str = request.POST.get(prefix + "due_date")

            if status_val:
                item.status = status_val

            if score_val is not None and score_val != "":
                try:
                    item.score_obtained = float(score_val)
                except ValueError:
                    pass

            item.action = action_val or ""
            item.responsible = responsible_val or ""

            if due_date_str:
                item.due_date = parse_date(due_date_str)
            else:
                item.due_date = None

            item.save()

        messages.success(request, "✅ Evaluación actualizada correctamente.")
        return redirect("sgsst_evaluacion:evaluation_detail", evaluation_id=evaluation.id)

    # Totales
    total_peso = items.aggregate(total_peso=Sum("weight"))["total_peso"] or 0
    total_obtenido = items.aggregate(total_obtenido=Sum("score_obtained"))["total_obtenido"] or 0
    porcentaje = round((total_obtenido / total_peso) * 100, 2) if total_peso > 0 else 0

    context = {
        "evaluation": evaluation,
        "company": company,
        "items": items,
        "total_peso": total_peso,
        "total_obtenido": total_obtenido,
        "porcentaje": porcentaje,
        "status_choices": status_choices,
    }
    return render(request, "sgsst_evaluacion/evaluation_detail.html", context)


# ---------------------------------------------------------------------
# 4) Dashboard de la evaluación (tarjetas + semáforo global)
# ---------------------------------------------------------------------
@login_required
def evaluation_dashboard(request, evaluation_id):
    """
    Dashboard futurista de la evaluación: resumen por dominio (PHVA),
    tarjetas y semáforo global.
    """
    evaluation = get_object_or_404(InitialEvaluation, id=evaluation_id)
    items = evaluation.items.all()

    # Resumen por dominio
    domains = {}
    for item in items:
        dom = item.domain or "SIN DOMINIO"
        if dom not in domains:
            domains[dom] = {"weight": 0, "score": 0}
        domains[dom]["weight"] += item.weight
        domains[dom]["score"] += item.score_obtained

    domain_summary = []
    for dom, data in domains.items():
        pct = round((data["score"] / data["weight"]) * 100, 2) if data["weight"] > 0 else 0
        domain_summary.append(
            {
                "domain": dom,
                "weight": data["weight"],
                "score": data["score"],
                "percentage": pct,
            }
        )

    total_weight = sum(d["weight"] for d in domain_summary)
    total_score = sum(d["score"] for d in domain_summary)
    global_pct = round((total_score / total_weight) * 100, 2) if total_weight else 0

    if global_pct >= 85:
        global_status = "ALTO"
        global_class = "badge-high"
    elif global_pct >= 60:
        global_status = "MEDIO"
        global_class = "badge-medium"
    else:
        global_status = "BAJO"
        global_class = "badge-low"

    context = {
        "evaluation": evaluation,
        "domain_summary": domain_summary,
        "global_pct": global_pct,
        "global_status": global_status,
        "global_class": global_class,
    }
    return render(request, "sgsst_evaluacion/dashboard.html", context)


# ---------------------------------------------------------------------
# 5) AJAX para actualizar un ítem desde la tabla
# ---------------------------------------------------------------------
@require_POST
@login_required
def update_item_ajax(request, item_id):
    """
    Endpoint AJAX para actualizar un ítem sin recargar la página.
    """
    item = get_object_or_404(EvaluationItem, id=item_id)

    status = request.POST.get("status")
    action = request.POST.get("action")
    responsible = request.POST.get("responsible")
    due_date = request.POST.get("due_date")  # YYYY-MM-DD
    evidence = request.POST.get("evidence")
    score = request.POST.get("score")

    if status:
        item.status = status

    # Si se envía score manual, lo usamos. Si no, lo calculamos por estado.
    if score is not None and score != "":
        try:
            item.score_obtained = float(score)
        except ValueError:
            pass
    else:
        if status == "CUMPLE":
            item.score_obtained = 4
        elif status == "PARCIAL":
            item.score_obtained = 2
        else:
            item.score_obtained = 0

    if action is not None:
        item.action = action

    if responsible is not None:
        item.responsible = responsible

    if evidence is not None:
        item.evidence = evidence

    if due_date:
        from datetime import datetime

        try:
            item.due_date = datetime.strptime(due_date, "%Y-%m-%d").date()
        except ValueError:
            pass

    item.save()

    return JsonResponse(
        {
            "ok": True,
            "item_id": item.id,
            "status": item.status,
            "score_obtained": item.score_obtained,
        }
    )


# ---------------------------------------------------------------------
# 6) Utilidad genérica para PDF (xhtml2pdf)
# ---------------------------------------------------------------------
def render_to_pdf(template_src, context_dict=None):
    if context_dict is None:
        context_dict = {}
    template = get_template(template_src)
    html = template.render(context_dict)

    result = io.BytesIO()
    pdf = pisa.pisaDocument(
        io.BytesIO(html.encode("UTF-8")),
        dest=result,
        encoding="UTF-8",
    )
    if not pdf.err:
        return result.getvalue()
    return None


# ---------------------------------------------------------------------
# 7) Exportar evaluación por empresa (vista “tipo PDF” para imprimir)
# ---------------------------------------------------------------------
@login_required
def export_evaluation_pdf(request, evaluation_id):
    """
    Vista HTML tipo 'PDF' para la evaluación por empresa.
    (Se imprime / guarda como PDF desde el navegador).
    """
    evaluation = get_object_or_404(InitialEvaluation, pk=evaluation_id)
    
    # Usamos el related_name="items" del modelo EvaluationItem
    items = (
        evaluation.items.all()
        .order_by("domain", "component", "numeral")
    )

    # Totales
    total_obtenido = (
        items.aggregate(total_obtenido=Sum("score_obtained"))["total_obtenido"] or 0
    )
    total_posible = (
        items.aggregate(total_posible=Sum("weight"))["total_posible"] or 0
    )
    porcentaje_cumplimiento = (
        (total_obtenido / total_posible) * 100 if total_posible > 0 else 0
    )

    # Semáforo global
    if porcentaje_cumplimiento >= 85:
        nivel_cumplimiento = "Alto"
        nivel_class = "badge-high"
        nivel_text = "Cumplimiento alto de los estándares mínimos del SG-SST."
    elif porcentaje_cumplimiento >= 60:
        nivel_cumplimiento = "Medio"
        nivel_class = "badge-medium"
        nivel_text = "Cumplimiento medio. Requiere acciones de mejora priorizadas."
    else:
        nivel_cumplimiento = "Bajo"
        nivel_class = "badge-low"
        nivel_text = "Cumplimiento crítico. Se recomienda un plan de acción inmediato."

    contexto = {
        "evaluation": evaluation,
        "items": items,
        "total_obtenido": total_obtenido,
        "total_posible": total_posible,
        "porcentaje_cumplimiento": round(porcentaje_cumplimiento, 2),
        "plantilla_label": "Estándares mínimos – 60 ítems",
        "nivel_cumplimiento": nivel_cumplimiento,
        "nivel_class": nivel_class,
        "nivel_text": nivel_text,
    }

    return render(request, "sgsst_evaluacion/pdf_evaluation.html", contexto)


# ---------------------------------------------------------------------
# 8) Plan de acción – versión HTML (para imprimir/guardar desde navegador)
# ---------------------------------------------------------------------
@login_required
def export_plan_accion_pdf(request, evaluation_id):
    """
    Versión HTML del plan de acción. Luego podemos filtrar solo
    NO_CUMPLE / PARCIAL y aplicar semáforos.
    """
    evaluation = get_object_or_404(InitialEvaluation, pk=evaluation_id)

    items = (
        evaluation.items.all()
        .order_by("domain", "component", "numeral")
    )

    contexto = {
        "evaluation": evaluation,
        "items": items,
    }

    return render(request, "sgsst_evaluacion/pdf_plan_accion.html", contexto)


# ---------------------------------------------------------------------
# 9) Plan de acción – versión PDF descargable (adjunto)
# ---------------------------------------------------------------------
@login_required
def export_action_plan_pdf(request, evaluation_id):
    """
    Genera un PDF descargable con los ítems que requieren acciones
    (NO CUMPLE / PARCIAL).
    """
    evaluation = get_object_or_404(InitialEvaluation, id=evaluation_id)

    estados_accion = ["NO_CUMPLE", "PARCIAL"]

    items = EvaluationItem.objects.filter(
        evaluation=evaluation,
        status__in=estados_accion,
    ).order_by("domain", "component", "numeral")

    context = {
        "evaluation": evaluation,
        "items": items,
    }

    pdf_bytes = render_to_pdf("sgsst_evaluacion/pdf_plan_accion.html", context)

    if pdf_bytes is None:
        return HttpResponse("Error al generar el PDF de plan de acción", status=500)

    filename = f"Plan_Accion_SGSST_{evaluation.company.name}.pdf".replace(" ", "_")
    response = HttpResponse(pdf_bytes, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response

def evaluation_template_pdf(request):
    """
    Genera PDF de la PLANTILLA BASE (estándares mínimos) usando xhtml2pdf.
    Sólo toma ítems donde evaluation es NULL.
    """
    items = (
        EvaluationItem.objects
        .filter(evaluation__isnull=True)
        .order_by("domain", "component", "numeral")
    )

    total_items = items.count()
    total_weight = items.aggregate(total_weight=Sum("weight"))["total_weight"] or 0

    context = {
        "items": items,
        "total_items": total_items,
        "total_weight": total_weight,
    }

    html = render_to_string(
        "sgsst_evaluacion/evaluation_template_pdf.html",
        context
    )

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = (
        'attachment; filename="Plantilla_Evaluacion_Inicial_SGSST_Sinergia.pdf"'
    )

    pisa_status = pisa.CreatePDF(html, dest=response)

    if pisa_status.err:
        return HttpResponse("Error al generar PDF de plantilla", status=500)

    return response
# ---------------------------------------------------------------------
# 10) Plantilla base – dashboard de solo lectura
# ---------------------------------------------------------------------
def evaluation_template_dashboard(request):
    """
    Vista de solo lectura para ver la plantilla base de evaluación inicial
    (ítems cargados desde estandares_minimos.xlsx).
    """
    items = (
        EvaluationItem.objects
        .filter(evaluation__isnull=True)
        .order_by("domain", "component", "numeral")
    )

    context = {
        "items": items,
        "total_items": items.count(),
    }
    return render(
        request,
        "sgsst_evaluacion/evaluation_template_dashboard.html",
        context,
    )


# ---------------------------------------------------------------------
# 11) Plantilla base – vista tipo PDF (se imprime / guarda desde navegador)
# ---------------------------------------------------------------------
def export_template_pdf(request):
    """
    Vista HTML para mostrar la plantilla de evaluación inicial en formato
    listo para imprimir / guardar como PDF desde el navegador.
    """
    items = (
        EvaluationItem.objects
        .filter(evaluation__isnull=True)
        .order_by("domain", "component", "numeral")
    )

    total_items = items.count()
    total_weight = items.aggregate(total_weight=Sum("weight"))["total_weight"] or 0
    total_obtenido = items.aggregate(total_obtenido=Sum("score_obtained"))["total_obtenido"] or 0

    if total_weight > 0:
        porcentaje_total = round((total_obtenido / total_weight) * 100, 2)
    else:
        porcentaje_total = 0

    if porcentaje_total >= 90:
        nivel_label = "Aceptable"
        nivel_color = "success"
    elif porcentaje_total >= 60:
        nivel_label = "Moderadamente aceptable"
        nivel_color = "warning"
    else:
        nivel_label = "Crítico"
        nivel_color = "danger"

    contexto = {
        "items": items,
        "total_items": total_items,
        "total_weight": total_weight,
        "total_obtenido": total_obtenido,
        "porcentaje_total": porcentaje_total,
        "nivel_label": nivel_label,
        "nivel_color": nivel_color,
    }

    return render(request, "sgsst_evaluacion/evaluation_template_pdf.html", contexto)


# ---------------------------------------------------------------------
# (Opcional) Listar ítems de la plantilla en crudo
# ---------------------------------------------------------------------
@login_required
def template_items_list(request):
    """
    Vista simple para ver los ítems de la plantilla de evaluación inicial
    (los que cargamos desde estandares_minimos.xlsx).
    """
    items = EvaluationItem.objects.filter(evaluation__isnull=True).order_by(
        "domain", "component", "numeral"
    )
    return render(
        request,
        "sgsst_evaluacion/template_items_list.html",
        {"items": items},
    )
