"""
API de Clima usando Open-Meteo (100% Gratis, sin API key)
Proporciona datos meteorológicos actuales y pronósticos para Cali, Colombia
"""

import httpx
import logging
from typing import Dict, Optional, List
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# Coordenadas de Cali, Colombia
CALI_LAT = 3.4516
CALI_LON = -76.5320

# URL base de Open-Meteo
OPEN_METEO_BASE = "https://api.open-meteo.com/v1/forecast"


async def obtener_clima_actual() -> Optional[Dict]:
    """
    Obtiene el clima actual de Cali, Colombia

    Returns:
        Dict con información del clima actual o None si hay error
        {
            'temperatura': float,
            'sensacion_termica': float,
            'descripcion': str,
            'humedad': int,
            'velocidad_viento': float,
            'probabilidad_lluvia': int,
            'timestamp': str
        }
    """
    try:
        params = {
            'latitude': CALI_LAT,
            'longitude': CALI_LON,
            'current': [
                'temperature_2m',
                'apparent_temperature',
                'relative_humidity_2m',
                'precipitation',
                'weather_code',
                'wind_speed_10m'
            ],
            'timezone': 'America/Bogota',
            'forecast_days': 1
        }

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(OPEN_METEO_BASE, params=params)
            response.raise_for_status()
            data = response.json()

            current = data.get('current', {})

            # Interpretar código de clima
            weather_code = current.get('weather_code', 0)
            descripcion = interpretar_codigo_clima(weather_code)

            resultado = {
                'temperatura': current.get('temperature_2m'),
                'sensacion_termica': current.get('apparent_temperature'),
                'descripcion': descripcion,
                'humedad': current.get('relative_humidity_2m'),
                'velocidad_viento': current.get('wind_speed_10m'),
                'precipitacion': current.get('precipitation', 0),
                'timestamp': current.get('time')
            }

            logger.info(f"Clima actual obtenido: {resultado['temperatura']}°C, {resultado['descripcion']}")
            return resultado

    except Exception as e:
        logger.error(f"Error obteniendo clima actual: {e}")
        return None


async def obtener_pronostico_7_dias() -> Optional[List[Dict]]:
    """
    Obtiene el pronóstico del clima para los próximos 7 días

    Returns:
        Lista de dicts con pronóstico diario o None si hay error
    """
    try:
        params = {
            'latitude': CALI_LAT,
            'longitude': CALI_LON,
            'daily': [
                'weather_code',
                'temperature_2m_max',
                'temperature_2m_min',
                'precipitation_sum',
                'precipitation_probability_max',
                'wind_speed_10m_max'
            ],
            'timezone': 'America/Bogota',
            'forecast_days': 7
        }

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(OPEN_METEO_BASE, params=params)
            response.raise_for_status()
            data = response.json()

            daily = data.get('daily', {})
            dias = daily.get('time', [])

            pronostico = []
            for i, dia in enumerate(dias):
                pronostico.append({
                    'fecha': dia,
                    'temperatura_max': daily['temperature_2m_max'][i],
                    'temperatura_min': daily['temperature_2m_min'][i],
                    'descripcion': interpretar_codigo_clima(daily['weather_code'][i]),
                    'precipitacion_mm': daily['precipitation_sum'][i],
                    'probabilidad_lluvia': daily['precipitation_probability_max'][i],
                    'viento_max': daily['wind_speed_10m_max'][i]
                })

            logger.info(f"Pronóstico 7 días obtenido: {len(pronostico)} días")
            return pronostico

    except Exception as e:
        logger.error(f"Error obteniendo pronóstico: {e}")
        return None


async def obtener_pronostico_hoy() -> Optional[Dict]:
    """
    Obtiene el pronóstico detallado por horas para hoy

    Returns:
        Dict con pronóstico horario de hoy
    """
    try:
        params = {
            'latitude': CALI_LAT,
            'longitude': CALI_LON,
            'hourly': [
                'temperature_2m',
                'precipitation_probability',
                'weather_code',
                'wind_speed_10m'
            ],
            'timezone': 'America/Bogota',
            'forecast_days': 1
        }

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(OPEN_METEO_BASE, params=params)
            response.raise_for_status()
            data = response.json()

            hourly = data.get('hourly', {})
            horas = hourly.get('time', [])

            # Obtener hora actual de Colombia
            hora_actual = datetime.now().hour

            # Filtrar las próximas 12 horas
            pronostico_horas = []
            for i, hora in enumerate(horas[:24]):  # Solo hoy
                hora_dt = datetime.fromisoformat(hora)
                if hora_dt.hour >= hora_actual:
                    pronostico_horas.append({
                        'hora': hora,
                        'temperatura': hourly['temperature_2m'][i],
                        'probabilidad_lluvia': hourly['precipitation_probability'][i],
                        'descripcion': interpretar_codigo_clima(hourly['weather_code'][i]),
                        'viento': hourly['wind_speed_10m'][i]
                    })

            resultado = {
                'fecha': horas[0].split('T')[0],
                'horas': pronostico_horas[:12]  # Próximas 12 horas
            }

            logger.info(f"Pronóstico horario obtenido: {len(resultado['horas'])} horas")
            return resultado

    except Exception as e:
        logger.error(f"Error obteniendo pronóstico horario: {e}")
        return None


