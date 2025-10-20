"""
Modulo de Base de Datos - Agente Turistico Inteligente de Cali
===============================================================

Este modulo maneja toda la interaccion con SQLite.

CONCEPTOS CLAVE PARA SEMI-SENIOR:

1. ¿Que es un ORM?
   Object-Relational Mapping: Trabajar con DB usando objetos Python
   en vez de SQL raw. Aqui NO usamos ORM (usamos SQL directo) por
   simplicidad y porque es educativo ver el SQL.

2. ¿Por que funciones separadas?
   Separation of Concerns: database.py solo maneja DB, main.py solo
   maneja bot logic. Facilita testing y mantenimiento.

3. ¿Por que async?
   Aunque SQLite es sincrono, definimos funciones async para que
   sean consistentes con el resto del bot. En produccion, se podria
   usar aiosqlite para verdadero async.

4. Context Managers (with statement):
   Garantizan que las conexiones se cierren incluso si hay errores.
   Patron: with get_connection() as conn: ...

ESTRUCTURA:
- init_db(): Crea las tablas si no existen
- Funciones get_*: Obtener datos
- Funciones save_*: Guardar datos
- Funciones update_*: Actualizar datos
"""

import sqlite3
import json
import logging
from datetime import datetime
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)

# Nombre del archivo de base de datos
# En Cloud Functions, esto se guarda en /tmp (se pierde al reiniciar)
# Para produccion, se deberia usar Cloud SQL o Firestore
DB_FILE = 'bot_cali.db'


def get_connection():
    """
    Obtener conexion a la base de datos.

    PATRON: Context Manager
    Uso: with get_connection() as conn:
              cursor = conn.cursor()
              cursor.execute(...)

    Row Factory:
    sqlite3.Row hace que los resultados sean dict-like, permitiendo
    acceso por nombre de columna: row['nombre'] en vez de row[0]
    """
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row  # Permite acceso por nombre de columna
    return conn


