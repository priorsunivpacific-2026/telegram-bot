"""
Bot de Telegram con Cloud Functions 2nd Gen
============================================

Este es un bot de Telegram completo que corre en Google Cloud Functions.
Es un ejemplo educativo que muestra:
- Como estructurar un bot de Telegram
- Como manejar diferentes tipos de mensajes y comandos
- Como integrarse con servicios serverless (Cloud Functions)
- Mejores practicas de programacion asincrona

ARQUITECTURA:
Telegram -> Webhook HTTP -> Cloud Function -> Bot Handlers -> Respuesta -> Telegram
"""

# ============================================================================
# SECCION 1: IMPORTACIONES
# ============================================================================

# Modulos estandar de Python
import os        # Para acceder a variables de entorno
import json      # Para trabajar con datos JSON (serializar/deserializar)
import logging   # Para registrar eventos y errores (debugging)
import asyncio   # Para operaciones asincronas

# Modulos propios - Integracion con Gemini y Database
from gemini_client import GeminiClient
from database import (
    get_or_create_user,
    save_message,
    get_conversation_history,
    save_preference
)
from knowledge_base import generar_contexto_conocimiento, LUGARES_TURISTICOS, EVENTOS
from translations import get_text, SUPPORTED_LANGUAGES
# MCP REMOVIDO - Reemplazado por sistema multi-agente
# from mcp_orchestrator import get_orchestrator, UserContext
from multi_agent_system import get_multi_agent_system

# Modulos de python-telegram-bot
# Este es el SDK oficial de Telegram para Python
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
# - Update: Representa cualquier actualizacion de Telegram (mensaje, callback, etc.)
# - InlineKeyboardButton: Boton que aparece debajo de un mensaje
# - InlineKeyboardMarkup: Contenedor para organizar botones

from telegram.ext import (
    Application,          # Clase principal que gestiona el bot
    CommandHandler,       # Handler para comandos (ej: /start, /help)
    MessageHandler,       # Handler para mensajes de texto normales
    CallbackQueryHandler, # Handler para clicks en botones inline
    filters               # Filtros para clasificar mensajes
)

# Framework de Google Cloud Functions
import functions_framework
# Este decorador transforma nuestra funcion en un endpoint HTTP


# ============================================================================
# SECCION 2: CONFIGURACION Y LOGGING
# ============================================================================

# Configurar el sistema de logging
# El logging es CRUCIAL para debugging en produccion
logging.basicConfig(
    # Formato: timestamp - nombre del logger - nivel - mensaje
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO  # INFO muestra eventos importantes, DEBUG muestra todo
)
logger = logging.getLogger(__name__)
# __name__ sera 'main' cuando se ejecute este archivo

# Token de autenticacion del bot
# BUENA PRACTICA: Nunca hardcodear secretos en el codigo
# SIEMPRE usar variables de entorno o servicios de secrets
TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN')
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')
DEFAULT_LANGUAGE = os.environ.get('DEFAULT_LANGUAGE', 'es')

# Validacion temprana: fallar rapido si no hay configuracion
if not TELEGRAM_TOKEN:
    raise ValueError("TELEGRAM_TOKEN no esta configurado en las variables de entorno")
# NOTA: GEMINI_API_KEY se valida al crear GeminiClient (dentro de webhook)

# Variable global para reutilizar el cliente de Gemini entre requests
# Se inicializa en el primer request (lazy initialization)
_gemini_client = None


def get_gemini_client():
    """
    Obtiene el cliente de Gemini (Singleton pattern).
    Se inicializa solo la primera vez que se llama.
    """
    global _gemini_client
    if _gemini_client is None:
        _gemini_client = GeminiClient()
    return _gemini_client


# ============================================================================
# SECCION 3: HANDLERS - COMANDOS
# ============================================================================
# Los handlers son funciones que responden a eventos especificos
# IMPORTANTE: Todos los handlers deben ser funciones ASYNC (asincronas)
# porque el SDK de Telegram usa asyncio para operaciones de red

