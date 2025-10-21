"""
Web Scraper - VisitCali.travel
===============================

Extrae información actualizada de eventos culturales desde VisitCali.travel

FASE 3.2: Scraping de eventos en tiempo real
- Obtiene eventos culturales actuales
- Cache de 1 hora para no sobrecargar el servidor
- Fallback a eventos hardcoded si falla el scraping

IMPORTANTE:
- Respetar robots.txt del sitio
- No hacer requests muy frecuentes (usar cache)
- Manejar errores gracefully (timeout, conexión)
"""

import httpx
from bs4 import BeautifulSoup
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import asyncio

# Logger
logger = logging.getLogger(__name__)

# Cache de eventos (se actualiza cada 1 hora)
_eventos_cache = None
_cache_timestamp = None
CACHE_DURATION = timedelta(hours=1)


async def scrape_eventos_visitcali() -> List[Dict]:
    """
    Hace scraping de eventos en VisitCali.travel

    ESTRATEGIA:
    1. Intentar obtener eventos de la página principal
    2. Si falla, intentar página de agenda/eventos
    3. Si todo falla, retornar lista vacía (usar fallback)

    Returns:
        Lista de eventos con estructura:
        {
            'nombre': str,
            'fecha': str,
            'descripcion': str,
            'lugar': str (opcional),
            'url': str (opcional)
        }
    """
    eventos = []

    # URLs específicas de VisitCali a intentar
    urls_to_try = [
        "https://www.visitcali.co/agenda",  # Agenda semanal
        "https://www.visitcali.co/eventos",  # Página de eventos
        "https://www.visitcali.co/category/eventos",  # Categoría eventos
        "https://www.visitcali.co/",  # Homepage como fallback
    ]

    # Configuración de httpx
    headers = {
        'User-Agent': 'Mozilla/5.0 (compatible; CaliTurismoBot/1.0; +https://t.me/CaliTurismoAgentbot)',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'es-ES,es;q=0.9,en;q=0.8',
    }

    async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
        for url in urls_to_try:
            try:
                logger.info(f"Intentando scraping de: {url}")
                response = await client.get(url, headers=headers)

                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'lxml')

                    # ESTRATEGIA 1: Buscar secciones de eventos
                    # Buscar por clases comunes de eventos
                    eventos_extraidos = _extraer_eventos_de_soup(soup, url)

                    if eventos_extraidos:
                        eventos.extend(eventos_extraidos)
                        logger.info(f"Scraped {len(eventos_extraidos)} eventos de {url}")
                        break  # Éxito, no intentar más URLs

            except httpx.TimeoutException:
                logger.warning(f"Timeout al acceder a {url}")
                continue
            except httpx.RequestError as e:
                logger.warning(f"Error de conexión a {url}: {e}")
                continue
            except Exception as e:
                logger.error(f"Error inesperado scrapeando {url}: {e}")
                continue

    return eventos


def _extraer_eventos_de_soup(soup: BeautifulSoup, base_url: str) -> List[Dict]:
    """
    Extrae eventos del HTML parseado.

    ESTRATEGIA:
    - Buscar elementos con clases que contengan 'event', 'evento', 'agenda'
    - Buscar estructuras comunes de cards/tarjetas
    - Extraer título, fecha, descripción
    """
    eventos = []

    # Estrategia 1: Buscar por clases de eventos
    # Selectores específicos para VisitCali (WordPress)
    selectores = [
        # WordPress típico
        'article',  # Posts de WordPress
        '.post',
        '.entry',
        '.blog-post',
        # Eventos específicos
        'div[class*="event"]',
        'div[class*="evento"]',
        'article[class*="event"]',
        'div[class*="agenda"]',
        'div[class*="card"]',
        '.event-item',
        '.evento-item',
        '.agenda-item',
        # Tribe Events (plugin común)
        '.tribe-events-list-event',
        '.type-tribe_events',
    ]

    for selector in selectores:
        elementos = soup.select(selector)

        for elemento in elementos[:10]:  # Limitar a 10 eventos por seguridad
            try:
                # Extraer título
                titulo = None
                titulo_tags = elemento.select('h1, h2, h3, h4, h5, .title, .titulo, .event-title, .entry-title, .post-title, a.titulo')
                if titulo_tags:
                    titulo = titulo_tags[0].get_text(strip=True)

                # Si no hay título, intentar con el primer link
                if not titulo:
                    link_tags = elemento.select('a')
                    if link_tags:
                        titulo = link_tags[0].get_text(strip=True)

                # Extraer fecha
                fecha = None
                fecha_tags = elemento.select('.date, .fecha, time, [class*="date"], .event-date, .post-date, [datetime]')
                if fecha_tags:
                    fecha = fecha_tags[0].get_text(strip=True)
                    # Si tiene atributo datetime, usarlo
                    if not fecha and fecha_tags[0].get('datetime'):
                        fecha = fecha_tags[0].get('datetime')

                # Extraer descripción
                descripcion = None
                desc_tags = elemento.select('p, .description, .descripcion, .excerpt')
                if desc_tags:
                    descripcion = desc_tags[0].get_text(strip=True)[:200]  # Limitar longitud

                # Extraer URL
                url = None
                link_tags = elemento.select('a[href]')
                if link_tags:
                    href = link_tags[0].get('href')
                    # Convertir a URL absoluta si es relativa
                    if href and href.startswith('/'):
                        url = f"{base_url.rstrip('/')}{href}"
                    elif href and href.startswith('http'):
                        url = href

                # Solo agregar si al menos tiene título
                if titulo:
                    evento = {
                        'nombre': titulo,
                        'fecha': fecha or 'Fecha por confirmar',
                        'descripcion': descripcion or 'Más información en VisitCali.travel',
                        'url': url,
                        'fuente': 'VisitCali.travel'
                    }
                    eventos.append(evento)

            except Exception as e:
                logger.warning(f"Error extrayendo evento individual: {e}")
                continue

    # Si no encontró eventos con los selectores, intentar estrategia alternativa
    if not eventos:
        eventos = _extraer_eventos_fallback(soup, base_url)

    return eventos