def init_db():
    """
    Inicializar la base de datos creando todas las tablas.

    Se ejecuta al inicio de la aplicacion.
    IF NOT EXISTS: Solo crea si no existen (idempotente)

    TABLAS:

    1. users: Informacion basica de cada usuario
       - telegram_id: ID unico de Telegram (PRIMARY KEY)
       - username: @nombre de usuario (puede ser NULL)
       - language: Idioma preferido (es/en)
       - created_at: Cuando se registro por primera vez

    2. conversations: Historial de mensajes
       - user_id: Referencia a users.telegram_id
       - role: 'user' o 'assistant'
       - message: Contenido del mensaje
       - timestamp: Cuando se envio
       Util para: Dar contexto a Gemini, analytics

    3. preferences: Preferencias del usuario (JSON flexible)
       - user_id: Referencia a users.telegram_id
       - key: Nombre de la preferencia (ej: 'favorite_places')
       - value: Valor en JSON (ej: '["San Antonio", "Gato de Tejada"]')
       Util para: Personalizacion, recomendaciones

    INDEXES:
    Aceleran las busquedas. Creamos indices en columnas que se
    consultan frecuentemente (user_id, timestamp).
    """
    with get_connection() as conn:
        cursor = conn.cursor()

        # Tabla de usuarios
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                telegram_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                language TEXT DEFAULT 'es',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_interaction TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Tabla de conversaciones
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                role TEXT NOT NULL,  -- 'user' o 'assistant'
                message TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(telegram_id)
            )
        ''')

        # Indice para buscar conversaciones por usuario rapidamente
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_conversations_user
            ON conversations(user_id, timestamp DESC)
        ''')

        # Tabla de preferencias (clave-valor flexible)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS preferences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                key TEXT NOT NULL,
                value TEXT,  -- JSON string
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(telegram_id),
                UNIQUE(user_id, key)  -- Solo una preferencia por clave
            )
        ''')

        conn.commit()
        logger.info("Base de datos inicializada correctamente")


# ============================================================================
# FUNCIONES DE USUARIOS
# ============================================================================

async def get_or_create_user(telegram_id: int, username: str = None,
                             first_name: str = None, language: str = 'es') -> Dict[str, Any]:
    """
    Obtener usuario existente o crear uno nuevo.

    Este patron "get_or_create" es muy comun en web development.
    Evita errores si intentamos insertar un usuario que ya existe.

    PARAMETROS:
    - telegram_id: ID unico del usuario en Telegram
    - username: @nombre (opcional, puede ser None)
    - first_name: Nombre de pila
    - language: Idioma preferido (default: 'es')

    RETORNA:
    Dict con toda la info del usuario

    LOGICA:
    1. Intentar obtener usuario existente
    2. Si no existe, crearlo
    3. Actualizar last_interaction
    4. Retornar info del usuario
    """
    with get_connection() as conn:
        cursor = conn.cursor()

        # Intentar obtener usuario existente
        cursor.execute(
            'SELECT * FROM users WHERE telegram_id = ?',
            (telegram_id,)
        )
        user = cursor.fetchone()

        if user:
            # Usuario existe: actualizar last_interaction
            cursor.execute(
                'UPDATE users SET last_interaction = ? WHERE telegram_id = ?',
                (datetime.now(), telegram_id)
            )
            conn.commit()
            logger.info(f"Usuario existente: {telegram_id}")
        else:
            # Usuario nuevo: crear
            cursor.execute('''
                INSERT INTO users (telegram_id, username, first_name, language)
                VALUES (?, ?, ?, ?)
            ''', (telegram_id, username, first_name, language))
            conn.commit()

            # Obtener el usuario recien creado
            cursor.execute(
                'SELECT * FROM users WHERE telegram_id = ?',
                (telegram_id,)
            )
            user = cursor.fetchone()
            logger.info(f"Usuario nuevo creado: {telegram_id}")

        # Convertir Row a dict para facil acceso
        return dict(user) if user else None


async def update_user_language(telegram_id: int, language: str):
    """
    Actualizar idioma preferido del usuario.

    Ejemplo de uso:
    await update_user_language(123456, 'en')
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE users SET language = ? WHERE telegram_id = ?',
            (language, telegram_id)
        )
        conn.commit()
        logger.info(f"Idioma actualizado para {telegram_id}: {language}")


# ============================================================================
# FUNCIONES DE CONVERSACIONES
# ============================================================================

async def save_message(user_id: int, role: str, message: str):
    """
    Guardar un mensaje en el historial.

    PARAMETROS:
    - user_id: telegram_id del usuario
    - role: 'user' (mensaje del usuario) o 'assistant' (respuesta del bot)
    - message: Contenido del mensaje

    POR QUE GUARDAR TODO:
    - Dar contexto a Gemini en futuras respuestas
    - Analytics: entender que preguntan los usuarios
    - Debugging: reproducir conversaciones con errores
    - Personalizacion: aprender preferencias
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO conversations (user_id, role, message)
            VALUES (?, ?, ?)
        ''', (user_id, role, message))
        conn.commit()


async def get_conversation_history(user_id: int, limit: int = 10) -> List[Dict[str, Any]]:
    """
    Obtener historial reciente de conversacion.

    PARAMETROS:
    - user_id: telegram_id del usuario
    - limit: Cuantos mensajes traer (default: 10 = 5 intercambios)

    RETORNA:
    Lista de dicts con: role, message, timestamp

    POR QUE LIMIT:
    - Gemini tiene limite de tokens
    - Conversaciones viejas son menos relevantes
    - Performance: menos datos = mas rapido

    ORDEN:
    DESC = mas reciente primero, luego lo invertimos para
    tener orden cronologico [mensaje1, respuesta1, mensaje2, ...]
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT role, message, timestamp
            FROM conversations
            WHERE user_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (user_id, limit))

        # Convertir a lista de dicts y revertir orden
        history = [dict(row) for row in cursor.fetchall()]
        history.reverse()  # Orden cronologico
        return history


async def clear_conversation_history(user_id: int):
    """
    Borrar historial de conversacion de un usuario.

    Util para comando /reset o si el usuario quiere empezar de nuevo.
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'DELETE FROM conversations WHERE user_id = ?',
            (user_id,)
        )
        conn.commit()
        logger.info(f"Historial borrado para usuario {user_id}")