def interpretar_codigo_clima(code: int) -> str:
    """
    Interpreta los códigos WMO de Open-Meteo a descripciones en español

    Códigos WMO: https://open-meteo.com/en/docs
    """
    codigos = {
        0: "Despejado",
        1: "Mayormente despejado",
        2: "Parcialmente nublado",
        3: "Nublado",
        45: "Neblina",
        48: "Neblina con escarcha",
        51: "Llovizna ligera",
        53: "Llovizna moderada",
        55: "Llovizna densa",
        61: "Lluvia ligera",
        63: "Lluvia moderada",
        65: "Lluvia fuerte",
        71: "Nevada ligera",
        73: "Nevada moderada",
        75: "Nevada fuerte",
        77: "Granizo",
        80: "Chubascos ligeros",
        81: "Chubascos moderados",
        82: "Chubascos fuertes",
        85: "Chubascos de nieve ligeros",
        86: "Chubascos de nieve fuertes",
        95: "Tormenta eléctrica",
        96: "Tormenta con granizo ligero",
        99: "Tormenta con granizo fuerte"
    }

    return codigos.get(code, "Condiciones variables")


async def generar_contexto_clima() -> str:
    """
    Genera un contexto formateado con información del clima para el bot

    Returns:
        String con información del clima lista para usar en prompts
    """
    try:
        # Obtener clima actual y pronóstico
        clima_actual = await obtener_clima_actual()
        pronostico = await obtener_pronostico_7_dias()

        if not clima_actual:
            return "No se pudo obtener información del clima en este momento."

        # Formatear clima actual
        contexto = f"""CLIMA ACTUAL EN CALI:
🌡️ Temperatura: {clima_actual['temperatura']}°C (sensación térmica: {clima_actual['sensacion_termica']}°C)
☁️ Condiciones: {clima_actual['descripcion']}
💧 Humedad: {clima_actual['humedad']}%
💨 Viento: {clima_actual['velocidad_viento']} km/h
"""

        if clima_actual.get('precipitacion', 0) > 0:
            contexto += f"🌧️ Precipitación: {clima_actual['precipitacion']} mm\n"

        # Agregar pronóstico
        if pronostico and len(pronostico) > 0:
            contexto += "\nPRONÓSTICO PRÓXIMOS DÍAS:\n"
            for dia in pronostico[:3]:  # Solo 3 días
                fecha = datetime.fromisoformat(dia['fecha']).strftime("%A %d/%m")
                contexto += f"📅 {fecha}: {dia['temperatura_min']}°C - {dia['temperatura_max']}°C, {dia['descripcion']}"
                if dia['probabilidad_lluvia'] > 30:
                    contexto += f" (🌧️ {dia['probabilidad_lluvia']}% lluvia)"
                contexto += "\n"

        return contexto

    except Exception as e:
        logger.error(f"Error generando contexto clima: {e}")
        return "Información del clima no disponible temporalmente."


# Función de prueba
async def main():
    """Función de prueba"""
    print("🌤️ Probando API de Clima Open-Meteo\n")

    print("1. Clima actual:")
    clima = await obtener_clima_actual()
    if clima:
        print(f"   Temperatura: {clima['temperatura']}°C")
        print(f"   Condiciones: {clima['descripcion']}")

    print("\n2. Pronóstico 7 días:")
    pronostico = await obtener_pronostico_7_dias()
    if pronostico:
        for dia in pronostico[:3]:
            print(f"   {dia['fecha']}: {dia['temperatura_min']}°C - {dia['temperatura_max']}°C, {dia['descripcion']}")

    print("\n3. Contexto para bot:")
    contexto = await generar_contexto_clima()
    print(contexto)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
