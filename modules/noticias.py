import requests
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("NEW_API_KEY")

CATEGORIAS_VALIDAS = [
    "business", "entertainment", "general",
    "health", "science", "sports", "technology"
]

def obtener_noticias(categoria: str = "general", pais: str = "us") -> str:
    categoria = categoria.lower()

    if categoria not in CATEGORIAS_VALIDAS:

        return (
            f"Categoria inválida, usá una de estas\n"
            f"{', '.join(CATEGORIAS_VALIDAS)}"
        )

    url = "https://newsapi.org/v2/top-headlines"
    params = {
        "category": categoria,
        "country": pais,
        "apikey": API_KEY,
        "pageSize": 5
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()

        if response.status_code != 200:
            return f"No pude obtener noticias: {data.get('message, error desconocido')}"

        articulos = data.get("articles", [])

        if not articulos:
            return f"No encontré noticias de la categoria '{categoria}' en este momento."

        lineas = [f"Titulares - {categoria.title()}:\n"]
        for i, articulo in enumerate(articulos, start=1):
            titulo = articulo.get("title", "Sin titulo")
            fuente = articulo.get("source", {}).get("name", "Desconocida")
            lineas.append(f"{i}. {titulo}\n 📍 {fuente}")

        return "\n\n".join(lineas)
    except Exception as e:
        return f"Ocurrió un error al consultar las noticias: {e}"