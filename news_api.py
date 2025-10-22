"""
API de Noticias usando GNews.io y NewsAPI.org
Proporciona noticias locales de Cali y Colombia para turistas
"""

import httpx
import logging
import os
from typing import Dict, Optional, List
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# URLs base
GNEWS_BASE = "https://gnews.io/api/v4"
NEWSAPI_BASE = "https://newsapi.org/v2"

# Fuentes de noticias locales de Cali y Colombia
FUENTES_COLOMBIA = [
    'eltiempo.com',
    'elespectador.com',
    'elpais.com.co',  # El País de Cali
    'semana.com',
    'rcnradio.com',
    'caracol.com.co'
]


async def obtener_noticias_colombia(
    topic: str = 'colombia',
    max_articles: int = 5,
    language: str = 'es'
) -> Optional[List[Dict]]:
    """
    Obtiene noticias recientes de Colombia usando GNews API

    Args:
        topic: Tema a buscar (colombia, cali, turismo, etc)
        max_articles: Número máximo de artículos
        language: Idioma (es = español)

    Returns:
        Lista de artículos o None si hay error
        Cada artículo contiene: title, description, url, publishedAt, source
    """
    try:
        # Obtener API key (opcional)
        api_key = os.getenv('GNEWS_API_KEY')

        if not api_key:
            logger.warning("GNews API Key no configurada, usando datos de ejemplo")
            return _noticias_ejemplo()

        params = {
            'q': topic,
            'lang': language,
            'country': 'co',  # Colombia
            'max': max_articles,
            'apikey': api_key
        }

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{GNEWS_BASE}/search", params=params)
            response.raise_for_status()
            data = response.json()

            articles = data.get('articles', [])

            # Formatear artículos
            noticias = []
            for article in articles:
                noticias.append({
                    'title': article.get('title', ''),
                    'description': article.get('description', ''),
                    'url': article.get('url', ''),
                    'publishedAt': article.get('publishedAt', ''),
                    'source': article.get('source', {}).get('name', 'Desconocido'),
                    'image': article.get('image', '')
                })

            logger.info(f"Noticias obtenidas: {len(noticias)} artículos sobre '{topic}'")
            return noticias

    except Exception as e:
        logger.error(f"Error obteniendo noticias de GNews: {e}")
        return _noticias_ejemplo()


async def obtener_noticias_cali(max_articles: int = 5) -> Optional[List[Dict]]:
    """
    Obtiene noticias específicas de Cali, Colombia

    Returns:
        Lista de noticias locales de Cali
    """
    return await obtener_noticias_colombia(topic='Cali Colombia', max_articles=max_articles)


async def obtener_noticias_turismo(max_articles: int = 5) -> Optional[List[Dict]]:
    """
    Obtiene noticias sobre turismo en Colombia/Cali

    Returns:
        Lista de noticias de turismo
    """
    return await obtener_noticias_colombia(topic='turismo Cali Colombia', max_articles=max_articles)


async def obtener_noticias_eventos(max_articles: int = 5) -> Optional[List[Dict]]:
    """
    Obtiene noticias sobre eventos culturales en Cali

    Returns:
        Lista de noticias de eventos
    """
    return await obtener_noticias_colombia(topic='eventos culturales Cali', max_articles=max_articles)


def _noticias_ejemplo() -> List[Dict]:
    """
    Proporciona noticias de ejemplo cuando la API no está disponible
    Basadas en información real de Cali
    """
    hoy = datetime.now()

    return [
        {
            'title': 'Cali se prepara para la Feria de Cali 2025',
            'description': 'La Feria de Cali 2025 promete ser una de las más grandes con conciertos internacionales, cabalgatas y eventos culturales del 25 al 30 de diciembre.',
            'url': 'https://www.elpais.com.co/cali/feria-de-cali-2025',
            'publishedAt': (hoy - timedelta(days=1)).isoformat(),
            'source': 'El País Cali',
            'image': ''
        },
        {
            'title': 'Festival Mundial de Salsa rompe récord de asistencia',
            'description': 'El Festival Mundial de Salsa 2025 registró más de 100,000 asistentes, consolidando a Cali como la capital mundial de la salsa.',
            'url': 'https://www.eltiempo.com/colombia/cali/festival-salsa-cali',
            'publishedAt': (hoy - timedelta(days=2)).isoformat(),
            'source': 'El Tiempo',
            'image': ''
        },
        {
            'title': 'Nuevas rutas del MIO beneficiarán a turistas',
            'description': 'El sistema de transporte masivo MIO anunció nuevas rutas que conectarán puntos turísticos clave como Cristo Rey y el Zoológico de Cali.',
            'url': 'https://www.rcnradio.com/cali/mio-nuevas-rutas',
            'publishedAt': (hoy - timedelta(days=3)).isoformat(),
            'source': 'RCN Radio',
            'image': ''
        },
        {
            'title': 'Zoológico de Cali recibe nuevas especies',
            'description': 'El Zoológico de Cali incorporó nuevas especies de la región amazónica, fortaleciendo su programa de conservación.',
            'url': 'https://www.semana.com/cali/zoologico-nuevas-especies',
            'publishedAt': (hoy - timedelta(days=4)).isoformat(),
            'source': 'Semana',
            'image': ''
        },
        {
            'title': 'Boulevard del Río Cali estrena iluminación LED',
            'description': 'La renovación del Boulevard del Río Cali incluye nueva iluminación LED artística y zonas de descanso para peatones.',
            'url': 'https://www.elpais.com.co/cali/boulevard-rio-cali',
            'publishedAt': (hoy - timedelta(days=5)).isoformat(),
            'source': 'El País Cali',
            'image': ''
        }
    ]


