# Preprocesamiento para RAG - versión alternativa
import json
import os
import re
from typing import List, Dict, Union

import pandas as pd
import numpy as np


INPUT_FILE = "data/raw/productos_dia.json"
OUTPUT_FOLDER = "data/clean"
OUTPUT_CSV = os.path.join(OUTPUT_FOLDER, "dataset_final.csv")
OUTPUT_JSON = os.path.join(OUTPUT_FOLDER, "dataset_final.json")


def to_float(valor):
    """Convierte cualquier texto con números a float."""
    if valor is None:
        return np.nan

    if isinstance(valor, (int, float)):
        return float(valor)

    valor = str(valor).lower().replace(",", ".").strip()
    encontrado = re.search(r"\d+(\.\d+)?", valor)

    if encontrado:
        try:
            return float(encontrado.group())
        except:
            return np.nan

    return np.nan


def escalar_min_max(serie):
    """Escalado estándar 0-1."""
    minimo = serie.min()
    maximo = serie.max()

    if pd.isna(minimo) or pd.isna(maximo) or minimo == maximo:
        return pd.Series([0.5] * len(serie), index=serie.index)

    return (serie - minimo) / (maximo - minimo)


def escalar_invertido(serie):
    """Escalado inverso (precio bajo = mejor)."""
    return 1 - escalar_min_max(serie)


def score_saludable(fila):
    """Cálculo alternativo de calidad nutricional."""
    prot = fila.get("proteinas", 0) or 0
    carb = fila.get("carbohidratos", 0) or 0
    fat = fila.get("grasas", 0) or 0
    fib = fila.get("fibra", 0) or 0
    kcal = fila.get("kcal", 0) or 0

    puntuacion = (
        prot * 3.5
        + fib * 2.5
        - fat * 1.2
        - carb * 0.4
        - kcal * 0.015
    )

    return round(puntuacion, 3)


def leer_fuente(data: Union[str, List[Dict]]) -> List[Dict]:
    """Carga flexible (ruta o lista)."""
    if isinstance(data, str):
        with open(data, encoding="utf-8") as f:
            return json.load(f)
    return data


def transformar_dataset(data: Union[str, List[Dict]] = INPUT_FILE) -> pd.DataFrame:
    productos = leer_fuente(data)

    registros = []

    for item in productos:
        nutri = item.get("valores_nutricionales_100_g", {})

        registros.append({
            "nombre": item.get("titulo", ""),
            "precio": item.get("precio_total", np.nan),
            "proteinas": to_float(nutri.get("proteinas")),
            "carbohidratos": to_float(nutri.get("hidratos")),
            "grasas": to_float(nutri.get("grasas")),
            "fibra": to_float(nutri.get("fibra")),
            "kcal": to_float(nutri.get("energia")),
            "info": item.get("descripcion", ""),
            "categoria": ", ".join(item.get("categorias", [])),
            "fuente": item.get("origen", ""),
            "link": item.get("url", ""),
        })

    df = pd.DataFrame(registros)

    if df.empty:
        raise Exception("Dataset vacío tras la carga.")

  
    columnas_texto = ["nombre", "info", "categoria", "fuente", "link"]
    for col in columnas_texto:
        df[col] = df[col].fillna("").astype(str).str.strip().str.lower()

    # eliminar duplicados
    df = df.drop_duplicates(subset=["nombre", "precio"]).copy()

    # asegurar tipo numérico
    num_cols = ["precio", "proteinas", "carbohidratos", "grasas", "fibra", "kcal"]
    df[num_cols] = df[num_cols].apply(pd.to_numeric, errors="coerce")

    # eliminar filas inválidas
    df = df.dropna(subset=["nombre", "precio", "proteinas", "carbohidratos", "grasas"])

    # rellenar opcionales
    df["fibra"] = df["fibra"].fillna(0)
    df["kcal"] = df["kcal"].fillna(0)


    df["texto_rag"] = (
        df["nombre"] + " "
        + df["info"] + " "
        + df["categoria"]
    ).str.strip()

    df = df[df["texto_rag"] != ""]

    df["precio_score"] = escalar_invertido(df["precio"]).round(4)
    df["proteina_score"] = escalar_min_max(df["proteinas"]).round(4)


    df["health_score"] = df.apply(score_saludable, axis=1)


    df = df[[
        "nombre",
        "precio",
        "proteinas",
        "carbohidratos",
        "grasas",
        "fibra",
        "kcal",
        "texto_rag",
        "precio_score",
        "proteina_score",
        "health_score",
        "categoria",
        "info",
        "fuente",
        "link"
    ]].reset_index(drop=True)


    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8")
    df.to_json(OUTPUT_JSON, orient="records", indent=4, force_ascii=False)

    print(f"CSV generado en: {OUTPUT_CSV}")
    print(f"JSON generado en: {OUTPUT_JSON}")
    print(f"Filas finales: {len(df)}")

    return df


if __name__ == "__main__":
    transformar_dataset()