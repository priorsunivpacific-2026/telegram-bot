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

# Validacion temprana: fallar rapido si no hay configuracion
if not TELEGRAM_TOKEN:
    raise ValueError("TELEGRAM_TOKEN no esta configurado en las variables de entorno")
# Esto previene errores confusos mas adelante


# ============================================================================
# SECCION 3: HANDLERS - COMANDOS
# ============================================================================
# Los handlers son funciones que responden a eventos especificos
# IMPORTANTE: Todos los handlers deben ser funciones ASYNC (asincronas)
# porque el SDK de Telegram usa asyncio para operaciones de red

async def start_command(update: Update, context):
    """
    Handler para el comando /start

    Este es tipicamente el primer comando que un usuario envia.
    Debe ser amigable y explicar que hace el bot.

    PARAMETROS:
    - update: Objeto con toda la informacion del mensaje recibido
    - context: Contexto de la conversacion (datos del usuario, bot, etc.)

    PATRON DE USO:
    1. Extraer informacion del update
    2. Preparar la respuesta
    3. Enviar la respuesta con await (operacion asincrona)
    """
    # update.effective_user contiene info del usuario que envio el mensaje
    user = update.effective_user

    # f-strings permiten interpolar variables en strings
    # \n\n crea saltos de linea para mejor legibilidad
    welcome_text = (
        f"Hola {user.first_name}!\n\n"
        "Soy un bot de ejemplo corriendo en GCP Cloud Functions.\n\n"
        "Comandos disponibles:\n"
        "/start - Mensaje de bienvenida\n"
        "/help - Ver ayuda\n"
        "/info - Informacion del bot\n"
        "/button - Ver botones inline\n"
        "/echo [texto] - Repetir texto\n"
    )

    # await es OBLIGATORIO para operaciones asincronas
    # reply_text envia una respuesta al chat donde se recibio el mensaje
    await update.message.reply_text(welcome_text)

    # COMO ADAPTAR:
    # - Cambia welcome_text para tu caso de uso
    # - Agrega logica de base de datos: guardar nuevo usuario
    # - Envia mensajes multimedia: await update.message.reply_photo(...)


async def help_command(update: Update, context):
    """
    Handler para el comando /help

    Muestra ayuda sobre como usar el bot.
    Este ejemplo usa Markdown para formatear el texto.
    """
    help_text = (
        "*Ayuda del Bot*\n\n"  # *texto* = negrita en Markdown
        "Este bot puede hacer lo siguiente:\n"
        "- Responder a comandos\n"
        "- Procesar mensajes de texto\n"
        "- Mostrar botones interactivos\n"
        "- Y mucho mas!\n\n"
        "Envia /start para comenzar"
    )

    # parse_mode='Markdown' permite usar formato especial:
    # *negrita* _italica_ `codigo` [link](url)
    await update.message.reply_text(help_text, parse_mode='Markdown')

    # ALTERNATIVAS:
    # - parse_mode='HTML' para usar <b>negrita</b> <i>italica</i>
    # - parse_mode='MarkdownV2' (version mas estricta, requiere escapar caracteres)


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
    Handler para mensajes de texto NORMALES (no comandos)

    Este es un "catch-all" para cualquier texto que no sea un comando.
    Aqui puedes implementar:
    - Conversaciones con IA
    - Busquedas de informacion
    - Procesamiento de lenguaje natural
    - Maquinas de estado (conversaciones multi-paso)
    """
    # Convertir a minusculas para comparaciones case-insensitive
    text = update.message.text.lower()
    user = update.effective_user.first_name

    # Sistema simple de respuestas basado en PALABRAS CLAVE
    # Esto es un NLP (Natural Language Processing) muy basico

    # Detectar saludos
    if 'hola' in text or 'hey' in text:
        await update.message.reply_text(f"Hola {user}! Como estas?")

    # Detectar despedidas
    elif 'adios' in text or 'chao' in text:
        await update.message.reply_text(f"Hasta luego {user}!")

    # Detectar agradecimientos
    elif 'gracias' in text:
        await update.message.reply_text("De nada!")

    # Detectar preguntas (contienen '?')
    elif '?' in text:
        await update.message.reply_text(
            "Interesante pregunta...\n"
            "Usa /help para ver que puedo hacer."
        )

    # Respuesta por defecto
    else:
        await update.message.reply_text(
            f"Recibi tu mensaje: '{text}'\n"
            "Usa /help para ver los comandos disponibles."
        )

    # COMO MEJORAR ESTE HANDLER:
    #
    # 1. INTEGRACION CON IA:
    #    from openai import OpenAI
    #    respuesta = openai.chat.completions.create(
    #        model="gpt-4",
    #        messages=[{"role": "user", "content": text}]
    #    )
    #
    # 2. MAQUINA DE ESTADOS (conversaciones):
    #    estado = context.user_data.get('estado', 'inicio')
    #    if estado == 'esperando_nombre':
    #        context.user_data['nombre'] = text
    #        context.user_data['estado'] = 'esperando_edad'
    #
    # 3. BUSQUEDA EN BASE DE DATOS:
    #    resultados = buscar_en_db(text)
    #    if resultados:
    #        await update.message.reply_text(f"Encontre: {resultados}")
    #
    # 4. EXPRESIONES REGULARES:
    #    import re
    #    if re.match(r'\d{4}-\d{2}-\d{2}', text):  # Fecha formato YYYY-MM-DD
    #        fecha = datetime.strptime(text, '%Y-%m-%d')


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
        application.add_handler(CommandHandler("echo", echo_command))
        application.add_handler(CommandHandler("button", button_command))

        # Handler de CALLBACKS (clicks en botones)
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

            import asyncio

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
