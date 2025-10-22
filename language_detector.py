"""
Detector de Idioma Automático para el Bot
Detecta el idioma del usuario basado en su mensaje inicial
"""

import logging
import re
from typing import Optional, Dict

logger = logging.getLogger(__name__)

# Palabras comunes en diferentes idiomas
LANGUAGE_KEYWORDS = {
    'es': {
        'saludos': ['hola', 'buenos', 'buenas', 'hey', 'ola', 'saludos'],
        'preguntas': ['que', 'como', 'donde', 'cuando', 'cual', 'cuanto', 'por que', 'porque'],
        'comunes': ['si', 'no', 'gracias', 'por favor', 'ayuda', 'info', 'informacion'],
        'turismo': ['visitar', 'conocer', 'turistico', 'paseo', 'recorrer', 'evento', 'lugar']
    },
    'en': {
        'saludos': ['hello', 'hi', 'hey', 'greetings', 'good morning', 'good afternoon', 'good evening'],
        'preguntas': ['what', 'how', 'where', 'when', 'which', 'why', 'who'],
        'comunes': ['yes', 'no', 'thanks', 'please', 'help', 'info', 'information'],
        'turismo': ['visit', 'see', 'tourist', 'tour', 'trip', 'event', 'place']
    },
    'pt': {
        'saludos': ['ola', 'oi', 'bom dia', 'boa tarde', 'boa noite'],
        'preguntas': ['que', 'como', 'onde', 'quando', 'qual', 'quanto', 'por que', 'porque'],
        'comunes': ['sim', 'nao', 'obrigado', 'por favor', 'ajuda', 'info'],
        'turismo': ['visitar', 'conhecer', 'turistico', 'passeio', 'evento', 'lugar']
    },
    'fr': {
        'saludos': ['bonjour', 'salut', 'bonsoir', 'coucou'],
        'preguntas': ['quoi', 'comment', 'ou', 'quand', 'quel', 'pourquoi'],
        'comunes': ['oui', 'non', 'merci', 's il vous plait', 'aide', 'info'],
        'turismo': ['visiter', 'voir', 'touristique', 'voyage', 'evenement', 'lieu']
    }
}

# Caracteres especiales por idioma
LANGUAGE_CHARS = {
    'es': ['ñ', 'á', 'é', 'í', 'ó', 'ú', '¿', '¡'],
    'pt': ['ã', 'õ', 'ç', 'á', 'é', 'í', 'ó', 'ú'],
    'fr': ['à', 'â', 'ç', 'é', 'è', 'ê', 'ë', 'î', 'ï', 'ô', 'û', 'ù']
}


def detectar_idioma_mensaje(mensaje: str) -> Optional[str]:
    """
    Detecta el idioma de un mensaje basado en keywords y caracteres

    Args:
        mensaje: Mensaje del usuario

    Returns:
        Código de idioma ('es', 'en', 'pt', 'fr') o None si no se puede detectar
    """
    if not mensaje or len(mensaje.strip()) < 2:
        return None

    mensaje_lower = mensaje.lower()
    scores = {'es': 0, 'en': 0, 'pt': 0, 'fr': 0}

    # 1. Detectar por caracteres especiales (peso alto: +5 puntos)
    for lang, chars in LANGUAGE_CHARS.items():
        for char in chars:
            if char in mensaje_lower:
                scores[lang] += 5
                logger.debug(f"Caracter '{char}' detectado para idioma {lang}")

    # 2. Detectar por keywords (peso medio: +3 puntos por categoría)
    for lang, categories in LANGUAGE_KEYWORDS.items():
        for category, keywords in categories.items():
            for keyword in keywords:
                # Buscar palabra completa (no parcial)
                pattern = r'\b' + re.escape(keyword) + r'\b'
                if re.search(pattern, mensaje_lower):
                    scores[lang] += 3
                    logger.debug(f"Keyword '{keyword}' ({category}) detectado para idioma {lang}")

    # 3. Heurísticas adicionales
    # Si tiene "?" sin "¿", probablemente es inglés o portugués
    if '?' in mensaje and '¿' not in mensaje:
        scores['en'] += 2
        scores['pt'] += 2
        scores['es'] -= 1

    # Si tiene "¿" o "¡", probablemente es español
    if '¿' in mensaje or '¡' in mensaje:
        scores['es'] += 5

    # Log de scores
    logger.info(f"Scores de detección: {scores}")

    # Obtener idioma con mayor score
    max_score = max(scores.values())

    # Si el score máximo es muy bajo (menos de 3), no podemos determinar con confianza
    if max_score < 3:
        logger.warning(f"Score muy bajo ({max_score}), no se puede determinar idioma con confianza")
        return None

    # Encontrar idioma con mayor score
    detected_lang = max(scores, key=scores.get)

    logger.info(f"Idioma detectado: {detected_lang} (score: {max_score})")
    return detected_lang


def detectar_idioma_telegram(telegram_user) -> Optional[str]:
    """
    Detecta el idioma basado en la configuración de Telegram del usuario

    Args:
        telegram_user: Objeto User de Telegram

    Returns:
        Código de idioma ('es', 'en', etc.) o None
    """
    try:
        # Telegram proporciona language_code en formato ISO 639-1
        if hasattr(telegram_user, 'language_code') and telegram_user.language_code:
            lang_code = telegram_user.language_code.lower()

            # Mapear códigos de idioma de Telegram a nuestros códigos
            lang_map = {
                'es': 'es',
                'en': 'en',
                'pt': 'pt',
                'fr': 'fr',
                'de': 'en',  # Alemán → Inglés como fallback
                'it': 'es',  # Italiano → Español como fallback
                'zh': 'en',  # Chino → Inglés
                'ja': 'en',  # Japonés → Inglés
                'ko': 'en',  # Coreano → Inglés
            }

            detected = lang_map.get(lang_code, None)
            if detected:
                logger.info(f"Idioma detectado desde Telegram: {detected} (original: {lang_code})")
                return detected

    except Exception as e:
        logger.warning(f"Error detectando idioma desde Telegram: {e}")

    return None


