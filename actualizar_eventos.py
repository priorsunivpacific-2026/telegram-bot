#!/usr/bin/env python3
"""
Script para actualizar eventos desde VisitCali.travel
Ejecuta el scraper y actualiza knowledge_base.py con eventos reales
"""

import asyncio
import sys
import logging
from datetime import datetime

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def main():
    """Ejecuta el scraper y muestra los resultados"""

    logger.info("=" * 60)
    logger.info("ACTUALIZADOR DE EVENTOS - VisitCali.travel")
    logger.info("=" * 60)

    try:
        # Importar scraper
        from scraper_visitcali import scrape_eventos_visitcali, obtener_contexto_eventos

        # PASO 1: Ejecutar scraper
        logger.info("\n[1/3] Ejecutando scraper...")
        eventos_scraped = await scrape_eventos_visitcali()

        if eventos_scraped:
            logger.info(f"✅ Scraped {len(eventos_scraped)} eventos de VisitCali.travel")

            # Mostrar eventos
            logger.info("\n" + "=" * 60)
            logger.info("EVENTOS ENCONTRADOS:")
            logger.info("=" * 60)

            for i, evento in enumerate(eventos_scraped, 1):
                logger.info(f"\n[Evento {i}]")
                logger.info(f"  Nombre: {evento.get('nombre', 'N/A')}")
                logger.info(f"  Fecha: {evento.get('fecha', 'N/A')}")
                logger.info(f"  Descripción: {evento.get('descripcion', 'N/A')[:100]}...")
                if evento.get('lugar'):
                    logger.info(f"  Lugar: {evento['lugar']}")
                if evento.get('url'):
                    logger.info(f"  URL: {evento['url']}")
        else:
            logger.warning("⚠️  No se encontraron eventos en el scraping")

        # PASO 2: Obtener contexto formateado
        logger.info("\n[2/3] Obteniendo contexto formateado...")
        contexto = await obtener_contexto_eventos()

        if contexto:
            logger.info(f"✅ Contexto generado ({len(contexto)} caracteres)")
            logger.info("\n" + "=" * 60)
            logger.info("CONTEXTO PARA GEMINI:")
            logger.info("=" * 60)
            logger.info(contexto)
        else:
            logger.warning("⚠️  No se pudo generar contexto")

        # PASO 3: Mostrar estructura para actualizar knowledge_base.py
        logger.info("\n[3/3] Estructura para knowledge_base.py:")
        logger.info("=" * 60)

        if eventos_scraped:
            print("\n# Actualizar EVENTOS en knowledge_base.py con:")
            print("EVENTOS = [")
            for evento in eventos_scraped:
                print("    {")
                print(f"        'nombre': '{evento.get('nombre', 'N/A')}',")
                print(f"        'fecha': '{evento.get('fecha', 'N/A')}',")
                print(f"        'descripcion': '{evento.get('descripcion', 'N/A')}',")
                if evento.get('lugar'):
                    print(f"        'lugar': '{evento['lugar']}',")
                if evento.get('url'):
                    print(f"        'url': '{evento['url']}',")
                print("    },")
            print("]")

        logger.info("\n" + "=" * 60)
        logger.info(f"✅ Actualización completada a las {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 60)

        return 0

    except ImportError as e:
        logger.error(f"❌ Error importando módulos: {e}")
        logger.error("Asegúrate de tener instalado: httpx, beautifulsoup4, lxml")
        return 1

    except Exception as e:
        logger.error(f"❌ Error durante actualización: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
