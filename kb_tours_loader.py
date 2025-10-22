"""
Cargador de bases de conocimiento de tours y valoraciones
- lighthouse_tours.json: Tours y actividades de Lighthouse Tours Cali
- tripadvisor.json: Valoraciones y reseñas de TripAdvisor
"""

import json
import logging
from typing import Dict, List, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

# Rutas a los archivos JSON
LIGHTHOUSE_TOURS_FILE = Path(__file__).parent / "lighthouse_tours.json"
TRIPADVISOR_FILE = Path(__file__).parent / "tripadvisor.json"

# Cache en memoria
_lighthouse_tours = None
_tripadvisor_data = None


def cargar_lighthouse_tours() -> List[Dict]:
    """
    Carga tours de Lighthouse Tours Cali

    Returns:
        Lista de tours con título, precio, descripción, duración
    """
    global _lighthouse_tours

    if _lighthouse_tours is not None:
        return _lighthouse_tours

    try:
        with open(LIGHTHOUSE_TOURS_FILE, 'r', encoding='utf-8') as f:
            _lighthouse_tours = json.load(f)

        logger.info(f"Lighthouse Tours cargados: {len(_lighthouse_tours)} tours")
        return _lighthouse_tours

    except FileNotFoundError:
        logger.warning(f"Archivo {LIGHTHOUSE_TOURS_FILE} no encontrado")
        return []
    except Exception as e:
        logger.error(f"Error cargando lighthouse tours: {e}")
        return []


def cargar_tripadvisor() -> List[Dict]:
    """
    Carga valoraciones de TripAdvisor

    Returns:
        Lista de atracciones con nombre, rating, descripción, reviews
    """
    global _tripadvisor_data

    if _tripadvisor_data is not None:
        return _tripadvisor_data

    try:
        with open(TRIPADVISOR_FILE, 'r', encoding='utf-8') as f:
            _tripadvisor_data = json.load(f)

        logger.info(f"TripAdvisor cargado: {len(_tripadvisor_data)} lugares")
        return _tripadvisor_data

    except FileNotFoundError:
        logger.warning(f"Archivo {TRIPADVISOR_FILE} no encontrado")
        return []
    except Exception as e:
        logger.error(f"Error cargando tripadvisor: {e}")
        return []


def buscar_tours(query: str, max_results: int = 5) -> List[Dict]:
    """
    Busca tours relevantes según la consulta del usuario

    Args:
        query: Consulta del usuario (ej: "food tour", "narcos", "city tour")
        max_results: Número máximo de resultados

    Returns:
        Lista de tours que coinciden con la búsqueda
    """
    tours = cargar_lighthouse_tours()

    if not tours:
        return []

    query_lower = query.lower()
    results = []

    for tour in tours:
        titulo = tour.get('titulo', '').lower()
        descripcion = tour.get('descripcion', '').lower()

        # Buscar coincidencias en título o descripción
        if query_lower in titulo or query_lower in descripcion:
            results.append(tour)

    return results[:max_results]


def buscar_lugar_tripadvisor(query: str, max_results: int = 3) -> List[Dict]:
    """
    Busca lugares en TripAdvisor según la consulta

    Args:
        query: Consulta del usuario (ej: "museo", "parque", "restaurante")
        max_results: Número máximo de resultados

    Returns:
        Lista de lugares con valoraciones
    """
    lugares = cargar_tripadvisor()

    if not lugares:
        return []

    query_lower = query.lower()
    results = []

    for lugar in lugares:
        nombre = lugar.get('name', '').lower()
        descripcion = lugar.get('description', '').lower()

        # Buscar coincidencias
        if query_lower in nombre or query_lower in descripcion:
            results.append(lugar)

    # Ordenar por rating (mayor a menor)
    results.sort(key=lambda x: x.get('rating', 0), reverse=True)

    return results[:max_results]


def obtener_mejores_tours(top_n: int = 5) -> List[Dict]:
    """
    Obtiene los tours disponibles

    Args:
        top_n: Número de tours a retornar

    Returns:
        Lista de tours
    """
    tours = cargar_lighthouse_tours()
    return tours[:top_n]


def obtener_mejores_valorados(top_n: int = 5) -> List[Dict]:
    """
    Obtiene los lugares mejor valorados de TripAdvisor

    Args:
        top_n: Número de lugares a retornar

    Returns:
        Lista de lugares ordenados por rating
    """
    lugares = cargar_tripadvisor()

    # Filtrar solo los que tienen rating
    con_rating = [l for l in lugares if l.get('rating')]

    # Ordenar por rating
    con_rating.sort(key=lambda x: x.get('rating', 0), reverse=True)

    return con_rating[:top_n]