def detectar_idioma_completo(mensaje: str, telegram_user=None) -> str:
    """
    Detecta el idioma usando múltiples métodos en orden de prioridad

    Args:
        mensaje: Mensaje del usuario
        telegram_user: Objeto User de Telegram (opcional)

    Returns:
        Código de idioma detectado ('es' por defecto)
    """
    # Método 1: Intentar detectar desde configuración de Telegram
    if telegram_user:
        lang_telegram = detectar_idioma_telegram(telegram_user)
        if lang_telegram:
            logger.info(f"✅ Idioma detectado desde Telegram: {lang_telegram}")
            return lang_telegram

    # Método 2: Analizar el mensaje del usuario
    lang_mensaje = detectar_idioma_mensaje(mensaje)
    if lang_mensaje:
        logger.info(f"✅ Idioma detectado desde mensaje: {lang_mensaje}")
        return lang_mensaje

    # Fallback: Español (idioma por defecto en Cali)
    logger.info("⚠️ No se pudo detectar idioma, usando español por defecto")
    return 'es'


def obtener_mensaje_bienvenida(idioma: str) -> str:
    """
    Retorna mensaje de bienvenida en el idioma detectado

    Args:
        idioma: Código de idioma

    Returns:
        Mensaje de bienvenida
    """
    mensajes = {
        'es': """¡Hola! 👋 Soy tu asistente turístico de Cali, Colombia.

Puedo ayudarte con:
🏛️ Lugares turísticos
🎭 Eventos culturales (con clima)
🚌 Transporte y rutas (con tráfico en tiempo real)
📰 Noticias de Cali
🛍️ Shopping y souvenirs
🍽️ Gastronomía local

¿Qué te gustaría saber sobre Cali?""",

        'en': """Hello! 👋 I'm your Cali, Colombia tourism assistant.

I can help you with:
🏛️ Tourist attractions
🎭 Cultural events (with weather)
🚌 Transportation and routes (with real-time traffic)
📰 Cali news
🛍️ Shopping and souvenirs
🍽️ Local gastronomy

What would you like to know about Cali?""",

        'pt': """Olá! 👋 Sou seu assistente turístico de Cali, Colômbia.

Posso ajudá-lo com:
🏛️ Atrações turísticas
🎭 Eventos culturais (com clima)
🚌 Transporte e rotas (com trânsito em tempo real)
📰 Notícias de Cali
🛍️ Shopping e lembranças
🍽️ Gastronomia local

O que você gostaria de saber sobre Cali?""",

        'fr': """Bonjour! 👋 Je suis votre assistant touristique de Cali, Colombie.

Je peux vous aider avec:
🏛️ Attractions touristiques
🎭 Événements culturels (avec météo)
🚌 Transport et itinéraires (avec trafic en temps réel)
📰 Actualités de Cali
🛍️ Shopping et souvenirs
🍽️ Gastronomie locale

Que souhaitez-vous savoir sur Cali?"""
    }

    return mensajes.get(idioma, mensajes['es'])


def obtener_estadisticas_deteccion() -> Dict:
    """
    Retorna estadísticas sobre idiomas soportados

    Returns:
        Dict con información de idiomas
    """
    return {
        'idiomas_soportados': ['es', 'en', 'pt', 'fr'],
        'idioma_por_defecto': 'es',
        'total_keywords': sum(
            sum(len(keywords) for keywords in categories.values())
            for categories in LANGUAGE_KEYWORDS.values()
        ),
        'metodos_deteccion': [
            'Configuración de Telegram',
            'Análisis de caracteres especiales',
            'Detección por keywords',
            'Heurísticas de puntuación'
        ]
    }


# Función de prueba
def main():
    """Función de prueba"""
    print("🌍 Probando detector de idioma\n")

    mensajes_prueba = [
        ("Hola, ¿qué lugares puedo visitar en Cali?", "es"),
        ("Hello, what places can I visit in Cali?", "en"),
        ("Olá, quais lugares posso visitar em Cali?", "pt"),
        ("Bonjour, quels endroits puis-je visiter à Cali?", "fr"),
        ("Hi! Where is the best salsa club?", "en"),
        ("¿Dónde está el Cristo Rey?", "es"),
        ("Quero conhecer a cidade", "pt"),
    ]

    print("Probando detección de idioma:\n")
    for mensaje, esperado in mensajes_prueba:
        detectado = detectar_idioma_mensaje(mensaje)
        resultado = "✅" if detectado == esperado else "❌"
        print(f"{resultado} '{mensaje[:40]}...'")
        print(f"   Esperado: {esperado}, Detectado: {detectado}\n")

    print("\nEstadísticas:")
    stats = obtener_estadisticas_deteccion()
    print(f"   Idiomas soportados: {', '.join(stats['idiomas_soportados'])}")
    print(f"   Total keywords: {stats['total_keywords']}")
    print(f"   Métodos: {len(stats['metodos_deteccion'])}")


if __name__ == "__main__":
    main()
