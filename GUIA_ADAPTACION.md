# Guía de Adaptación del Bot de Telegram

Esta guía te ayudará a entender y adaptar el código del bot a tus necesidades específicas.

---

## Índice

1. [Conceptos Fundamentales](#conceptos-fundamentales)
2. [Ejemplos Prácticos](#ejemplos-prácticos)
3. [Patrones Comunes](#patrones-comunes)
4. [Integración con Bases de Datos](#integración-con-bases-de-datos)
5. [Integración con APIs](#integración-con-apis)
6. [Manejo de Estados](#manejo-de-estados)
7. [Seguridad y Autenticación](#seguridad-y-autenticación)
8. [Troubleshooting](#troubleshooting)

---

## Conceptos Fundamentales

### ¿Qué es Async/Await?

Python usa **programación asíncrona** para operaciones que pueden tardar (como requests HTTP). En lugar de bloquear el programa esperando una respuesta, `async/await` permite que otras tareas se ejecuten mientras esperamos.

```python
# ❌ Forma síncrona (bloquea todo)
def get_data():
    response = requests.get("https://api.example.com")  # Espera aquí
    return response.json()

# ✅ Forma asíncrona (no bloquea)
async def get_data():
    async with httpx.AsyncClient() as client:
        response = await client.get("https://api.example.com")  # Puede hacer otras cosas mientras espera
        return response.json()
```

**Regla de oro:** Si una función usa `await`, debe ser declarada con `async def`.

### ¿Qué es un Handler?

Un **handler** es una función que se ejecuta cuando ocurre un evento específico:

```python
# Este handler se ejecuta cuando alguien envía /start
async def start_command(update: Update, context):
    await update.message.reply_text("Hola!")

# Registrar el handler
application.add_handler(CommandHandler("start", start_command))
```

### ¿Qué contiene el objeto Update?

El objeto `Update` tiene toda la información del mensaje:

```python
update.message.text              # "Hola bot"
update.effective_user.id         # 123456789
update.effective_user.first_name # "Juan"
update.effective_chat.id         # 123456789
update.callback_query            # Datos de botones clickeados
```

---

## Ejemplos Prácticos

### Ejemplo 1: Bot con Base de Datos (SQLite)

```python
import sqlite3
from telegram import Update
from telegram.ext import CommandHandler

# Crear/conectar base de datos
def init_db():
    conn = sqlite3.connect('bot.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (user_id INTEGER PRIMARY KEY,
                  username TEXT,
                  first_seen TEXT)''')
    conn.commit()
    conn.close()

# Handler que guarda usuarios
async def start_command(update: Update, context):
    user = update.effective_user

    # Guardar en DB
    conn = sqlite3.connect('bot.db')
    c = conn.cursor()
    c.execute('''INSERT OR IGNORE INTO users
                 VALUES (?, ?, datetime('now'))''',
              (user.id, user.username))
    conn.commit()
    conn.close()

    await update.message.reply_text(
        f"Hola {user.first_name}! Te registré en mi base de datos."
    )

# Handler que muestra estadísticas
async def stats_command(update: Update, context):
    conn = sqlite3.connect('bot.db')
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM users')
    count = c.fetchone()[0]
    conn.close()

    await update.message.reply_text(f"Usuarios registrados: {count}")
```

### Ejemplo 2: Bot que Llama una API Externa

```python
import httpx
from telegram import Update

async def weather_command(update: Update, context):
    """
    Comando: /weather ciudad
    Ejemplo: /weather Santiago
    """
    if not context.args:
        await update.message.reply_text("Uso: /weather [ciudad]")
        return

    city = ' '.join(context.args)

    # Llamar a API del clima (ejemplo con OpenWeatherMap)
    API_KEY = "tu_api_key_aqui"
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

    async with httpx.AsyncClient() as client:
        response = await client.get(url)

        if response.status_code == 200:
            data = response.json()
            temp = data['main']['temp']
            description = data['weather'][0]['description']

            await update.message.reply_text(
                f"Clima en {city}:\n"
                f"Temperatura: {temp}°C\n"
                f"Condición: {description}"
            )
        else:
            await update.message.reply_text("Ciudad no encontrada")
```

### Ejemplo 3: Bot con Menú Dinámico

```python
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup

# Supongamos que tienes una lista de productos
PRODUCTOS = [
    {"id": 1, "nombre": "Pizza", "precio": 12.99},
    {"id": 2, "nombre": "Hamburguesa", "precio": 8.99},
    {"id": 3, "nombre": "Ensalada", "precio": 6.99},
]

async def menu_command(update: Update, context):
    """Mostrar menú dinámico desde una lista"""
    keyboard = []

    # Crear un botón por cada producto
    for producto in PRODUCTOS:
        button = InlineKeyboardButton(
            f"{producto['nombre']} - ${producto['precio']}",
            callback_data=f"comprar_{producto['id']}"
        )
        keyboard.append([button])  # Cada botón en su fila

    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "¿Qué te gustaría ordenar?",
        reply_markup=reply_markup
    )

async def comprar_callback(update: Update, context):
    """Procesar la compra"""
    query = update.callback_query
    await query.answer()

    # Extraer el ID del producto del callback_data
    producto_id = int(query.data.split('_')[1])

    # Buscar el producto
    producto = next((p for p in PRODUCTOS if p['id'] == producto_id), None)

    if producto:
        await query.edit_message_text(
            f"¡Pedido confirmado!\n"
            f"{producto['nombre']} - ${producto['precio']}\n"
            f"Procesando pago..."
        )
```

### Ejemplo 4: Bot con Conversación Multi-Paso

```python
from telegram import Update
from telegram.ext import ConversationHandler, CommandHandler, MessageHandler, filters

# Definir estados de la conversación
PREGUNTANDO_NOMBRE, PREGUNTANDO_EDAD, PREGUNTANDO_CIUDAD = range(3)

async def registro_start(update: Update, context):
    """Iniciar registro"""
    await update.message.reply_text("¡Hola! Vamos a registrarte. ¿Cuál es tu nombre?")
    return PREGUNTANDO_NOMBRE

async def recibir_nombre(update: Update, context):
    """Guardar nombre y preguntar edad"""
    nombre = update.message.text
    context.user_data['nombre'] = nombre

    await update.message.reply_text(
        f"Encantado, {nombre}. ¿Cuántos años tienes?"
    )
    return PREGUNTANDO_EDAD

async def recibir_edad(update: Update, context):
    """Guardar edad y preguntar ciudad"""
    try:
        edad = int(update.message.text)
        context.user_data['edad'] = edad

        await update.message.reply_text("¿De qué ciudad eres?")
        return PREGUNTANDO_CIUDAD
    except ValueError:
        await update.message.reply_text("Por favor ingresa un número válido.")
        return PREGUNTANDO_EDAD

async def recibir_ciudad(update: Update, context):
    """Guardar ciudad y finalizar"""
    ciudad = update.message.text
    context.user_data['ciudad'] = ciudad

    # Mostrar resumen
    await update.message.reply_text(
        f"Registro completo!\n"
        f"Nombre: {context.user_data['nombre']}\n"
        f"Edad: {context.user_data['edad']}\n"
        f"Ciudad: {context.user_data['ciudad']}"
    )

    # Aquí guardarías en base de datos
    # guardar_usuario(context.user_data)

    return ConversationHandler.END

async def cancelar(update: Update, context):
    """Cancelar el registro"""
    await update.message.reply_text("Registro cancelado.")
    return ConversationHandler.END

# Configurar el ConversationHandler
conversation_handler = ConversationHandler(
    entry_points=[CommandHandler('registro', registro_start)],
    states={
        PREGUNTANDO_NOMBRE: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_nombre)],
        PREGUNTANDO_EDAD: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_edad)],
        PREGUNTANDO_CIUDAD: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_ciudad)],
    },
    fallbacks=[CommandHandler('cancelar', cancelar)]
)

# Registrar en la aplicación
application.add_handler(conversation_handler)
```

---

## Patrones Comunes

### Patrón 1: Validación de Entrada

```python
async def edad_command(update: Update, context):
    """Comando que requiere un argumento numérico"""

    # Validar que hay argumentos
    if not context.args:
        await update.message.reply_text(
            "❌ Uso: /edad [tu edad]\n"
            "Ejemplo: /edad 25"
        )
        return

    # Validar que es un número
    try:
        edad = int(context.args[0])
    except ValueError:
        await update.message.reply_text("❌ Por favor ingresa un número válido")
        return

    # Validar rango
    if edad < 0 or edad > 120:
        await update.message.reply_text("❌ Edad inválida")
        return

    # Procesar
    await update.message.reply_text(f"✅ Tu edad es {edad} años")
```

### Patrón 2: Autorización de Usuarios

```python
# Lista de admins (en producción, usa base de datos)
ADMINS = [123456789, 987654321]

def admin_only(func):
    """Decorador para comandos solo de admin"""
    async def wrapper(update: Update, context):
        user_id = update.effective_user.id

        if user_id not in ADMINS:
            await update.message.reply_text("⛔ No tienes permiso para este comando")
            return

        return await func(update, context)

    return wrapper

@admin_only
async def admin_stats(update: Update, context):
    """Comando solo para admins"""
    await update.message.reply_text("Estadísticas del bot...")
```

### Patrón 3: Manejo de Errores Específicos

```python
async def safe_command(update: Update, context):
    """Comando con manejo robusto de errores"""
    try:
        # Operación que puede fallar
        resultado = await operacion_riesgosa()
        await update.message.reply_text(f"Éxito: {resultado}")

    except ConnectionError:
        await update.message.reply_text(
            "❌ Error de conexión. Intenta más tarde."
        )
        logger.error("Connection error in safe_command")

    except ValueError as e:
        await update.message.reply_text(
            f"❌ Datos inválidos: {str(e)}"
        )

    except Exception as e:
        await update.message.reply_text(
            "❌ Ocurrió un error inesperado"
        )
        logger.error(f"Unexpected error: {e}", exc_info=True)
```

---

## Integración con Bases de Datos

### Con SQLAlchemy (ORM Recomendado)

```python
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True)
    username = Column(String)
    points = Column(Integer, default=0)

# Crear engine y sesión
engine = create_engine('sqlite:///bot.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

async def register_command(update: Update, context):
    """Registrar usuario con ORM"""
    session = Session()
    try:
        user = update.effective_user

        # Buscar o crear usuario
        db_user = session.query(User).filter_by(telegram_id=user.id).first()

        if not db_user:
            db_user = User(
                telegram_id=user.id,
                username=user.username
            )
            session.add(db_user)
            session.commit()
            await update.message.reply_text("¡Registrado!")
        else:
            await update.message.reply_text("Ya estás registrado")

    finally:
        session.close()
```

---

## Integración con APIs

### Con OpenAI (GPT)

```python
from openai import AsyncOpenAI

client = AsyncOpenAI(api_key="tu_key")

async def ai_command(update: Update, context):
    """Chat con IA"""
    if not context.args:
        await update.message.reply_text("Uso: /ai [tu pregunta]")
        return

    pregunta = ' '.join(context.args)

    # Enviar "escribiendo..." mientras procesa
    await update.message.chat.send_action("typing")

    response = await client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "Eres un asistente útil"},
            {"role": "user", "content": pregunta}
        ]
    )

    respuesta = response.choices[0].message.content
    await update.message.reply_text(respuesta)
```

---

## Seguridad y Autenticación

### Mejores Prácticas

1. **Nunca hardcodees tokens en el código**
   ```python
   # ❌ MAL
   TOKEN = "123456:ABC-DEF"

   # ✅ BIEN
   TOKEN = os.environ.get('TELEGRAM_TOKEN')
   ```

2. **Valida siempre la entrada del usuario**
   ```python
   # ❌ MAL
   user_input = update.message.text
   eval(user_input)  # NUNCA HAGAS ESTO

   # ✅ BIEN
   if user_input.isdigit():
       numero = int(user_input)
   ```

3. **Rate limiting para prevenir spam**
   ```python
   from datetime import datetime, timedelta

   # Diccionario para trackear último uso
   last_used = {}
   COOLDOWN = timedelta(seconds=5)

   async def protected_command(update: Update, context):
       user_id = update.effective_user.id
       now = datetime.now()

       if user_id in last_used:
           if now - last_used[user_id] < COOLDOWN:
               await update.message.reply_text("⏳ Espera unos segundos")
               return

       last_used[user_id] = now
       # Procesar comando...
   ```

---

## Troubleshooting

### Error: "This Application was not initialized"

**Causa:** No llamaste a `application.initialize()`

**Solución:**
```python
await application.initialize()
await application.process_update(update)
await application.shutdown()
```

### Error: "Timeout" o "Request took too long"

**Causa:** Cloud Functions tiene timeout de 60 segundos

**Solución:** Para tareas largas, responde inmediatamente y procesa en background:
```python
async def tarea_larga_command(update: Update, context):
    await update.message.reply_text("Procesando... Te notificaré cuando termine")

    # Delegar a Cloud Tasks o procesar en background
    # ...
```

### Bot no responde

1. Verifica logs:
   ```bash
   gcloud functions logs read telegram-bot-webhook --gen2 --region us-central1 --limit 50
   ```

2. Verifica webhook configurado:
   ```bash
   curl "https://api.telegram.org/bot<TOKEN>/getWebhookInfo"
   ```

3. Prueba la función directamente:
   ```bash
   curl -X POST <FUNCTION_URL> -H "Content-Type: application/json" -d '{"update_id":1}'
   ```

---

## Recursos Adicionales

- **Python Telegram Bot Docs:** https://docs.python-telegram-bot.org
- **Telegram Bot API:** https://core.telegram.org/bots/api
- **Asyncio Tutorial:** https://realpython.com/async-io-python/
- **SQLAlchemy Docs:** https://docs.sqlalchemy.org
- **Cloud Functions Best Practices:** https://cloud.google.com/functions/docs/bestpractices

---

¡Éxito con tu bot! 🚀
