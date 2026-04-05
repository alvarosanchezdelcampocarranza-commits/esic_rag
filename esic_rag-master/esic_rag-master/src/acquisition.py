import json
import os
from typing import List, Dict, Optional
import requests
from bs4 import BeautifulSoup
import re
import time


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"
    )
}
BASE_URL = "https://www.dia.es"
CATEGORIAS = {
    "Pollo": "https://www.dia.es/carnes/pollo/c/L2202?_gl=1*uc01rt*_up*MQ..*_gs*MQ..&gclid=Cj0KCQjwp7jOBhDGARIsABe7C4cIRfTxBnWK6cPzl5FEakMvpNKOqeNME_QZbYzH-S3_UFg_FU0Je9waAqZZEALw_wcB&gclsrc=aw.ds&gbraid=0AAAAADdKPtKywHoDFtiLEwydfkZ8msxXI",
    "Vacuno": "https://www.dia.es/carnes/vacuno/c/L2013?_gl=1*19ayzt2*_up*MQ..*_gs*MQ..&gclid=Cj0KCQjwp7jOBhDGARIsABe7C4cIRfTxBnWK6cPzl5FEakMvpNKOqeNME_QZbYzH-S3_UFg_FU0Je9waAqZZEALw_wcB&gclsrc=aw.ds&gbraid=0AAAAADdKPtKywHoDFtiLEwydfkZ8msxXI",
    "Cerdo": "https://www.dia.es/carnes/cerdo/c/L2014?_gl=1*19ayzt2*_up*MQ..*_gs*MQ..&gclid=Cj0KCQjwp7jOBhDGARIsABe7C4cIRfTxBnWK6cPzl5FEakMvpNKOqeNME_QZbYzH-S3_UFg_FU0Je9waAqZZEALw_wcB&gclsrc=aw.ds&gbraid=0AAAAADdKPtKywHoDFtiLEwydfkZ8msxXIhttps://www.dia.es/carnes/cerdo/c/L2014?_gl=1*16ulr*_up*MQ..*_gs*MQ..&gclid=Cj0KCQjwp7jOBhDGARIsABe7C4cIRfTxBnWK6cPzl5FEakMvpNKOqeNME_QZbYzH-S3_UFg_FU0Je9waAqZZEALw_wcB&gclsrc=aw.ds&gbraid=0AAAAADdKPtKywHoDFtiLEwydfkZ8msxXI",
    "Pavo": "https://www.dia.es/carnes/pavo/c/L2015",
    "Hamburguesas": "https://www.dia.es/carnes/hamburguesas-carne-picada-y-albondigas/c/L2017",
    "Yogur natura": "https://www.dia.es/yogures-y-postres/yogures-naturales-y-desnatados/c/L2079",
    "Yogur fresa": "https://www.dia.es/yogures-y-postres/yogures-de-sabores-y-frutas/c/L2081",
    "Kefir": "https://www.dia.es/yogures-y-postres/kefir-y-postres-vegetales/c/L2085",
    "Natillas y flanes": "https://www.dia.es/yogures-y-postres/natillas-flan-y-arroz-con-leche/c/L2088",
    "Pizzas y masas": "https://www.dia.es/congelados/pizzas-y-masas/c/L2131",
    "Azucar y edulcorantes": "https://www.dia.es/azucar-chocolates-y-caramelos/azucar-y-edulcorantes/c/L2060",
    "Miel": "https://www.dia.es/azucar-chocolates-y-caramelos/miel/c/L2061",
    "Preparados postres": "https://www.dia.es/azucar-chocolates-y-caramelos/preparados-para-postres/c/L2077",
    "Chocolates": "https://www.dia.es/azucar-chocolates-y-caramelos/chocolates-y-bombones/c/L2063",
    "Caramelos": "https://www.dia.es/azucar-chocolates-y-caramelos/caramelos-chicles-y-golosinas/c/L2064",
    "Galletas": "https://www.dia.es/galletas-bollos-y-cereales/galletas/c/L2065",
    "Galletas saladas": "https://www.dia.es/galletas-bollos-y-cereales/galletas-saladas/c/L2066",
    "Bollería": "https://www.dia.es/galletas-bollos-y-cereales/bolleria/c/L2067",
    "Cereales": "https://www.dia.es/galletas-bollos-y-cereales/cereales/c/L2068",
    "Tortitas": "https://www.dia.es/galletas-bollos-y-cereales/tortitas/c/L2216",
    "Encurtidos": "https://www.dia.es/aperitivos-y-frutos-secos/encurtidos/c/L2284",
    "Cerveza premium": "https://www.dia.es/cervezas-vinos-y-licores/cervezas-premium-y-especiales/c/L2117",
    "Tinto de verano": "https://www.dia.es/cervezas-vinos-y-licores/tinto-de-verano-y-sangria/c/L2119",
    "Cremas y licores": "https://www.dia.es/cervezas-vinos-y-licores/cremas-licores-y-brandy/c/L2129",
    "Cerveza con limón": "https://www.dia.es/cervezas-vinos-y-licores/cervezas-con-limon/c/L2182",
    "Frutos secos": "https://www.dia.es/aperitivos-y-frutos-secos/frutos-secos/c/L2097",
    "Salsas": "https://www.dia.es/aceites-salsas-y-especias/ketchup-mayonesa-y-mostaza/c/L2050",
    "Aceites": "https://www.dia.es/aceites-salsas-y-especias/aceites/c/L2046",
    "Batidos": "https://www.dia.es/huevos-leche-y-mantequilla/batidos/c/L2053",
    "Helados": "https://www.dia.es/congelados/helados-y-hielo/c/L2130",
    "Tartas y churros": "https://www.dia.es/congelados/tartas-y-churros/c/L2136",
    "Arroces y pastas congelados": "https://www.dia.es/congelados/arroces-y-pasta/c/L2137",
    "Conservas verduras": "https://www.dia.es/verduras/conservas-de-verduras/c/L2026",
}

