"""
Sistema de Traducciones Multiidioma - FASE 4
============================================

Modulo centralizado para manejar traducciones en Español, Inglés, Portugués y Francés.
Sistema simple y escalable para agregar más idiomas en el futuro.
"""

SUPPORTED_LANGUAGES = ['es', 'en', 'pt', 'fr']
DEFAULT_LANGUAGE = 'es'

# Diccionario de traducciones
TRANSLATIONS = {
    'es': {
        # Comando /start
        'welcome_greeting': 'Hola {name}! Bienvenido a Cali!',
        'welcome_intro': 'Soy tu asistente turistico inteligente de Santiago de Cali.',
        'welcome_capabilities': 'Puedo ayudarte con:',
        'capability_places': '- Recomendaciones de lugares turisticos',
        'capability_events': '- Eventos y actividades culturales',
        'capability_food': '- Gastronomia y restaurantes',
        'capability_transport': '- Informacion sobre transporte',
        'capability_culture': '- Historia y cultura de Cali',
        'capability_directions': '- Direcciones GPS y enlaces a Google Maps',
        'welcome_instructions': 'Simplemente escribeme tu pregunta y te ayudare!',
        'useful_commands': 'Comandos utiles:',
        'cmd_help': '/help - Ver ayuda completa',
        'cmd_info': '/info - Ver tu informacion',
        'cmd_language': '/language - Cambiar idioma',

        # Comando /help
        'help_title': 'Ayuda del Bot Turistico de Cali',
        'help_intro': 'Este bot puede ayudarte con:',
        'help_places': '- Lugares Turisticos: Cristo Rey, Gato de Tejada, Zoologico, etc.',
        'help_events': '- Eventos: Feria de Cali, Petronio Alvarez, salsotecas',
        'help_food': '- Gastronomia: Restaurantes, comida tipica vallecaucana',
        'help_directions': '- Navegacion: GPS y enlaces directos a Google Maps',
        'help_languages': '- Idiomas: Espanol e Ingles',
        'help_examples': 'Ejemplos de preguntas:',
        'help_ex1': '- Que lugares turisticos me recomiendas?',
        'help_ex2': '- Donde puedo bailar salsa?',
        'help_ex3': '- Como llego al Cristo Rey?',
        'help_ex4': '- Que eventos hay esta semana?',

        # Comando /info
        'info_title': 'Tu Informacion',
        'info_user_id': 'ID de usuario: {user_id}',
        'info_username': 'Username: @{username}',
        'info_language': 'Idioma: {language}',
        'info_chat_type': 'Tipo de chat: {chat_type}',

        # Comando /language
        'language_select': 'Selecciona tu idioma:',
        'language_changed': 'Idioma cambiado a Espanol',
        'btn_spanish': 'Espanol',
        'btn_english': 'English',

        # Mensajes del sistema
        'thinking': 'Pensando...',
        'error_generic': 'Lo siento, ocurrio un error. Por favor intenta de nuevo.',
        'error_gemini': 'Error al conectar con el servicio de IA. Intenta nuevamente.',
    },

    'en': {
        # /start command
        'welcome_greeting': 'Hello {name}! Welcome to Cali!',
        'welcome_intro': 'I am your intelligent tourist assistant for Santiago de Cali.',
        'welcome_capabilities': 'I can help you with:',
        'capability_places': '- Tourist attractions recommendations',
        'capability_events': '- Cultural events and activities',
        'capability_food': '- Gastronomy and restaurants',
        'capability_transport': '- Transportation information',
        'capability_culture': '- History and culture of Cali',
        'capability_directions': '- GPS directions and Google Maps links',
        'welcome_instructions': 'Just write me your question and I will help you!',
        'useful_commands': 'Useful commands:',
        'cmd_help': '/help - View complete help',
        'cmd_info': '/info - View your information',
        'cmd_language': '/language - Change language',

        # /help command
        'help_title': 'Cali Tourist Bot Help',
        'help_intro': 'This bot can help you with:',
        'help_places': '- Tourist Attractions: Cristo Rey, Gato de Tejada, Zoo, etc.',
        'help_events': '- Events: Cali Fair, Petronio Alvarez, salsa clubs',
        'help_food': '- Gastronomy: Restaurants, traditional Valle del Cauca cuisine',
        'help_directions': '- Navigation: GPS and direct Google Maps links',
        'help_languages': '- Languages: Spanish and English',
        'help_examples': 'Example questions:',
        'help_ex1': '- What tourist attractions do you recommend?',
        'help_ex2': '- Where can I dance salsa?',
        'help_ex3': '- How do I get to Cristo Rey?',
        'help_ex4': '- What events are happening this week?',

        # /info command
        'info_title': 'Your Information',
        'info_user_id': 'User ID: {user_id}',
        'info_username': 'Username: @{username}',
        'info_language': 'Language: {language}',
        'info_chat_type': 'Chat type: {chat_type}',

        # /language command
        'language_select': 'Select your language:',
        'language_changed': 'Language changed to English',
        'btn_spanish': 'Espanol',
        'btn_english': 'English',

        # System messages
        'thinking': 'Thinking...',
        'error_generic': 'Sorry, an error occurred. Please try again.',
        'error_gemini': 'Error connecting to AI service. Try again in a few moments.',
    }
}

def get_text(key, lang='es', **kwargs):
    """
    Obtiene texto traducido con soporte de fallback.

    Args:
        key: Clave del texto
        lang: Codigo de idioma ('es' o 'en')
        **kwargs: Variables para formato

    Returns:
        Texto traducido
    """
    if lang not in SUPPORTED_LANGUAGES:
        lang = DEFAULT_LANGUAGE

    text = TRANSLATIONS.get(lang, {}).get(key)

    if text is None:
        text = TRANSLATIONS.get(DEFAULT_LANGUAGE, {}).get(key, key)

    if kwargs:
        try:
            text = text.format(**kwargs)
        except:
            pass

    return text

def get_language_name(lang_code):
    """Retorna el nombre del idioma"""
    names = {'es': 'Espanol', 'en': 'English'}
    return names.get(lang_code, lang_code)
