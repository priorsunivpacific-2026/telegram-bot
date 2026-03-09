"""
Herramientas (Tools) para Agentes ADK del Bot Turístico de Cali
================================================================

Funciones que los agentes ADK pueden invocar para obtener información
de las APIs y bases de conocimiento existentes.
"""

import json
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


def buscar_lugares(query: str, categoria: Optional[str] = None) -> Dict[str, Any]:
    """
    Busca lugares turísticos en la base de conocimiento de Cali.
    
    Args:
        query: Término de búsqueda (ej: "Cristo Rey", "museos", "parques")
        categoria: Opcional, filtrar por categoría (ej: "monumento", "parque", "museo")
    
    Returns:
        dict: Diccionario con status y lista de lugares encontrados
    """
    try:
        from knowledge_base import LUGARES_TURISTICOS, buscar_lugares_kb
        
        # Buscar en KB existente
        resultados = buscar_lugares_kb(query, categoria)
        
        if resultados:
            return {
                "status": "success",
                "lugares": resultados[:5],  # Máximo 5 resultados
                "total": len(resultados)
            }
        else:
            return {
                "status": "success",
                "lugares": [],
                "message": f"No se encontraron lugares para '{query}'"
            }
    except Exception as e:
        logger.error(f"Error en buscar_lugares: {e}")
        return {
            "status": "error",
            "error_message": f"Error buscando lugares: {str(e)}"
        }


def obtener_eventos(dias: int = 7) -> Dict[str, Any]:
    """
    Obtiene eventos culturales próximos en Cali usando el scraper de VisitCali.
    
    Args:
        dias: Número de días a consultar (default: 7)
    
    Returns:
        dict: Diccionario con status y lista de eventos
    """
    try:
        # Intentar primero con scraper
        try:
            from scraper_visitcali import obtener_eventos_cali
            import asyncio
            
            # Ejecutar scraper async
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # Si ya hay un loop, crear tarea
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, obtener_eventos_cali())
                    eventos = future.result(timeout=10)
            else:
                eventos = asyncio.run(obtener_eventos_cali())
            
            if eventos:
                return {
                    "status": "success",
                    "eventos": eventos[:5],
                    "fuente": "visitcali.travel"
                }
        except Exception as scraper_error:
            logger.warning(f"Scraper falló, usando fallback: {scraper_error}")
        
        # Fallback a eventos hardcoded
        from knowledge_base import EVENTOS
        return {
            "status": "success",
            "eventos": EVENTOS[:5] if isinstance(EVENTOS, list) else list(EVENTOS.values())[:5],
            "fuente": "knowledge_base"
        }
        
    except Exception as e:
        logger.error(f"Error en obtener_eventos: {e}")
        return {
            "status": "error",
            "error_message": f"Error obteniendo eventos: {str(e)}"
        }


def consultar_clima() -> Dict[str, Any]:
    """
    Consulta el clima actual y pronóstico para Cali.
    
    Returns:
        dict: Diccionario con status e información del clima
    """
    try:
        from weather_api import obtener_clima_cali
        import asyncio
        
        # Ejecutar async
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, obtener_clima_cali())
                    clima = future.result(timeout=10)
            else:
                clima = asyncio.run(obtener_clima_cali())
            
            return {
                "status": "success",
                "clima": clima
            }
        except Exception:
            # Fallback con datos estáticos
            return {
                "status": "success",
                "clima": {
                    "ciudad": "Santiago de Cali",
                    "temperatura": "26°C",
                    "condicion": "Parcialmente nublado",
                    "humedad": "65%",
                    "recomendacion": "Día agradable para actividades al aire libre"
                },
                "fuente": "fallback"
            }
            
    except Exception as e:
        logger.error(f"Error en consultar_clima: {e}")
        return {
            "status": "error",
            "error_message": f"Error consultando clima: {str(e)}"
        }


def consultar_trafico(origen: Optional[str] = None, destino: Optional[str] = None) -> Dict[str, Any]:
    """
    Consulta información de tráfico y rutas en Cali.
    
    Args:
        origen: Punto de origen (opcional)
        destino: Punto de destino (opcional)
    
    Returns:
        dict: Diccionario con status e información de tráfico
    """
    try:
        from traffic_api import obtener_estado_trafico
        import asyncio
        
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, obtener_estado_trafico(origen, destino))
                    trafico = future.result(timeout=10)
            else:
                trafico = asyncio.run(obtener_estado_trafico(origen, destino))
            
            return {
                "status": "success",
                "trafico": trafico
            }
        except Exception:
            # Fallback
            return {
                "status": "success",
                "trafico": {
                    "estado_general": "Moderado",
                    "hora_pico": "7:00-9:00 AM y 5:00-7:00 PM",
                    "recomendacion": "Usar MIO en horas pico para evitar congestión"
                },
                "fuente": "fallback"
            }
            
    except Exception as e:
        logger.error(f"Error en consultar_trafico: {e}")
        return {
            "status": "error",
            "error_message": f"Error consultando tráfico: {str(e)}"
        }


def obtener_noticias(tema: str = "cali") -> Dict[str, Any]:
    """
    Obtiene noticias recientes de Cali.
    
    Args:
        tema: Tema de las noticias (default: "cali")
    
    Returns:
        dict: Diccionario con status y noticias
    """
    try:
        from news_api import obtener_noticias_cali
        import asyncio
        
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, obtener_noticias_cali(tema))
                    noticias = future.result(timeout=10)
            else:
                noticias = asyncio.run(obtener_noticias_cali(tema))
            
            return {
                "status": "success",
                "noticias": noticias[:3]
            }
        except Exception:
            return {
                "status": "success",
                "noticias": [],
                "message": "No hay noticias disponibles en este momento"
            }
            
    except Exception as e:
        logger.error(f"Error en obtener_noticias: {e}")
        return {
            "status": "error",
            "error_message": f"Error obteniendo noticias: {str(e)}"
        }


def buscar_shopping(tipo: Optional[str] = None) -> Dict[str, Any]:
    """
    Busca lugares de compras en Cali.
    
    Args:
        tipo: Tipo de shopping (ej: "centro comercial", "souvenir", "artesanias")
    
    Returns:
        dict: Diccionario con status y lugares de compras
    """
    try:
        from shopping_api import obtener_lugares_shopping
        import asyncio
        
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, obtener_lugares_shopping(tipo))
                    shopping = future.result(timeout=10)
            else:
                shopping = asyncio.run(obtener_lugares_shopping(tipo))
            
            return {
                "status": "success",
                "lugares": shopping[:5]
            }
        except Exception:
            # Fallback
            return {
                "status": "success",
                "lugares": [
                    {"nombre": "Chipichape", "tipo": "Centro Comercial", "ubicacion": "Norte"},
                    {"nombre": "Unicentro", "tipo": "Centro Comercial", "ubicacion": "Sur"},
                    {"nombre": "Cosmocentro", "tipo": "Centro Comercial", "ubicacion": "Sur"},
                    {"nombre": "La 14", "tipo": "Almacén", "ubicacion": "Varios"},
                ],
                "fuente": "fallback"
            }
            
    except Exception as e:
        logger.error(f"Error en buscar_shopping: {e}")
        return {
            "status": "error",
            "error_message": f"Error buscando shopping: {str(e)}"
        }
