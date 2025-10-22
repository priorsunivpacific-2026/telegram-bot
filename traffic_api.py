"""
API de Tráfico usando Google Maps Distance Matrix API
Proporciona datos de tráfico en tiempo real y estimaciones de duración para Cali, Colombia
"""

import httpx
import logging
import os
from typing import Dict, Optional, List, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)

# Coordenadas de lugares clave en Cali
LUGARES_CALI = {
    'centro': (3.4516, -76.5320),
    'cristo_rey': (3.4222, -76.5436),
    'san_antonio': (3.4517, -76.5389),
    'terminal_sur': (3.3925, -76.5361),
    'terminal_norte': (3.4892, -76.5319),
    'aeropuerto': (3.5432, -76.3816),
    'unicentro': (3.3478, -76.5292),
    'chipichape': (3.4625, -76.5428),
    'zoologico': (3.4281, -76.5547),
    'cerro_3_cruces': (3.4306, -76.5525)
}

# Rutas populares para monitoreo
RUTAS_POPULARES = [
    ('aeropuerto', 'centro', 'Aeropuerto Alfonso Bonilla Aragón → Centro'),
    ('terminal_sur', 'centro', 'Terminal Sur → Centro'),
    ('terminal_norte', 'centro', 'Terminal Norte → Centro'),
    ('cristo_rey', 'centro', 'Cristo Rey → Centro'),
    ('unicentro', 'centro', 'Unicentro → Centro')
]


async def obtener_tiempo_viaje(origen: str, destino: str, api_key: Optional[str] = None) -> Optional[Dict]:
    """
    Obtiene el tiempo de viaje entre dos puntos considerando tráfico actual

    Args:
        origen: Nombre del lugar de origen (debe estar en LUGARES_CALI)
        destino: Nombre del lugar de destino (debe estar en LUGARES_CALI)
        api_key: Google Maps API Key (se obtiene de variable de entorno si no se proporciona)

    Returns:
        Dict con información del viaje o None si hay error
        {
            'origen': str,
            'destino': str,
            'distancia_km': float,
            'duracion_sin_trafico_min': int,
            'duracion_con_trafico_min': int,
            'nivel_trafico': str,  # 'ligero', 'moderado', 'pesado', 'muy_pesado'
            'retraso_min': int,
            'timestamp': str
        }
    """
    try:
        # Obtener API key
        if not api_key:
            api_key = os.getenv('GOOGLE_MAPS_API_KEY')

        if not api_key:
            logger.warning("Google Maps API Key no configurada, usando estimación básica")
            return _estimacion_basica(origen, destino)

        # Validar lugares
        if origen not in LUGARES_CALI or destino not in LUGARES_CALI:
            logger.error(f"Lugares no reconocidos: {origen}, {destino}")
            return None

        # Coordenadas
        origen_coords = LUGARES_CALI[origen]
        destino_coords = LUGARES_CALI[destino]

        # Llamar a Google Maps Distance Matrix API
        url = "https://maps.googleapis.com/maps/api/distancematrix/json"
        params = {
            'origins': f"{origen_coords[0]},{origen_coords[1]}",
            'destinations': f"{destino_coords[0]},{destino_coords[1]}",
            'mode': 'driving',
            'departure_time': 'now',  # Para obtener datos de tráfico
            'traffic_model': 'best_guess',
            'key': api_key
        }

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            if data.get('status') != 'OK':
                logger.error(f"Error en API de Google: {data.get('status')}")
                return _estimacion_basica(origen, destino)

            element = data['rows'][0]['elements'][0]

            if element.get('status') != 'OK':
                logger.error(f"No se encontró ruta entre {origen} y {destino}")
                return None

            # Extraer datos
            distancia_m = element['distance']['value']
            duracion_trafico_s = element.get('duration_in_traffic', element['duration'])['value']
            duracion_sin_trafico_s = element['duration']['value']

            # Calcular retraso y nivel de tráfico
            retraso_s = duracion_trafico_s - duracion_sin_trafico_s
            nivel_trafico = _calcular_nivel_trafico(duracion_sin_trafico_s, duracion_trafico_s)

            resultado = {
                'origen': origen.replace('_', ' ').title(),
                'destino': destino.replace('_', ' ').title(),
                'distancia_km': round(distancia_m / 1000, 1),
                'duracion_sin_trafico_min': round(duracion_sin_trafico_s / 60),
                'duracion_con_trafico_min': round(duracion_trafico_s / 60),
                'nivel_trafico': nivel_trafico,
                'retraso_min': max(0, round(retraso_s / 60)),
                'timestamp': datetime.now().isoformat()
            }

            logger.info(f"Tráfico obtenido: {origen} → {destino}, {resultado['duracion_con_trafico_min']} min, tráfico {nivel_trafico}")
            return resultado

    except Exception as e:
        logger.error(f"Error obteniendo datos de tráfico: {e}")
        return _estimacion_basica(origen, destino)