async def start_command(update: Update, context):
    """
    Handler para el comando /start - CON DETECCIÓN AUTOMÁTICA DE IDIOMA

    FASE 4: Soporte multiidioma (Español/Inglés/Portugués/Francés)
    Detecta idioma del usuario automáticamente y muestra mensaje en su idioma.
    """
    user = update.effective_user

    # PASO 1: DETECCIÓN AUTOMÁTICA DE IDIOMA
    from language_detector import detectar_idioma_telegram, obtener_mensaje_bienvenida

    # Intentar detectar idioma desde Telegram
    idioma_detectado = detectar_idioma_telegram(user)

    # Si no se detecta, usar idioma de Telegram o español por defecto
    if not idioma_detectado:
        idioma_detectado = user.language_code[:2] if user.language_code else 'es'
        # Mapear a idiomas soportados
        if idioma_detectado not in ['es', 'en', 'pt', 'fr']:
            idioma_detectado = 'es'

    logger.info(f"👤 Usuario {user.id} ({user.first_name}) - Idioma detectado: {idioma_detectado}")

    # PASO 2: Registrar usuario en base de datos con idioma detectado
    db_user = await get_or_create_user(
        telegram_id=user.id,
        username=user.username,
        first_name=user.first_name,
        language=idioma_detectado
    )

    # PASO 3: Obtener idioma del usuario (es/en/pt/fr)
    user_lang = db_user.get('language', idioma_detectado)
    if user_lang not in SUPPORTED_LANGUAGES:
        user_lang = idioma_detectado

    # PASO 3: Construir mensaje de bienvenida usando traducciones
    welcome_text = (
        f"{get_text('welcome_greeting', user_lang, name=user.first_name)}\n\n"
        f"{get_text('welcome_intro', user_lang)}\n"
        f"{get_text('welcome_capabilities', user_lang)}\n\n"
        f"{get_text('capability_places', user_lang)}\n"
        f"{get_text('capability_events', user_lang)}\n"
        f"{get_text('capability_food', user_lang)}\n"
        f"{get_text('capability_transport', user_lang)}\n"
        f"{get_text('capability_culture', user_lang)}\n"
        f"{get_text('capability_directions', user_lang)}\n\n"
        f"{get_text('welcome_instructions', user_lang)}\n"
    )

    # PASO 3.5: FASE 5 - Botones rapidos de acceso
    keyboard = [
        [
            InlineKeyboardButton("📍 Lugares", callback_data='quick_lugares'),
            InlineKeyboardButton("📅 Eventos", callback_data='quick_eventos')
        ],
        [
            InlineKeyboardButton("🚨 Emergencia", callback_data='quick_emergencia'),
            InlineKeyboardButton("ℹ️ Ayuda", callback_data='quick_help')
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(welcome_text, reply_markup=reply_markup)

    # PASO 4: Guardar en historial
    await save_message(user.id, 'user', '/start')
    await save_message(user.id, 'assistant', welcome_text)


async def help_command(update: Update, context):
    """
    Handler para el comando /help - CON MULTIIDIOMA

    FASE 4: Muestra ayuda en el idioma del usuario.
    """
    user = update.effective_user

    # Obtener usuario de la base de datos
    db_user = await get_or_create_user(
        telegram_id=user.id,
        username=user.username,
        first_name=user.first_name,
        language=user.language_code or DEFAULT_LANGUAGE
    )

    user_lang = db_user.get('language', 'es')
    if user_lang not in SUPPORTED_LANGUAGES:
        user_lang = 'es'

    # Construir texto de ayuda usando traducciones
    help_text = (
        f"{get_text('help_title', user_lang)}\n\n"
        f"{get_text('help_intro', user_lang)}\n"
        f"{get_text('help_places', user_lang)}\n"
        f"{get_text('help_events', user_lang)}\n"
        f"{get_text('help_food', user_lang)}\n"
        f"{get_text('help_directions', user_lang)}\n"
        f"{get_text('help_languages', user_lang)}\n\n"
        f"{get_text('help_examples', user_lang)}\n"
        f"{get_text('help_ex1', user_lang)}\n"
        f"{get_text('help_ex2', user_lang)}\n"
        f"{get_text('help_ex3', user_lang)}\n"
        f"{get_text('help_ex4', user_lang)}\n\n"
        f"{get_text('cmd_help', user_lang)}\n"
        f"{get_text('cmd_info', user_lang)}\n"
        f"{get_text('cmd_language', user_lang)}"
    )

    await update.message.reply_text(help_text)


async def info_command(update: Update, context):
    """
    Handler para el comando /info

    Muestra informacion sobre el usuario y el bot.
    Util para debugging o dar contexto al usuario.
    """
    # Extraemos varios datos utiles del objeto update
    info_text = (
        "*Informacion del Bot*\n\n"
        # @ indica un username de Telegram
        f"- Usuario: @{update.effective_user.username}\n"
        # ID numerico unico de cada usuario
        f"- ID: `{update.effective_user.id}`\n"
        # ID del chat (puede ser diferente en grupos)
        f"- Chat ID: `{update.effective_chat.id}`\n"
        "- Plataforma: GCP Cloud Functions 2nd Gen\n"
        "- Framework: python-telegram-bot\n"
    )
    await update.message.reply_text(info_text, parse_mode='Markdown')

    # DATOS DISPONIBLES EN update:
    # - update.effective_user.first_name
    # - update.effective_user.last_name
    # - update.effective_user.language_code (ej: 'es', 'en')
    # - update.message.date (timestamp del mensaje)


async def language_command(update: Update, context):
    """
    Handler para el comando /language - FASE 4 UX

    Permite al usuario cambiar el idioma del bot con inline keyboard.
    Muestra botones para seleccionar Espanol o Ingles.
    """
    user = update.effective_user

    # Obtener idioma actual
    db_user = await get_or_create_user(
        telegram_id=user.id,
        username=user.username,
        first_name=user.first_name,
        language=user.language_code or DEFAULT_LANGUAGE
    )

    user_lang = db_user.get('language', 'es')

    # Crear inline keyboard con botones de idiomas (4 idiomas)
    keyboard = [
        [
            InlineKeyboardButton(
                "🇪🇸 Español",
                callback_data='lang_es'
            ),
            InlineKeyboardButton(
                "🇺🇸 English",
                callback_data='lang_en'
            )
        ],
        [
            InlineKeyboardButton(
                "🇧🇷 Português",
                callback_data='lang_pt'
            ),
            InlineKeyboardButton(
                "🇫🇷 Français",
                callback_data='lang_fr'
            )
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    # Enviar mensaje con botones
    await update.message.reply_text(
        get_text('language_select', user_lang),
        reply_markup=reply_markup
    )


async def language_callback(update: Update, context):
    """
    Handler para callbacks de botones de idioma.

    Cuando el usuario presiona un boton de idioma,
    se actualiza su preferencia en la base de datos.
    """
    query = update.callback_query
    user = query.from_user

    # Extraer idioma seleccionado del callback_data
    # callback_data format: 'lang_es', 'lang_en', 'lang_pt', 'lang_fr'
    selected_lang = query.data.split('_')[1]

    # Actualizar idioma en base de datos
    await save_preference(user.id, 'language', selected_lang)

    # Mensajes de confirmación en cada idioma
    confirmaciones = {
        'es': "✅ Idioma cambiado a Español.\n\n¿En qué puedo ayudarte?",
        'en': "✅ Language changed to English.\n\nHow can I help you?",
        'pt': "✅ Idioma alterado para Português.\n\nComo posso ajudá-lo?",
        'fr': "✅ Langue changée en Français.\n\nComment puis-je vous aider?"
    }

    # Confirmar cambio al usuario
    await query.answer()
    await query.edit_message_text(
        text=confirmaciones.get(selected_lang, confirmaciones['es'])
    )


async def eventos_command(update: Update, context):
    """
    Handler para el comando /eventos - FASE 5

    Muestra eventos culturales actuales en Cali.
    Lista los eventos de forma concisa con info clave.
    """
    user = update.effective_user

    db_user = await get_or_create_user(
        telegram_id=user.id,
        username=user.username,
        first_name=user.first_name,
        language=user.language_code or DEFAULT_LANGUAGE
    )

    user_lang = db_user.get('language', 'es')

    if user_lang == 'es':
        text = "📅 Eventos en Cali:\n\n"
        for evento_id, evento in list(EVENTOS.items())[:5]:
            text += f"🎉 {evento['nombre']}\n"
            text += f"📍 {evento.get('ubicacion', 'Varios lugares')}\n"
            if 'fecha' in evento:
                text += f"📆 {evento['fecha']}\n"
            text += "\n"
        text += "Preguntame por mas detalles de cualquier evento!"
    else:
        text = "📅 Events in Cali:\n\n"
        for evento_id, evento in list(EVENTOS.items())[:5]:
            text += f"🎉 {evento['nombre']}\n"
            text += f"📍 {evento.get('ubicacion', 'Various locations')}\n"
            if 'fecha' in evento:
                text += f"📆 {evento['fecha']}\n"
            text += "\n"
        text += "Ask me for more details about any event!"

    await update.message.reply_text(text)


async def lugares_command(update: Update, context):
    """
    Handler para el comando /lugares - FASE 5 UX

    Muestra categorias de lugares turisticos con inline keyboard.
    """
    user = update.effective_user

    db_user = await get_or_create_user(
        telegram_id=user.id,
        username=user.username,
        first_name=user.first_name,
        language=user.language_code or DEFAULT_LANGUAGE
    )

    user_lang = db_user.get('language', 'es')

    # Crear botones por categoria
    keyboard = [
        [
            InlineKeyboardButton("🏛 Monumentos", callback_data='cat_monumento'),
            InlineKeyboardButton("🎨 Arte", callback_data='cat_arte')
        ],
        [
            InlineKeyboardButton("🌳 Naturaleza", callback_data='cat_naturaleza'),
            InlineKeyboardButton("🏛 Museos", callback_data='cat_museo')
        ],
        [
            InlineKeyboardButton("📍 Ver Todos", callback_data='cat_todos')
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if user_lang == 'es':
        text = "Selecciona una categoria de lugares turisticos:"
    else:
        text = "Select a category of tourist places:"

    await update.message.reply_text(text, reply_markup=reply_markup)


async def lugares_callback(update: Update, context):
    """
    Handler para callbacks de categorias de lugares.
    """
    query = update.callback_query
    categoria = query.data.split('_')[1]

    await query.answer()

    if categoria == 'todos':
        text = "📍 Lugares Turisticos en Cali:\n\n"
        for lugar_id, lugar in list(LUGARES_TURISTICOS.items())[:5]:
            text += f"• {lugar['nombre']}\n"
        text += "\nPreguntame por cualquier lugar!"
    else:
        text = f"📍 Lugares - {categoria.title()}:\n\n"
        lugares_filtrados = [
            l for l in LUGARES_TURISTICOS.values()
            if l.get('categoria') == categoria
        ]
        for lugar in lugares_filtrados[:5]:
            text += f"• {lugar['nombre']}\n"
            if 'google_maps' in lugar:
                text += f"  🗺 {lugar['google_maps']}\n"
        if not lugares_filtrados:
            text += "No hay lugares en esta categoria por ahora."
        else:
            text += "\nPreguntame por mas detalles!"

    await query.edit_message_text(text)


async def emergencia_command(update: Update, context):
    """
    Handler para el comando /emergencia - FASE 5

    Info de seguridad y numeros de emergencia en Cali.
    """
    user = update.effective_user

    db_user = await get_or_create_user(
        telegram_id=user.id,
        username=user.username,
        first_name=user.first_name,
        language=user.language_code or DEFAULT_LANGUAGE
    )

    user_lang = db_user.get('language', 'es')

    if user_lang == 'es':
        text = """🚨 NUMEROS DE EMERGENCIA - CALI

📞 Linea unica de emergencias: 123
👮 Policia Nacional: 112
🚑 Cruz Roja: 132
🚒 Bomberos: 119
🏥 Urgencias: 125

⚠️ TIPS DE SEGURIDAD:
• Evita mostrar objetos de valor
• Usa taxis oficiales o apps (Uber, Beat)
• Zonas seguras: El Peñon, Granada, San Antonio (de dia)
• Evita caminar solo de noche

📍 Necesitas ayuda? Contactame!"""
    else:
        text = """🚨 EMERGENCY NUMBERS - CALI

📞 Emergency hotline: 123
👮 National Police: 112
🚑 Red Cross: 132
🚒 Fire Department: 119
🏥 Emergencies: 125

⚠️ SAFETY TIPS:
• Avoid showing valuables
• Use official taxis or apps (Uber, Beat)
• Safe areas: El Peñon, Granada, San Antonio (daytime)
• Avoid walking alone at night

📍 Need help? Contact me!"""

    await update.message.reply_text(text)


async def quick_buttons_callback(update: Update, context):
    """
    Handler para botones rapidos del /start - FASE 5 UX
    """
    query = update.callback_query
    action = query.data.split('_')[1]

    await query.answer()

    user = query.from_user
    db_user = await get_or_create_user(
        telegram_id=user.id,
        username=user.username,
        first_name=user.first_name,
        language=user.language_code or DEFAULT_LANGUAGE
    )
    user_lang = db_user.get('language', 'es')

    if action == 'lugares':
        # Mostrar menu de lugares
        keyboard = [
            [
                InlineKeyboardButton("🏛 Monumentos", callback_data='cat_monumento'),
                InlineKeyboardButton("🎨 Arte", callback_data='cat_arte')
            ],
            [
                InlineKeyboardButton("🌳 Naturaleza", callback_data='cat_naturaleza'),
                InlineKeyboardButton("🏛 Museos", callback_data='cat_museo')
            ],
            [
                InlineKeyboardButton("📍 Ver Todos", callback_data='cat_todos')
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        text = "Selecciona una categoria:" if user_lang == 'es' else "Select a category:"
        await query.edit_message_text(text, reply_markup=reply_markup)

    elif action == 'eventos':
        # Mostrar eventos
        if user_lang == 'es':
            text = "📅 Eventos en Cali:\n\n"
            for evento_id, evento in list(EVENTOS.items())[:5]:
                text += f"🎉 {evento['nombre']}\n"
                if 'fecha' in evento:
                    text += f"📆 {evento['fecha']}\n"
                text += "\n"
        else:
            text = "📅 Events in Cali:\n\n"
            for evento_id, evento in list(EVENTOS.items())[:5]:
                text += f"🎉 {evento['nombre']}\n"
                if 'fecha' in evento:
                    text += f"📆 {evento['fecha']}\n"
                text += "\n"
        await query.edit_message_text(text)

    elif action == 'emergencia':
        # Mostrar info de emergencia
        if user_lang == 'es':
            text = """🚨 EMERGENCIAS - CALI

📞 Linea de emergencias: 123
👮 Policia: 112
🚑 Cruz Roja: 132
🚒 Bomberos: 119

Mantente seguro!"""
        else:
            text = """🚨 EMERGENCY - CALI

📞 Emergency line: 123
👮 Police: 112
🚑 Red Cross: 132
🚒 Fire Dept: 119

Stay safe!"""
        await query.edit_message_text(text)

    elif action == 'help':
        # Mostrar ayuda resumida
        if user_lang == 'es':
            text = """ℹ️ COMANDOS DISPONIBLES:

/lugares - Lugares turisticos
/eventos - Eventos culturales
/emergencia - Numeros de emergencia
/language - Cambiar idioma
/help - Ayuda completa

O simplemente preguntame lo que necesites!"""
        else:
            text = """ℹ️ AVAILABLE COMMANDS:

/lugares - Tourist places
/eventos - Cultural events
/emergencia - Emergency numbers
/language - Change language
/help - Complete help

Or just ask me what you need!"""
        await query.edit_message_text(text)


async def echo_command(update: Update, context):
    """
    Handler para el comando /echo [texto]

    Ejemplo de como recibir ARGUMENTOS en un comando.
    context.args contiene una lista de palabras despues del comando.

    EJEMPLO:
    Usuario envia: /echo Hola mundo
    context.args sera: ['Hola', 'mundo']
    """
    # Verificar si el usuario paso argumentos
    if context.args:
        # Unir todas las palabras con espacios
        text = ' '.join(context.args)
        await update.message.reply_text(f"Eco: {text}")
    else:
        # Si no hay argumentos, mostrar mensaje de uso
        await update.message.reply_text(
            "Uso: /echo [tu texto aqui]\n"
            "Ejemplo: /echo Hola mundo"
        )

    # PATRON IMPORTANTE:
    # Siempre validar la entrada del usuario antes de procesarla
    # Dar mensajes de error claros y ejemplos de uso correcto

    # COMO EXTENDER:
    # - Validar numero de argumentos: if len(context.args) != 2
    # - Convertir tipos: numero = int(context.args[0])
    # - Buscar en base de datos usando los argumentos


# ============================================================================
# SECCION 4: HANDLERS - BOTONES INTERACTIVOS
# ============================================================================

async def button_command(update: Update, context):
    """
    Handler para el comando /button

    Muestra botones INLINE (dentro del mensaje).
    Los botones pueden hacer dos cosas:
    1. Enviar callback_data (datos internos) - para logica del bot
    2. Abrir una URL (link externo) - para redireccionar
    """
    # Estructura de botones: lista de listas
    # Cada lista interna es una FILA de botones
    keyboard = [
        # Primera fila: 2 botones lado a lado
        [
            InlineKeyboardButton("Opcion 1", callback_data='opt_1'),
            InlineKeyboardButton("Opcion 2", callback_data='opt_2'),
        ],
        # Segunda fila: 1 boton centrado
        [
            InlineKeyboardButton("Opcion 3", callback_data='opt_3'),
        ],
        # Tercera fila: boton que abre URL
        [
            InlineKeyboardButton("Visitar Website", url='https://telegram.org'),
        ]
    ]

    # InlineKeyboardMarkup organiza los botones
    reply_markup = InlineKeyboardMarkup(keyboard)

    # Enviar mensaje con botones adjuntos
    await update.message.reply_text(
        'Que opcion prefieres?',
        reply_markup=reply_markup
    )

    # NOTA: callback_data tiene limite de 64 bytes
    # Para datos grandes, usa IDs y busca en base de datos

    # EJEMPLO DE BOTONES DINAMICOS:
    # opciones = obtener_opciones_de_db()
    # keyboard = [[InlineKeyboardButton(op.nombre, callback_data=op.id)]
    #             for op in opciones]


async def button_callback(update: Update, context):
    """
    Handler para RESPONDER a clicks en botones inline

    Cuando un usuario hace click en un boton con callback_data,
    este handler procesa la accion.

    FLUJO:
    1. Usuario hace click en boton
    2. Telegram envia un CallbackQuery (no un Message)
    3. Este handler se ejecuta
    4. Editamos o respondemos al mensaje original
    """
    # El callback query contiene los datos del boton clickeado
    query = update.callback_query

    # IMPORTANTE: Siempre llamar a answer() para confirmar la recepcion
    # Si no lo haces, el usuario vera un "reloj cargando" por 30 segundos
    await query.answer()
    # Opcionalmente puedes mostrar una notificacion:
    # await query.answer("Procesando tu seleccion...")

    # Diccionario de respuestas segun el callback_data recibido
    # Esto es un PATRON DE ESTRATEGIA simple
    responses = {
        'opt_1': 'Elegiste la Opcion 1',
        'opt_2': 'Elegiste la Opcion 2',
        'opt_3': 'Elegiste la Opcion 3',
    }

    # query.data contiene el callback_data del boton clickeado
    # .get() con valor por defecto previene errores si el dato no existe
    response = responses.get(query.data, 'Opcion desconocida')

    # edit_message_text REEMPLAZA el texto del mensaje original
    # Esto da la sensacion de una UI reactiva
    await query.edit_message_text(text=response)

    # ALTERNATIVAS:
    # - query.message.reply_text() - envia un NUEVO mensaje
    # - query.edit_message_reply_markup() - cambia solo los botones

    # CASO DE USO AVANZADO:
    # if query.data == 'comprar_producto':
    #     producto_id = query.data.split('_')[1]
    #     procesar_compra(update.effective_user.id, producto_id)
    #     await query.edit_message_text("Compra realizada!")


# ============================================================================
# SECCION 5: HANDLERS - MENSAJES DE TEXTO
# ============================================================================

async def handle_message(update: Update, context):
    """
    Handler para mensajes de texto - SISTEMA MULTI-AGENTE + MEMORIA

    FLUJO MULTI-AGENTE:
    1. Obtener usuario y contexto
    2. Analizar mensaje con Memory Manager
    3. Sistema multi-agente procesa query
       - Coordinador detecta intent
       - Ejecuta agentes apropiados (parallel/sequential)
       - Sintetizador combina resultados
    4. Responder al usuario con personalización
    """
    user = update.effective_user
    user_message = update.message.text

    try:
        # PASO 1: DETECCIÓN AUTOMÁTICA DE IDIOMA (solo primer mensaje)
        from language_detector import detectar_idioma_completo

        # Obtener o crear usuario
        db_user = await get_or_create_user(
            telegram_id=user.id,
            username=user.username,
            first_name=user.first_name,
            language=user.language_code or DEFAULT_LANGUAGE
        )

        # Si el usuario es nuevo o no tiene idioma configurado, detectar automáticamente
        user_lang = db_user.get('language')
        if not user_lang or user_lang == DEFAULT_LANGUAGE:
            # Detectar idioma del mensaje
            idioma_detectado = detectar_idioma_completo(user_message, user)

            # Si se detectó un idioma diferente, actualizar
            if idioma_detectado and idioma_detectado != user_lang:
                logger.info(f"🌍 Idioma auto-detectado para usuario {user.id}: {idioma_detectado}")
                await save_preference(user.id, 'language', idioma_detectado)
                # Actualizar db_user con el nuevo idioma
                db_user['language'] = idioma_detectado

        # PASO 2: SISTEMA DE MEMORIA - Analizar mensaje
        from memory_manager import get_memory_manager, get_personalized_greeting

        memory_manager = get_memory_manager()
        message_analysis = await memory_manager.analyze_message(user.id, user_message)

        # Obtener contexto conversacional
        memory_context = await memory_manager.get_conversation_context(user.id, max_messages=5)

        # PASO 3: Obtener historial de conversacion (solo ultimos 3)
        conversation_history = await get_conversation_history(
            user_id=user.id,
            limit=3
        )

        logger.info(f"Usuario {user.id} envio: {user_message}")
        logger.info(f"Análisis memoria: {message_analysis}")

        # Mostrar indicador de "escribiendo..."
        await update.message.chat.send_action("typing")

        # PASO 4: SISTEMA MULTI-AGENTE
        multi_agent = get_multi_agent_system()

        result = await multi_agent.process_query(
            user_message=user_message,
            language=db_user.get('language', 'es'),
            user_context={
                'conversation_history': conversation_history,
                'user_id': user.id,
                'memory_context': memory_context,  # Nuevo: contexto de memoria
                'is_follow_up': message_analysis.get('is_follow_up', False),
                'detected_interests': message_analysis.get('detected_interests', [])
            }
        )

        gemini_response = result.final_response

        logger.info(f"Multi-Agent respondio: workflow={result.workflow_type}, "
                   f"agents={result.agents_used}, time={result.total_time_ms}ms")
        logger.info(f"Respuesta: {gemini_response[:100]}...")

        # PASO 5: Agregar recomendaciones personalizadas (ocasionalmente)
        # Si la conversación es larga, agregar sugerencias
        user_profile = memory_manager.get_user_profile(user.id)
        if user_profile.get('total_topics', 0) > 5 and user_profile.get('total_topics', 0) % 5 == 0:
            # Cada 5 mensajes, agregar recomendación
            recommendations = await memory_manager.generate_personalized_recommendations(user.id)
            if recommendations:
                gemini_response += "\n\n" + "\n".join(recommendations)
                logger.info(f"Agregadas {len(recommendations)} recomendaciones personalizadas")

        # PASO 6: Guardar mensaje del usuario y respuesta en BD
        await save_message(user.id, 'user', user_message)
        await save_message(user.id, 'assistant', gemini_response)

        # PASO 5: Enviar respuesta al usuario con formato Markdown
        # Dividir mensajes largos (Telegram tiene limite de 4096 caracteres)
        if len(gemini_response) > 4000:
            # Dividir en chunks
            chunks = [gemini_response[i:i+4000]
                     for i in range(0, len(gemini_response), 4000)]
            for chunk in chunks:
                try:
                    await update.message.reply_text(chunk, parse_mode='Markdown')
                except Exception as markdown_error:
                    # Si falla el Markdown, enviar sin formato
                    logger.warning(f"Markdown parse error, enviando sin formato: {markdown_error}")
                    await update.message.reply_text(chunk)
        else:
            try:
                await update.message.reply_text(gemini_response, parse_mode='Markdown')
            except Exception as markdown_error:
                # Si falla el Markdown, enviar sin formato
                logger.warning(f"Markdown parse error, enviando sin formato: {markdown_error}")
                await update.message.reply_text(gemini_response)

    except Exception as e:
        # Manejo de errores especifico para Gemini
        logger.error(f"Error en handle_message con Gemini: {str(e)}", exc_info=True)
        await update.message.reply_text(
            "Disculpa, tuve un problema procesando tu mensaje. "
            "Por favor intenta de nuevo en un momento."
        )

    # FASE 3: Aqui agregaremos:
    # - Scraping de informacion de VisitCali.travel
    # - Base de conocimiento de lugares turisticos
    # - Informacion de eventos en tiempo real
    # - Recomendaciones personalizadas basadas en preferencias


# ============================================================================
# SECCION 6: HANDLER DE ERRORES
# ============================================================================

async def error_handler(update: Update, context):
    """
    Handler global de errores

    Se ejecuta cuando cualquier otro handler lanza una excepcion.
    CRITICO para mantener el bot funcionando a pesar de errores.

    MEJORES PRACTICAS:
    1. Loggear el error completo para debugging
    2. Notificar al usuario de forma amigable
    3. NO revelar detalles tecnicos al usuario (seguridad)
    4. Considerar notificar al admin en errores criticos
    """
    # Loggear el error con traceback completo
    logger.error(f"Error: {context.error}")

    # Verificar que hay un mensaje al cual responder
    # (puede no haberlo en ciertos tipos de updates)
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "Ocurrio un error procesando tu mensaje. "
            "Por favor intenta de nuevo."
        )

    # EXTENSION RECOMENDADA:
    # Notificar al admin en errores criticos
    # ADMIN_CHAT_ID = 123456789
    # await context.bot.send_message(
    #     chat_id=ADMIN_CHAT_ID,
    #     text=f"ERROR en bot:\n{context.error}"
    # )


# ============================================================================
# SECCION 7: FUNCION PRINCIPAL - CLOUD FUNCTIONS
# ============================================================================
# Esta es la parte mas importante para entender como funciona en Cloud Functions

@functions_framework.http
def webhook(request):
    """
    FUNCION PRINCIPAL - Entry point de Cloud Functions

    CONCEPTO CLAVE: Cloud Functions es SERVERLESS
    - No hay un proceso del bot corriendo 24/7
    - La funcion se ejecuta SOLO cuando llega un request HTTP
    - Cada request es INDEPENDIENTE (stateless)
    - Por eso debemos inicializar y limpiar en cada invocacion

    FLUJO DE EJECUCION:
    1. Telegram detecta nuevo mensaje
    2. Telegram hace HTTP POST a esta URL con los datos
    3. Cloud Functions ejecuta esta funcion
    4. Procesamos el mensaje
    5. Respondemos con codigo HTTP
    6. Cloud Functions termina la ejecucion

    IMPORTANTE: Esta funcion debe ser RAPIDA
    - Cloud Functions cobra por tiempo de ejecucion
    - Telegram espera respuesta en < 60 segundos
    - Para tareas largas, usar Cloud Tasks o Pub/Sub
    """
    try:
        # ====================================================================
        # PASO 1: CREAR Y CONFIGURAR LA APLICACION DEL BOT
        # ====================================================================

        # Application es el "cerebro" del bot
        # Builder pattern: permite configurar opciones antes de .build()
        application = Application.builder().token(TELEGRAM_TOKEN).build()

        # Aqui podrias agregar configuraciones adicionales:
        # .token(TELEGRAM_TOKEN)
        # .concurrent_updates(True)  # Procesar multiples updates en paralelo
        # .rate_limiter(...)         # Limitar requests a la API
        # .build()

        # ====================================================================
        # PASO 2: REGISTRAR TODOS LOS HANDLERS
        # ====================================================================
        # Los handlers se evaluan en ORDEN de registro
        # El primer handler que coincida procesara el mensaje

        # Handlers de COMANDOS especificos
        # CommandHandler("nombre_comando", funcion_handler)
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(CommandHandler("help", help_command))
        application.add_handler(CommandHandler("info", info_command))
        application.add_handler(CommandHandler("language", language_command))
        application.add_handler(CommandHandler("eventos", eventos_command))
        application.add_handler(CommandHandler("lugares", lugares_command))
        application.add_handler(CommandHandler("emergencia", emergencia_command))
        application.add_handler(CommandHandler("echo", echo_command))
        application.add_handler(CommandHandler("button", button_command))

        # Handler de CALLBACKS (clicks en botones)
        # IMPORTANTE: Los callbacks especificos deben ir primero con sus patterns
        application.add_handler(CallbackQueryHandler(language_callback, pattern='^lang_'))
        application.add_handler(CallbackQueryHandler(lugares_callback, pattern='^cat_'))
        application.add_handler(CallbackQueryHandler(quick_buttons_callback, pattern='^quick_'))
        application.add_handler(CallbackQueryHandler(button_callback))

        # Handler de MENSAJES DE TEXTO normales
        # filters.TEXT: solo mensajes de texto
        # ~filters.COMMAND: excluir comandos (que empiezan con /)
        # El operador & combina filtros (AND logico)
        application.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
        )

        # OTROS FILTROS UTILES:
        # - filters.PHOTO: mensajes con fotos
        # - filters.Document: archivos
        # - filters.VOICE: mensajes de voz
        # - filters.Regex(r'patron'): texto que coincida con regex
        # - filters.User(user_id): mensajes de usuario especifico

        # Handler de ERRORES (debe ser el ultimo)
        application.add_error_handler(error_handler)

        # ====================================================================
        # PASO 3: PROCESAR LA PETICION HTTP
        # ====================================================================

        # Verificar que es un POST (Telegram siempre usa POST)
        if request.method == "POST":

            # Obtener el JSON del body del request
            # force=True ignora el Content-Type header
            update_data = request.get_json(force=True)

            # Loggear para debugging (se ve en Cloud Functions logs)
            logger.info(f"Actualizacion recibida: {json.dumps(update_data, indent=2)}")

            # Convertir el JSON a un objeto Update de python-telegram-bot
            # de_json() deserializa el JSON a clases Python
            update = Update.de_json(update_data, application.bot)

            # ================================================================
            # PASO 4: PROCESAMIENTO ASINCRONO (LA PARTE CRITICA)
            # ================================================================

            # Definir una funcion async que hace el trabajo
            async def process():
                """
                Funcion interna que maneja el ciclo de vida completo
                de la aplicacion para este request.
                """
                # INICIALIZAR: Prepara conexiones, recursos, etc.
                # Esto es OBLIGATORIO en python-telegram-bot 20.x
                await application.initialize()

                # PROCESAR: El bot analiza el update y llama al handler correcto
                # Aqui es donde se ejecutan nuestras funciones start_command, etc.
                await application.process_update(update)

                # LIMPIAR: Cierra conexiones, libera recursos
                # Importante para no dejar conexiones abiertas
                await application.shutdown()

                # PATRON: Initialize -> Process -> Shutdown
                # Este patron es comun en sistemas con recursos limitados

            # Ejecutar la funcion async en el event loop
            # asyncio.run() crea un nuevo event loop, ejecuta la coroutine,
            # y cierra el loop al terminar
            asyncio.run(process())

            # Responder a Telegram con codigo 200 OK
            # FORMATO CLOUD FUNCTIONS GEN2: tupla (body, status_code)
            # NO usar diccionario como en Gen1
            return ("OK", 200)

        else:
            # Si no es POST, rechazar (Telegram nunca usa GET)
            return ("Method Not Allowed", 405)

    except Exception as e:
        # ====================================================================
        # MANEJO DE ERRORES GLOBAL
        # ====================================================================

        # Loggear error completo con traceback
        # exc_info=True incluye el stack trace
        logger.error(f"Error en webhook: {str(e)}", exc_info=True)

        # Responder con error 500
        # Telegram reintentara el envio si recibe 5xx
        return (f"Error: {str(e)}", 500)


# ============================================================================
# NOTAS FINALES PARA ADAPTACION
# ============================================================================

"""
COMO ADAPTAR ESTE CODIGO A TUS NECESIDADES:

1. AGREGAR NUEVOS COMANDOS:
   - Crea una funcion async similar a start_command
   - Registrala con application.add_handler(CommandHandler(...))

2. INTEGRAR BASE DE DATOS:
   - Import tu ORM (SQLAlchemy, Django ORM, etc.)
   - Conecta en cada funcion o usa context.application.bot_data
   - Recuerda cerrar conexiones (use context managers)

3. LLAMAR APIS EXTERNAS:
   - Usa librerias async como httpx o aiohttp
   - Ejemplo:
     import httpx
     async with httpx.AsyncClient() as client:
         response = await client.get("https://api.example.com")

4. MANEJAR ESTADOS DE CONVERSACION:
   - Usa context.user_data para guardar estado por usuario
   - O usa ConversationHandler (mas avanzado)
   - Ejemplo: context.user_data['esperando'] = 'nombre'

5. AUTENTICACION DE USUARIOS:
   - Verifica update.effective_user.id contra tu lista
   - Usa decoradores para proteger comandos
   - Implementa sistema de roles/permisos

6. PROCESAMIENTO LARGO:
   - Si una tarea toma >30 segundos, usa:
     * Cloud Tasks para procesamiento asincrono
     * Pub/Sub para arquitectura event-driven
     * Cloud Run para mas recursos
   - Responde inmediatamente al usuario y notifica cuando termine

7. MULTIMEDIA:
   - Enviar foto: await update.message.reply_photo(photo=open('foto.jpg', 'rb'))
   - Enviar documento: await update.message.reply_document(...)
   - Recibir foto: if update.message.photo: ...

8. INLINE QUERIES:
   - Para bots tipo @mention en cualquier chat
   - Agrega InlineQueryHandler
   - Responde con resultados de busqueda

PATRONES DE DISEÑO APLICADOS:

- Handler Pattern: Cada tipo de mensaje tiene su handler
- Strategy Pattern: Diferentes respuestas segun callback_data
- Dependency Injection: Context inyecta dependencias a handlers
- Singleton (de facto): Una Application instance por request
- Builder Pattern: Application.builder()...build()

RECURSOS PARA APRENDER MAS:

- Docs oficiales: https://docs.python-telegram-bot.org
- Ejemplos: https://github.com/python-telegram-bot/python-telegram-bot/tree/master/examples
- Telegram Bot API: https://core.telegram.org/bots/api
- Asyncio tutorial: https://realpython.com/async-io-python/
"""
