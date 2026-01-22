import os
import sys
from pathlib import Path
import pandas as pd

# ---------------------------------------------
# 🔧 CONFIGURACIÓN DJANGO
# ---------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent.parent

if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
django.setup()

from apps.sgsst_evaluacion.models import EvaluationItem


# ---------------------------------------------
# 📄 RUTA DEL ARCHIVO EXCEL (ajusta si lo moviste)
# ---------------------------------------------
EXCEL_PATH = BASE_DIR / "estandares_minimos_60_semaforo.xlsx"


# ---------------------------------------------
# 📘 LEER EXCEL Y EXTRAER ÍTEMS
# ---------------------------------------------
def extract_items_from_excel():
    print(f"Leyendo Excel desde: {EXCEL_PATH}")

    if not EXCEL_PATH.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {EXCEL_PATH}")

    df = pd.read_excel(EXCEL_PATH)

    print("Columnas detectadas en el Excel:")
    print(df.columns.tolist())
    
    items = []
    for idx, row in df.iterrows():
        items.append(
            {
                "domain": row.get("Dominio", ""),
                "component": row.get("Componente", ""),
                "numeral": str(row.get("Numeral", "")).strip(),
                "requirement": row.get("Requisito", ""),
                "legal_basis": row.get("Soporte Legal", ""),
                "weight": float(row.get("Peso", 0)),
            }
        )

    print(f"Ítems extraídos: {len(items)}")
    return items


# ---------------------------------------------
# 🗃️ CARGAR ÍTEMS A LA BASE DE DATOS
# ---------------------------------------------
def load_items_to_db():
    print("=== INICIANDO CARGA DE PLANTILLA BASE SG-SST ===")

    items = extract_items_from_excel()

    # Limpiar plantilla (solo los items SIN evaluación asociada)
    deleted = EvaluationItem.objects.filter(evaluation__isnull=True).delete()
    print(f"Ítems plantilla anteriores eliminados: {deleted}")

    # Insertar nuevos
    objects = []
    for item in items:
        objects.append(
            EvaluationItem(
                evaluation=None,
                domain=item["domain"],
                component=item["component"],
                numeral=item["numeral"],
                requirement=item["requirement"],
                legal_basis=item["legal_basis"],
                weight=item["weight"],
                status="NO_CUMPLE",
                score_obtained=0,
            )
        )

    EvaluationItem.objects.bulk_create(objects)

    print(f"Ítems cargados a la BD: {len(objects)}")
    print("=== CARGA FINALIZADA CON ÉXITO ===")


# ---------------------------------------------
# 🚀 EJECUCIÓN
# ---------------------------------------------
if __name__ == "__main__":
    load_items_to_db()