def _estimacion_basica(origen: str, destino: str) -> Dict:
    """
    Proporciona una estimación básica cuando la API no está disponible
    Basada en distancias aproximadas y velocidad promedio de 30 km/h en Cali
    """
    if origen not in LUGARES_CALI or destino not in LUGARES_CALI:
        return None

    # Calcular distancia euclidiana simple
    origen_coords = LUGARES_CALI[origen]
    destino_coords = LUGARES_CALI[destino]

    lat_diff = abs(origen_coords[0] - destino_coords[0])
    lon_diff = abs(origen_coords[1] - destino_coords[1])

    # Aproximación: 1 grado ≈ 111 km
    distancia_km = ((lat_diff ** 2 + lon_diff ** 2) ** 0.5) * 111

    # Velocidad promedio en Cali: ~30 km/h en ciudad, ~50 km/h en vías rápidas
    velocidad_promedio = 35 if distancia_km < 10 else 45
    duracion_min = round((distancia_km / velocidad_promedio) * 60)

    return {
        'origen': origen.replace('_', ' ').title(),
        'destino': destino.replace('_', ' ').title(),
        'distancia_km': round(distancia_km, 1),
        'duracion_sin_trafico_min': duracion_min,
        'duracion_con_trafico_min': duracion_min + 5,  # +5 min por tráfico típico
        'nivel_trafico': 'moderado',
        'retraso_min': 5,
        'timestamp': datetime.now().isoformat(),
        'estimado': True
    }


def _calcular_nivel_trafico(duracion_normal: int, duracion_con_trafico: int) -> str:
    """
    Calcula el nivel de tráfico basado en el retraso

    Args:
        duracion_normal: Duración sin tráfico en segundos
        duracion_con_trafico: Duración con tráfico en segundos

    Returns:
        'ligero', 'moderado', 'pesado', 'muy_pesado'
    """
    if duracion_normal == 0:
        return 'ligero'

    ratio = duracion_con_trafico / duracion_normal

    if ratio < 1.15:
        return 'ligero'
    elif ratio < 1.35:
        return 'moderado'
    elif ratio < 1.6:
        return 'pesado'
    else:
        return 'muy_pesado'


async def obtener_estado_rutas_principales() -> List[Dict]:
    """
    Obtiene el estado de tráfico de las rutas principales de Cali

    Returns:
        Lista de dicts con información de cada ruta
    """
    resultados = []

    for origen, destino, nombre in RUTAS_POPULARES:
        info = await obtener_tiempo_viaje(origen, destino)
        if info:
            info['nombre_ruta'] = nombre
            resultados.append(info)

    return resultados