def _extraer_eventos_fallback(soup: BeautifulSoup, base_url: str) -> List[Dict]:
    """
    Estrategia de fallback: buscar cualquier contenido que parezca un evento.
    """
    eventos = []

    # Buscar todos los headings y ver si parecen eventos
    headings = soup.select('h2, h3, h4')

    for heading in headings[:5]:  # Solo primeros 5
        texto = heading.get_text(strip=True)

        # Filtrar headings que no parezcan eventos
        palabras_evento = ['festival', 'feria', 'concierto', 'show', 'exposición',
                          'evento', 'celebración', 'muestra', 'presentación']

        if any(palabra in texto.lower() for palabra in palabras_evento):
            # Buscar descripción en el siguiente párrafo
            next_p = heading.find_next('p')
            descripcion = next_p.get_text(strip=True)[:200] if next_p else ""

            eventos.append({
                'nombre': texto,
                'fecha': 'Consultar en VisitCali.travel',
                'descripcion': descripcion,
                'url': base_url,
                'fuente': 'VisitCali.travel (extracción básica)'
            })

    return eventos


async def get_eventos_actualizados(force_refresh: bool = False) -> List[Dict]:
    """
    Obtiene eventos actualizados con sistema de cache.

    Args:
        force_refresh: Si True, ignora cache y hace scraping nuevo

    Returns:
        Lista de eventos. Si el scraping falla, retorna lista vacía
        (el llamador debe usar fallback a eventos hardcoded)
    """
    global _eventos_cache, _cache_timestamp

    # Verificar si hay cache válido
    if not force_refresh and _eventos_cache is not None and _cache_timestamp is not None:
        tiempo_desde_cache = datetime.now() - _cache_timestamp
        if tiempo_desde_cache < CACHE_DURATION:
            logger.info(f"Usando eventos del cache ({tiempo_desde_cache.seconds}s de antigüedad)")
            return _eventos_cache

    # Cache expirado o no existe, hacer scraping
    logger.info("Cache expirado o no existe, haciendo scraping de VisitCali...")

    try:
        eventos = await scrape_eventos_visitcali()

        if eventos:
            # Actualizar cache
            _eventos_cache = eventos
            _cache_timestamp = datetime.now()
            logger.info(f"Cache actualizado con {len(eventos)} eventos")
            return eventos
        else:
            logger.warning("Scraping no encontró eventos")
            return []

    except Exception as e:
        logger.error(f"Error en get_eventos_actualizados: {e}", exc_info=True)
        return []


def formatear_eventos_para_gemini(eventos: List[Dict]) -> str:
    """
    Formatea la lista de eventos para incluir en el contexto de Gemini.

    Args:
        eventos: Lista de diccionarios de eventos

    Returns:
        String formateado con eventos listos para Gemini
    """
    if not eventos:
        return ""

    lineas = ["=== EVENTOS CULTURALES ACTUALES (VisitCali.travel) ===\n"]

    for i, evento in enumerate(eventos[:5], 1):  # Max 5 eventos
        lineas.append(f"{i}. {evento['nombre']}")
        lineas.append(f"   📅 {evento['fecha']}")
        if evento.get('descripcion'):
            lineas.append(f"   📝 {evento['descripcion']}")
        if evento.get('url'):
            lineas.append(f"   🔗 Más info: {evento['url']}")
        lineas.append("")

    lineas.append("💡 Fuente: VisitCali.travel (actualizado recientemente)\n")

    return "\n".join(lineas)


# ============================================================================
# FUNCIÓN PRINCIPAL PARA USAR EN KNOWLEDGE BASE
# ============================================================================

async def obtener_contexto_eventos() -> str:
    """
    Función principal que obtiene y formatea eventos para el contexto de Gemini.

    Usa cache inteligente y fallback a eventos hardcoded si falla.

    Returns:
        String con eventos formateados, o string vacío si no hay eventos
    """
    try:
        # Intentar obtener eventos actualizados
        eventos_scraped = await get_eventos_actualizados()

        if eventos_scraped:
            return formatear_eventos_para_gemini(eventos_scraped)
        else:
            # No se pudieron scrapeear eventos
            logger.info("No se obtuvieron eventos del scraping, usando fallback")
            return ""

    except Exception as e:
        logger.error(f"Error obteniendo contexto de eventos: {e}")
        return ""


# ============================================================================
# FUNCIÓN DE TESTING (para desarrollo)
# ============================================================================

async def test_scraper():
    """
    Función de prueba para verificar que el scraper funciona.
    Ejecutar: python3 scraper_visitcali.py
    """
    print("🔍 Probando scraper de VisitCali.travel...\n")

    eventos = await get_eventos_actualizados(force_refresh=True)

    if eventos:
        print(f"✅ Se encontraron {len(eventos)} eventos:\n")
        for i, evento in enumerate(eventos, 1):
            print(f"{i}. {evento['nombre']}")
            print(f"   Fecha: {evento['fecha']}")
            print(f"   Descripción: {evento.get('descripcion', 'N/A')[:100]}...")
            if evento.get('url'):
                print(f"   URL: {evento['url']}")
            print()
    else:
        print("❌ No se encontraron eventos")
        print("Esto es normal si VisitCali.travel cambió su estructura HTML")
        print("El bot usará eventos hardcoded como fallback")


if __name__ == "__main__":
    # Ejecutar test si se corre directamente
    asyncio.run(test_scraper())