# ============================================================================
# FUNCIONES DE PREFERENCIAS
# ============================================================================

async def save_preference(user_id: int, key: str, value: Any):
    """
    Guardar una preferencia del usuario.

    PARAMETROS:
    - user_id: telegram_id
    - key: Nombre de la preferencia (ej: 'favorite_category')
    - value: Cualquier dato serializable a JSON

    EJEMPLOS:
    await save_preference(123, 'favorite_places', ['San Antonio', 'Gato'])
    await save_preference(123, 'interests', {'cultura': True, 'aventura': False})

    UPSERT (UPDATE or INSERT):
    Si la preferencia existe, la actualiza. Si no, la crea.
    Esto se logra con: ON CONFLICT ... DO UPDATE
    """
    with get_connection() as conn:
        cursor = conn.cursor()

        # Convertir valor a JSON string
        value_json = json.dumps(value, ensure_ascii=False)

        cursor.execute('''
            INSERT INTO preferences (user_id, key, value, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, key)
            DO UPDATE SET value = ?, updated_at = ?
        ''', (user_id, key, value_json, datetime.now(),
              value_json, datetime.now()))

        conn.commit()


async def get_preference(user_id: int, key: str, default: Any = None) -> Any:
    """
    Obtener una preferencia del usuario.

    RETORNA:
    El valor de la preferencia (deserializado de JSON)
    o el valor por defecto si no existe.
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT value FROM preferences
            WHERE user_id = ? AND key = ?
        ''', (user_id, key))

        row = cursor.fetchone()
        if row:
            return json.loads(row['value'])
        return default


async def get_all_preferences(user_id: int) -> Dict[str, Any]:
    """
    Obtener todas las preferencias de un usuario.

    RETORNA:
    Dict donde las keys son los nombres de preferencias
    y los values son los valores deserializados.

    Ejemplo:
    {
        'favorite_places': ['San Antonio', 'Gato'],
        'interests': {'cultura': True},
        'language': 'es'
    }
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT key, value FROM preferences
            WHERE user_id = ?
        ''', (user_id,))

        preferences = {}
        for row in cursor.fetchall():
            preferences[row['key']] = json.loads(row['value'])

        return preferences


# ============================================================================
# FUNCIONES DE UTILIDAD
# ============================================================================

async def get_user_stats(user_id: int) -> Dict[str, Any]:
    """
    Obtener estadisticas de un usuario.

    RETORNA:
    Dict con metricas como:
    - total_messages: Total de mensajes enviados
    - first_interaction: Cuando uso el bot por primera vez
    - last_interaction: Ultima vez que interactuo
    """
    with get_connection() as conn:
        cursor = conn.cursor()

        # Contar mensajes del usuario
        cursor.execute('''
            SELECT COUNT(*) as count
            FROM conversations
            WHERE user_id = ? AND role = 'user'
        ''', (user_id,))
        message_count = cursor.fetchone()['count']

        # Obtener info del usuario
        cursor.execute('''
            SELECT created_at, last_interaction
            FROM users
            WHERE telegram_id = ?
        ''', (user_id,))
        user_info = cursor.fetchone()

        return {
            'total_messages': message_count,
            'first_interaction': user_info['created_at'] if user_info else None,
            'last_interaction': user_info['last_interaction'] if user_info else None
        }


# ============================================================================
# INICIALIZACION
# ============================================================================

# Inicializar DB al importar el modulo
# Esto asegura que las tablas existan antes de cualquier operacion
init_db()
