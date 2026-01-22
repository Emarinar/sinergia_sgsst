from pathlib import Path
import pandas as pd

# 👇 Ajusta el nombre si tu archivo se llama distinto
EXCEL_PATH = Path("estandares_minimos.xlsx")
SHEET_NAME = "Autoevaluación estándares mín"


def extract_items():
    print("Leyendo Excel...")

    # Leemos SIN cabecera para trabajar por posiciones (col_0, col_1, etc.)
    df = pd.read_excel(EXCEL_PATH, sheet_name=SHEET_NAME, header=None)

    # Renombramos columnas por posición para que sea más claro
    # col_0 -> Ciclo PHVA (PLANEAR / HACER / VERIFICAR / ACTUAR)
    # col_1 -> Dominio / Bloque (ej: GESTION INTEGRAL...)
    # col_2 -> Subdominio (ej: Política, Evaluación inicial, etc.)
    # col_3 -> Código + nombre del estándar (ej: "1.1.6 Conformación...")
    # col_4 -> Pregunta de evaluación
    # col_5 -> Puntaje máximo del ítem
    # col_6 -> Peso / porcentaje (si aplica)
    num_cols = df.shape[1]
    df.columns = [f"col_{i}" for i in range(num_cols)]

    # Creamos columnas de trabajo legibles
    df["phva_raw"] = df["col_0"]
    df["domain_raw"] = df["col_1"]
    df["component_raw"] = df["col_2"]
    df["item_raw"] = df["col_3"]
    df["question_raw"] = df["col_4"]
    df["max_score_raw"] = df["col_5"]
    df["weight_raw"] = df["col_6"] if "col_6" in df.columns else None

    # Rellenamos hacia abajo el ciclo PHVA y el dominio / componente
    # Solo consideramos como PHVA válido: PLANEAR, HACER, VERIFICAR, ACTUAR
    df["phva_cycle"] = df["phva_raw"].where(
        df["phva_raw"].astype(str).str.upper().isin(["PLANEAR", "HACER", "VERIFICAR", "ACTUAR"])
    )
    df["phva_cycle"] = df["phva_cycle"].ffill()

    df["domain"] = df["domain_raw"].ffill()
    df["component"] = df["component_raw"].ffill()

    # 📌 Filtro: filas que representan ítems reales
    # Son las que tienen algo en col_3 que empieza con número (ej. 1.1.6, 2.3.1, etc.)
    mask_items = df["item_raw"].notna() & df["item_raw"].astype(str).str.match(r"^\d")
    items_df = df[mask_items].copy()

    items = []

    for idx, row in items_df.iterrows():
        raw_item = str(row["item_raw"]).strip()              # "1.1.6 Conformación, vigencia..."
        parts = raw_item.split(" ", 1)
        code = parts[0].strip()                              # "1.1.6"
        name = parts[1].strip() if len(parts) > 1 else ""    # "Conformación, vigencia..."

        question = str(row["question_raw"]).strip() if pd.notna(row["question_raw"]) else ""

        # Puntaje máximo
        try:
            max_score = float(row["max_score_raw"]) if pd.notna(row["max_score_raw"]) else 0.0
        except Exception:
            max_score = 0.0

        # Peso / porcentaje
        weight = None
        if "weight_raw" in row and row["weight_raw"] is not None and pd.notna(row["weight_raw"]):
            try:
                weight = float(row["weight_raw"])
            except Exception:
                weight = None

        phva = str(row["phva_cycle"]).strip().upper() if pd.notna(row["phva_cycle"]) else ""
        domain = str(row["domain"]).strip() if pd.notna(row["domain"]) else ""
        component = str(row["component"]).strip() if pd.notna(row["component"]) else ""

        item_data = {
            "code": code,
            "name": name,
            "question": question,
            "phva_cycle": phva,
            "domain": domain,
            "component": component,
            "max_score": max_score,
            "weight": weight,
        }

        items.append(item_data)

    print(f"Total de ítems cargados desde Excel: {len(items)}")
    return items


if __name__ == "__main__":
    items = extract_items()
    print("RESULTADO:")
    for i, item in enumerate(items[:5], start=1):
        print(f"{i}. {item['code']} - {item['name']}  [{item['phva_cycle']}]")