OUTPUT_PATH = "data/raw/productos_dia.json"
LINKS_PATH = "data/raw/links_dia.json"

def descargar_html(url: str) -> str:
    r = requests.get(url, headers=HEADERS, timeout=20)
    r.raise_for_status()
    return r.text


def normalizar(texto: Optional[str]) -> str:
    if not texto:
        return ""
    return re.sub(r"\s+", " ", texto).strip()


def url_completa(href: str) -> str:
    return href if href.startswith("http") else BASE_URL + href


def buscar_numero(texto: str) -> Optional[float]:
    if not texto:
        return None
    texto = texto.replace(",", ".")
    m = re.search(r"(\d+(?:\.\d+)?)", texto)
    return float(m.group(1)) if m else None



def extraer_links_categoria(url: str) -> List[str]:
    soup = BeautifulSoup(descargar_html(url), "html.parser")
    enlaces = set()
    items = soup.select("a.search-product-card__product-image-link")
    if items:
        for a in items:
            href = a.get("href")
            if href:
                enlaces.add(url_completa(href.strip()))
    else:
        for a in soup.find_all("a", href=True):
            if "/p/" in a["href"]:
                enlaces.add(url_completa(a["href"].strip()))
    return list(enlaces)


def crawlear(max_items: int = 250) -> Dict[str, List[str]]:
    links_por_categoria: Dict[str, List[str]] = {}
    vistos: set = set()
    total = 0

    for cat, url in CATEGORIAS.items():
        if total >= max_items:
            break
        print(f"[CRAWLER] Categoría: {cat}")
        try:
            enlaces = extraer_links_categoria(url)
        except Exception as e:
            print(f"  Error al crawlear {cat}: {e}")
            continue

        nuevos = []
        for link in enlaces:
            if total >= max_items:
                break
            if link in vistos:
                continue
            vistos.add(link)
            nuevos.append(link)
            total += 1

        links_por_categoria[cat] = nuevos
        print(f"  {len(nuevos)} enlaces nuevos  (total acumulado: {total})")
        time.sleep(1)

    os.makedirs(os.path.dirname(LINKS_PATH), exist_ok=True)
    with open(LINKS_PATH, "w", encoding="utf-8") as f:
        json.dump(links_por_categoria, f, indent=4, ensure_ascii=False)

    print(f"\n[CRAWLER] Terminado. {total} enlaces guardados en {LINKS_PATH}\n")
    return links_por_categoria