def generar_contexto_tours(query: str = '', max_tours: int = 3) -> str:
    """
    Genera contexto formateado sobre tours para el bot

    Args:
        query: Consulta del usuario (opcional)
        max_tours: Número máximo de tours a incluir

    Returns:
        String con información de tours formateada
    """
    contexto = ""

    # Si hay query específica, buscar tours relevantes
    if query:
        tours_relevantes = buscar_tours(query, max_results=max_tours)
    else:
        tours_relevantes = obtener_mejores_tours(top_n=max_tours)

    if tours_relevantes:
        contexto += "TOURS DISPONIBLES EN CALI (Lighthouse Tours):\n\n"

        for tour in tours_relevantes:
            contexto += f"🎫 {tour.get('titulo', 'Tour')}\n"

            precio = tour.get('precio', 'N/A')
            if precio != 'N/A':
                contexto += f"   💰 Precio: {precio}\n"

            duracion = tour.get('duracion', 'No especificada')
            if duracion != 'No especificada':
                contexto += f"   ⏱️ Duración: {duracion}\n"

            descripcion = tour.get('descripcion', '')
            if descripcion and descripcion != 'N/A':
                # Limitar descripción a 150 caracteres
                desc_corta = descripcion[:150] + "..." if len(descripcion) > 150 else descripcion
                contexto += f"   📝 {desc_corta}\n"

            url = tour.get('url', '')
            if url:
                contexto += f"   🔗 Más info: {url}\n"

            contexto += "\n"

    return contexto


def generar_contexto_valoraciones(query: str = '', max_lugares: int = 3) -> str:
    """
    Genera contexto formateado sobre valoraciones de TripAdvisor

    Args:
        query: Consulta del usuario (opcional)
        max_lugares: Número máximo de lugares a incluir

    Returns:
        String con valoraciones formateadas
    """
    contexto = ""

    # Si hay query específica, buscar lugares relevantes
    if query:
        lugares_relevantes = buscar_lugar_tripadvisor(query, max_results=max_lugares)
    else:
        lugares_relevantes = obtener_mejores_valorados(top_n=max_lugares)

    if lugares_relevantes:
        contexto += "VALORACIONES DE TRIPADVISOR:\n\n"

        for lugar in lugares_relevantes:
            nombre = lugar.get('name', 'Lugar')
            contexto += f"⭐ {nombre}\n"

            rating = lugar.get('rating')
            if rating:
                estrellas = "★" * int(rating) + "☆" * (5 - int(rating))
                contexto += f"   {estrellas} {rating}/5.0\n"

            descripcion = lugar.get('description', '')
            if descripcion:
                # Limitar descripción a 120 caracteres
                desc_corta = descripcion[:120] + "..." if len(descripcion) > 120 else descripcion
                contexto += f"   📝 {desc_corta}\n"

            ubicacion = lugar.get('locationString', '')
            if ubicacion:
                contexto += f"   📍 {ubicacion}\n"

            photo_count = lugar.get('photoCount', 0)
            if photo_count:
                contexto += f"   📸 {photo_count} fotos\n"

            contexto += "\n"

    return contexto


def generar_contexto_completo(query: str, incluir_tours: bool = True, incluir_valoraciones: bool = True) -> str:
    """
    Genera contexto completo combinando tours y valoraciones

    Args:
        query: Consulta del usuario
        incluir_tours: Si incluir tours de Lighthouse
        incluir_valoraciones: Si incluir valoraciones de TripAdvisor

    Returns:
        String con contexto completo
    """
    contexto_partes = []

    if incluir_tours:
        ctx_tours = generar_contexto_tours(query, max_tours=3)
        if ctx_tours:
            contexto_partes.append(ctx_tours)

    if incluir_valoraciones:
        ctx_val = generar_contexto_valoraciones(query, max_lugares=3)
        if ctx_val:
            contexto_partes.append(ctx_val)

    return "\n".join(contexto_partes) if contexto_partes else ""


def get_stats() -> Dict:
    """
    Obtiene estadísticas de las bases de conocimiento

    Returns:
        Dict con número de tours y lugares
    """
    tours = cargar_lighthouse_tours()
    lugares = cargar_tripadvisor()

    return {
        "lighthouse_tours": len(tours),
        "tripadvisor_lugares": len(lugares),
        "total_items": len(tours) + len(lugares)
    }


# Función de prueba
def main():
    """Función de prueba"""
    print("📚 Probando cargador de bases de conocimiento\n")

    print("1. Estadísticas:")
    stats = get_stats()
    print(f"   Tours disponibles: {stats['lighthouse_tours']}")
    print(f"   Lugares en TripAdvisor: {stats['tripadvisor_lugares']}")
    print(f"   Total items: {stats['total_items']}\n")

    print("2. Mejores tours:")
    tours = obtener_mejores_tours(top_n=3)
    for tour in tours:
        print(f"   - {tour.get('titulo')} ({tour.get('precio')})")

    print("\n3. Lugares mejor valorados:")
    lugares = obtener_mejores_valorados(top_n=3)
    for lugar in lugares:
        print(f"   - {lugar.get('name')} (⭐ {lugar.get('rating')}/5.0)")

    print("\n4. Búsqueda: 'food'")
    tours_food = buscar_tours('food', max_results=2)
    for tour in tours_food:
        print(f"   - {tour.get('titulo')}")

    print("\n5. Contexto completo para 'tour':")
    contexto = generar_contexto_completo('tour', incluir_tours=True, incluir_valoraciones=False)
    print(contexto[:300] + "...")


if __name__ == "__main__":
    main()
