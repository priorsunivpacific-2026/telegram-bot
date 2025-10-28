"""
Backend API para el Agente Turístico de Cali
Desplegado en Google Cloud Run

ARQUITECTURA:
- FastAPI: Framework web async de alto rendimiento
- Multi-Agent System: Sistema de agentes especializados con Gemini
- Cloud Run: Serverless, escala a cero, pay-per-use
- Context Caching: Optimización de costos con Gemini

ENDPOINTS:
- GET /: Health check
- POST /chat: Procesar consulta del usuario con multi-agent system
- GET /health: Status detallado del servicio
"""

import os
import logging
from typing import Optional, Dict, Any
from datetime import datetime

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Importar sistema multi-agente
from multi_agent_system import get_multi_agent_system, MultiAgentResult
from memory_manager import get_memory_manager

# Importar Telegram
from telegram import Update
from telegram.ext import Application

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# CONFIGURACIÓN DE LA APP
# ============================================================================

app = FastAPI(
    title="Agente Turístico de Cali - Backend API",
    description="Sistema multi-agente con Gemini para asistencia turística en Cali, Colombia",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS para permitir requests desde cualquier origen
# En producción, especifica los orígenes permitidos
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción: ["https://tu-frontend.com"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# MODELOS DE DATOS (Pydantic)
# ============================================================================

class ChatRequest(BaseModel):
    """Request para endpoint /chat"""
    user_message: str = Field(..., min_length=1, max_length=2000, description="Mensaje del usuario")
    user_id: str = Field(..., description="ID único del usuario (ej: telegram_user_id)")
    language: str = Field(default="es", description="Código de idioma (es, en, pt, fr)")
    include_memory: bool = Field(default=True, description="Incluir contexto de memoria conversacional")

    class Config:
        json_schema_extra = {
            "example": {
                "user_message": "¿Cuáles son los mejores lugares turísticos en Cali?",
                "user_id": "telegram_123456789",
                "language": "es",
                "include_memory": True
            }
        }


class ChatResponse(BaseModel):
    """Response del endpoint /chat"""
    response: str = Field(..., description="Respuesta generada por el agente")
    agents_used: list[str] = Field(..., description="Lista de agentes que participaron")
    workflow_type: str = Field(..., description="Tipo de workflow usado (parallel/sequential)")
    processing_time_ms: int = Field(..., description="Tiempo de procesamiento en milisegundos")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadatos adicionales")
    timestamp: str = Field(..., description="Timestamp ISO 8601")

    class Config:
        json_schema_extra = {
            "example": {
                "response": "Cali tiene lugares increíbles...",
                "agents_used": ["LugaresAgent"],
                "workflow_type": "parallel",
                "processing_time_ms": 1250,
                "metadata": {"intent": "lugares_turisticos", "confidence": 0.85},
                "timestamp": "2025-10-27T10:30:00Z"
            }
        }


class HealthResponse(BaseModel):
    """Response del endpoint /health"""
    status: str
    version: str
    timestamp: str
    services: Dict[str, str]


# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/", response_model=Dict[str, str])
async def root():
    """
    Health check básico

    Returns:
        Mensaje de bienvenida
    """
    return {
        "message": "Agente Turístico de Cali - Backend API",
        "version": "2.0.0",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check detallado del servicio

    Verifica:
    - API está corriendo
    - Gemini API key configurada
    - Multi-agent system inicializado

    Returns:
        Status detallado del servicio
    """
    try:
        # Verificar API key de Gemini
        gemini_status = "configured" if os.environ.get('GEMINI_API_KEY') else "not_configured"

        # Verificar multi-agent system
        try:
            mas = get_multi_agent_system()
            mas_status = "initialized"
        except Exception as e:
            mas_status = f"error: {str(e)}"

        return HealthResponse(
            status="healthy",
            version="2.0.0",
            timestamp=datetime.utcnow().isoformat() + "Z",
            services={
                "api": "running",
                "gemini_api": gemini_status,
                "multi_agent_system": mas_status
            }
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Procesar consulta del usuario con el sistema multi-agente

    Flujo:
    1. Recibir mensaje del usuario
    2. Cargar contexto de memoria (opcional)
    3. Procesar con multi-agent system
    4. Guardar interacción en memoria
    5. Retornar respuesta

    Args:
        request: ChatRequest con mensaje y metadatos

    Returns:
        ChatResponse con respuesta del agente

    Raises:
        HTTPException: Si hay error procesando la consulta
    """
    try:
        logger.info(f"Procesando consulta de usuario {request.user_id}: {request.user_message[:50]}...")

        # Obtener sistema multi-agente
        mas = get_multi_agent_system()

        # Preparar contexto del usuario
        user_context = {}

        # Cargar memoria conversacional si está habilitada
        if request.include_memory:
            try:
                memory_manager = get_memory_manager()
                memory_context = await memory_manager.get_context_for_query(
                    user_id=request.user_id,
                    current_query=request.user_message
                )
                if memory_context:
                    user_context['memory_context'] = memory_context
                    logger.info(f"Memoria cargada para usuario {request.user_id}")
            except Exception as e:
                logger.warning(f"Error cargando memoria: {e}")
                # Continuar sin memoria si falla

        # Procesar con multi-agent system
        result: MultiAgentResult = await mas.process_query(
            user_message=request.user_message,
            language=request.language,
            user_context=user_context
        )

        # Guardar interacción en memoria
        if request.include_memory:
            try:
                memory_manager = get_memory_manager()
                await memory_manager.add_interaction(
                    user_id=request.user_id,
                    user_message=request.user_message,
                    bot_response=result.final_response,
                    metadata={
                        "agents_used": result.agents_used,
                        "workflow_type": result.workflow_type
                    }
                )
            except Exception as e:
                logger.warning(f"Error guardando en memoria: {e}")
                # Continuar aunque falle el guardado

        # Construir respuesta
        response = ChatResponse(
            response=result.final_response,
            agents_used=result.agents_used,
            workflow_type=result.workflow_type,
            processing_time_ms=result.total_time_ms,
            metadata=result.metadata,
            timestamp=datetime.utcnow().isoformat() + "Z"
        )

        logger.info(f"Consulta procesada exitosamente en {result.total_time_ms}ms")
        return response

    except Exception as e:
        logger.error(f"Error procesando chat: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error procesando consulta: {str(e)}"
        )


@app.get("/stats", response_model=Dict[str, Any])
async def get_stats():
    """
    Estadísticas del servicio (opcional)

    Returns:
        Estadísticas de uso del agente
    """
    # Aquí podrías agregar métricas de uso, por ejemplo:
    # - Total de consultas procesadas
    # - Agentes más usados
    # - Tiempo promedio de respuesta
    # - etc.

    return {
        "message": "Estadísticas no implementadas aún",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


@app.post("/webhook")
async def telegram_webhook(request: Request):
    """
    Webhook para recibir mensajes de Telegram

    Este endpoint recibe las actualizaciones de Telegram y procesa
    los mensajes con el sistema multi-agente.

    Args:
        request: Request HTTP con el update de Telegram

    Returns:
        Respuesta vacía (200 OK)
    """
    try:
        # Obtener el token de Telegram
        telegram_token = os.environ.get('TELEGRAM_TOKEN')
        if not telegram_token:
            logger.error("TELEGRAM_TOKEN no configurado")
            raise HTTPException(status_code=500, detail="Telegram token not configured")

        # Parsear el update de Telegram
        update_data = await request.json()
        logger.info(f"Webhook recibido: {update_data}")

        # Crear instancia de Application de Telegram
        application = Application.builder().token(telegram_token).build()

        # Convertir a objeto Update de Telegram
        update = Update.de_json(update_data, application.bot)

        # Verificar que el update tenga un mensaje
        if not update.message or not update.message.text:
            logger.info("Update sin mensaje de texto, ignorando")
            return {"ok": True}

        # Extraer información del mensaje
        user_id = str(update.message.from_user.id)
        user_message = update.message.text
        chat_id = update.message.chat_id

        # Detectar idioma del usuario (puedes usar language_detector si está disponible)
        try:
            from language_detector import detect_language_auto
            language = detect_language_auto(user_message)
        except:
            language = 'es'  # Default a español

        logger.info(f"Procesando mensaje de usuario {user_id}: {user_message[:50]}...")

        # Procesar con el sistema multi-agente
        mas = get_multi_agent_system()

        # Preparar contexto (con memoria si está disponible)
        user_context = {}
        try:
            memory_manager = get_memory_manager()
            memory_context = await memory_manager.get_context_for_query(
                user_id=user_id,
                current_query=user_message
            )
            if memory_context:
                user_context['memory_context'] = memory_context
        except Exception as e:
            logger.warning(f"Error cargando memoria: {e}")

        # Procesar consulta
        result: MultiAgentResult = await mas.process_query(
            user_message=user_message,
            language=language,
            user_context=user_context
        )

        # Guardar en memoria
        try:
            memory_manager = get_memory_manager()
            await memory_manager.add_interaction(
                user_id=user_id,
                user_message=user_message,
                bot_response=result.final_response,
                metadata={
                    "agents_used": result.agents_used,
                    "workflow_type": result.workflow_type
                }
            )
        except Exception as e:
            logger.warning(f"Error guardando en memoria: {e}")

        # Enviar respuesta al usuario vía Telegram
        await application.bot.send_message(
            chat_id=chat_id,
            text=result.final_response
        )

        logger.info(f"Respuesta enviada a usuario {user_id} en {result.total_time_ms}ms")

        return {"ok": True}

    except Exception as e:
        logger.error(f"Error en webhook: {e}", exc_info=True)
        # Retornar 200 para que Telegram no reenvíe el mensaje
        return {"ok": False, "error": str(e)}


# ============================================================================
# STARTUP & SHUTDOWN EVENTS
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """
    Ejecutar al iniciar la aplicación

    Inicializa:
    - Multi-agent system
    - Conexiones a bases de datos (si aplica)
    - Cache de contexto (si aplica)
    """
    logger.info("🚀 Iniciando Agente Turístico de Cali - Backend API")

    # Verificar variables de entorno requeridas
    required_vars = ['GEMINI_API_KEY']
    missing_vars = [var for var in required_vars if not os.environ.get(var)]

    if missing_vars:
        logger.error(f"Variables de entorno faltantes: {missing_vars}")
        raise RuntimeError(f"Configuración incompleta. Variables faltantes: {missing_vars}")

    # Inicializar multi-agent system
    try:
        mas = get_multi_agent_system()
        logger.info("✅ Multi-agent system inicializado correctamente")
    except Exception as e:
        logger.error(f"❌ Error inicializando multi-agent system: {e}")
        raise

    logger.info("✅ Backend API listo para recibir requests")


@app.on_event("shutdown")
async def shutdown_event():
    """
    Ejecutar al apagar la aplicación

    Limpia:
    - Conexiones abiertas
    - Cache
    - etc.
    """
    logger.info("🛑 Apagando Agente Turístico de Cali - Backend API")


# ============================================================================
# MAIN (para desarrollo local)
# ============================================================================

if __name__ == "__main__":
    import uvicorn

    # Para desarrollo local
    port = int(os.environ.get("PORT", 8080))

    logger.info(f"Iniciando servidor en puerto {port}")

    uvicorn.run(
        "agent_backend:app",
        host="0.0.0.0",
        port=port,
        reload=True,  # Auto-reload en desarrollo
        log_level="info"
    )