def obtener_json_producto(soup: BeautifulSoup) -> Dict:
    scripts = soup.find_all("script", type="application/ld+json")
    for s in scripts:
        try:
            contenido = s.string or s.get_text()
            data = json.loads(contenido)
            if isinstance(data, dict):
                if data.get("@type") == "Product":
                    return data
                if "@graph" in data:
                    for item in data["@graph"]:
                        if item.get("@type") == "Product":
                            return item
            if isinstance(data, list):
                for item in data:
                    if item.get("@type") == "Product":
                        return item
        except Exception:
            continue
    return {}


def extraer_nutricion(soup: BeautifulSoup) -> Dict[str, str]:
    texto = soup.get_text("\n", strip=True)
    lineas = [normalizar(x) for x in texto.split("\n") if normalizar(x)]
    claves = {
        "energia": ["energía", "valor energético", "calorías", "kcal", "kj"],
        "proteinas": ["proteínas", "proteinas"],
        "hidratos": ["hidratos de carbono"],
        "grasas": ["grasas"],
        "azucares": ["azúcares"],
        "fibra": ["fibra"],
        "sal": ["sal"],
    }
    resultado = {}
    for i, linea in enumerate(lineas):
        l = linea.lower()
        for key, palabras in claves.items():
            if any(p in l for p in palabras):
                match = re.search(r"(\d+(?:[.,]\d+)?\s*(g|mg|kcal|kj))", l)
                if not match and i + 1 < len(lineas):
                    match = re.search(
                        r"(\d+(?:[.,]\d+)?\s*(g|mg|kcal|kj))",
                        lineas[i + 1].lower(),
                    )
                if match:
                    resultado[key] = match.group(1).replace("gr", "g")
    return resultado


def procesar_producto(url: str, categoria: str) -> Optional[Dict]:
    try:
        soup = BeautifulSoup(descargar_html(url), "html.parser")
        data = obtener_json_producto(soup)

        nombre = normalizar(data.get("name")) if data.get("name") else "Sin nombre"
        descripcion = normalizar(data.get("description"))

        precio = None
        if isinstance(data.get("offers"), dict):
            precio = buscar_numero(str(data["offers"].get("price")))
        if precio is None:
            texto = soup.get_text(" ", strip=True)
            precio = buscar_numero(texto)

        nutricion = extraer_nutricion(soup)

        if not all(k in nutricion for k in ["proteinas", "hidratos", "grasas"]):
            return None
        if precio is None:
            return None

        return {
            "url": url,
            "titulo": nombre,
            "descripcion": descripcion,
            "categorias": [categoria],
            "precio_total": precio,
            "valores_nutricionales_100_g": nutricion,
            "origen": "dia",
        }
    except Exception as e:
        print(f"  Error en {url}: {e}")
        return None


def obtener_datos(links_por_categoria: Dict[str, List[str]]) -> List[Dict]:
    resultados = []

    for cat, enlaces in links_por_categoria.items():
        print(f"[SCRAPER] Categoría: {cat}  ({len(enlaces)} enlaces)")
        for link in enlaces:
            prod = procesar_producto(link, cat)
            if prod:
                resultados.append(prod)
                print(f"  {len(resultados)} -> {prod['titulo']}")
            time.sleep(1)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(resultados, f, indent=4, ensure_ascii=False)

    print(f"\n[SCRAPER] Terminado. {len(resultados)} productos guardados en {OUTPUT_PATH}")
    return resultados


if __name__ == "__main__":
    links_por_categoria = crawlear(max_items=250)
    obtener_datos(links_por_categoria)