async def generar_contexto_trafico(origen: Optional[str] = None, destino: Optional[str] = None) -> str:
    """
    Genera un contexto formateado con información de tráfico para el bot

    Args:
        origen: Lugar de origen específico (opcional)
        destino: Lugar de destino específico (opcional)

    Returns:
        String con información de tráfico lista para usar en prompts
    """
    try:
        # Si se especifica origen y destino, obtener solo esa ruta
        if origen and destino:
            info = await obtener_tiempo_viaje(origen, destino)
            if not info:
                return f"No se encontró información de tráfico para la ruta {origen} → {destino}"

            emoji_trafico = _emoji_nivel_trafico(info['nivel_trafico'])
            contexto = f"""TRÁFICO EN TIEMPO REAL:
🚗 Ruta: {info['origen']} → {info['destino']}
📏 Distancia: {info['distancia_km']} km
⏱️ Duración sin tráfico: {info['duracion_sin_trafico_min']} min
⏱️ Duración actual: {info['duracion_con_trafico_min']} min
{emoji_trafico} Nivel de tráfico: {info['nivel_trafico'].upper()}
"""
            if info['retraso_min'] > 0:
                contexto += f"⚠️ Retraso estimado: +{info['retraso_min']} min\n"

            if info.get('estimado'):
                contexto += "\n⚠️ Nota: Estimación basada en promedios (API no disponible)\n"

            return contexto

        # Si no, obtener estado de rutas principales
        rutas = await obtener_estado_rutas_principales()

        if not rutas:
            return "No se pudo obtener información de tráfico en este momento."

        contexto = "ESTADO DEL TRÁFICO EN CALI:\n\n"

        for ruta in rutas:
            emoji_trafico = _emoji_nivel_trafico(ruta['nivel_trafico'])
            contexto += f"{emoji_trafico} {ruta['nombre_ruta']}\n"
            contexto += f"   ⏱️ {ruta['duracion_con_trafico_min']} min"

            if ruta['retraso_min'] > 5:
                contexto += f" (+{ruta['retraso_min']} min retraso)"

            contexto += f" - Tráfico {ruta['nivel_trafico']}\n"

        # Agregar nota si son estimaciones
        if any(r.get('estimado') for r in rutas):
            contexto += "\n⚠️ Algunas rutas usan estimaciones (API no disponible)\n"

        return contexto

    except Exception as e:
        logger.error(f"Error generando contexto tráfico: {e}")
        return "Información de tráfico no disponible temporalmente."


def _emoji_nivel_trafico(nivel: str) -> str:
    """Retorna emoji según nivel de tráfico"""
    emojis = {
        'ligero': '🟢',
        'moderado': '🟡',
        'pesado': '🟠',
        'muy_pesado': '🔴'
    }
    return emojis.get(nivel, '⚪')


def obtener_lugares_disponibles() -> List[str]:
    """Retorna lista de lugares disponibles para consultas"""
    return list(LUGARES_CALI.keys())


async def buscar_mejor_ruta(origen: str, destino: str) -> Optional[str]:
    """
    Busca la mejor ruta considerando tráfico actual (placeholder para futura implementación)

    Args:
        origen: Nombre del lugar de origen
        destino: Nombre del lugar de destino

    Returns:
        String con recomendación de ruta o None
    """
    info = await obtener_tiempo_viaje(origen, destino)

    if not info:
        return None

    recomendacion = f"🗺️ Mejor ruta de {info['origen']} a {info['destino']}:\n\n"
    recomendacion += f"📏 Distancia: {info['distancia_km']} km\n"
    recomendacion += f"⏱️ Tiempo estimado: {info['duracion_con_trafico_min']} min\n"

    emoji_trafico = _emoji_nivel_trafico(info['nivel_trafico'])
    recomendacion += f"{emoji_trafico} Tráfico: {info['nivel_trafico']}\n"

    # Recomendaciones según tráfico
    if info['nivel_trafico'] == 'muy_pesado':
        recomendacion += "\n💡 Recomendación: Considera usar el MIO o esperar a que baje el tráfico.\n"
    elif info['nivel_trafico'] == 'pesado':
        recomendacion += "\n💡 Recomendación: Planifica tiempo extra. El MIO podría ser más rápido.\n"
    elif info['nivel_trafico'] == 'ligero':
        recomendacion += "\n✅ Buen momento para viajar.\n"

    return recomendacion


# Función de prueba
async def main():
    """Función de prueba"""
    print("🚦 Probando API de Tráfico\n")

    print("1. Lugares disponibles:")
    print(f"   {', '.join(obtener_lugares_disponibles())}\n")

    print("2. Tiempo de viaje específico (Aeropuerto → Centro):")
    info = await obtener_tiempo_viaje('aeropuerto', 'centro')
    if info:
        print(f"   {info['origen']} → {info['destino']}")
        print(f"   Distancia: {info['distancia_km']} km")
        print(f"   Duración: {info['duracion_con_trafico_min']} min")
        print(f"   Tráfico: {info['nivel_trafico']}")

    print("\n3. Estado de rutas principales:")
    rutas = await obtener_estado_rutas_principales()
    for ruta in rutas[:3]:
        print(f"   {ruta['nombre_ruta']}: {ruta['duracion_con_trafico_min']} min ({ruta['nivel_trafico']})")

    print("\n4. Contexto para bot:")
    contexto = await generar_contexto_trafico('aeropuerto', 'centro')
    print(contexto)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