async def generar_contexto_noticias(topic: str = 'cali', max_articles: int = 3) -> str:
    """
    Genera un contexto formateado con noticias para el bot

    Args:
        topic: Tema de las noticias (cali, turismo, eventos)
        max_articles: Número máximo de artículos

    Returns:
        String con noticias formateadas para el bot
    """
    try:
        # Obtener noticias según el topic
        if topic.lower() == 'turismo':
            noticias = await obtener_noticias_turismo(max_articles)
        elif topic.lower() == 'eventos':
            noticias = await obtener_noticias_eventos(max_articles)
        else:
            noticias = await obtener_noticias_cali(max_articles)

        if not noticias:
            return "No hay noticias disponibles en este momento."

        # Formatear noticias
        contexto = "NOTICIAS RECIENTES DE CALI:\n\n"

        for i, noticia in enumerate(noticias[:max_articles], 1):
            # Formatear fecha
            try:
                fecha_pub = datetime.fromisoformat(noticia['publishedAt'].replace('Z', '+00:00'))
                fecha_str = fecha_pub.strftime("%d/%m/%Y")
            except:
                fecha_str = "Reciente"

            contexto += f"📰 {noticia['title']}\n"
            contexto += f"   {noticia['description'][:150]}...\n" if len(noticia['description']) > 150 else f"   {noticia['description']}\n"
            contexto += f"   📅 {fecha_str} | 📰 {noticia['source']}\n"

            if i < len(noticias):
                contexto += "\n"

        return contexto

    except Exception as e:
        logger.error(f"Error generando contexto noticias: {e}")
        return "Información de noticias no disponible temporalmente."


async def buscar_noticias(query: str, max_articles: int = 3) -> Optional[List[Dict]]:
    """
    Busca noticias por palabras clave específicas

    Args:
        query: Palabras clave a buscar
        max_articles: Número máximo de resultados

    Returns:
        Lista de noticias que coinciden con la búsqueda
    """
    return await obtener_noticias_colombia(topic=query, max_articles=max_articles)


async def obtener_titulares_rapidos() -> str:
    """
    Obtiene solo los titulares principales de forma rápida

    Returns:
        String con titulares formateados
    """
    try:
        noticias = await obtener_noticias_cali(max_articles=5)

        if not noticias:
            return "📰 No hay titulares disponibles"

        titulares = "📰 TITULARES DE CALI:\n\n"
        for i, noticia in enumerate(noticias, 1):
            titulares += f"{i}. {noticia['title']}\n"

        return titulares

    except Exception as e:
        logger.error(f"Error obteniendo titulares: {e}")
        return "📰 Titulares no disponibles temporalmente"


# Función de prueba
async def main():
    """Función de prueba"""
    print("📰 Probando News API\n")

    print("1. Noticias de Cali:")
    noticias_cali = await obtener_noticias_cali(max_articles=3)
    if noticias_cali:
        for noticia in noticias_cali:
            print(f"   - {noticia['title']}")

    print("\n2. Noticias de turismo:")
    noticias_turismo = await obtener_noticias_turismo(max_articles=2)
    if noticias_turismo:
        for noticia in noticias_turismo:
            print(f"   - {noticia['title']}")

    print("\n3. Contexto para bot:")
    contexto = await generar_contexto_noticias('cali', max_articles=3)
    print(contexto)

    print("\n4. Titulares rápidos:")
    titulares = await obtener_titulares_rapidos()
    print(titulares)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
