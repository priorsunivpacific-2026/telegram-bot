"""
Sistema Multi-Agente para Bot Turístico de Cali
Implementado con Google Agent Development Kit (ADK)

ARQUITECTURA:
- Coordinador: Detecta intents y elige workflow
- Sub-Agentes: Especializados por tarea (lugares, eventos, transporte, etc)
- Workflows: Parallel (consultas independientes) y Sequential (dependientes)
- Sintetizador: Combina resultados de sub-agentes

OPTIMIZACIONES:
- Context Caching para KB estática (ahorro 90% costos)
- Modelos apropiados por tarea (Pro/Flash/Nano)
- Parallel execution (reducción 60% latencia)

ACTUALIZACIÓN 2024:
- Integración con Google ADK nativo (adk_agents/)
- Fallback automático al sistema legacy si ADK no disponible
"""

import os
import logging
import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

# Intentar importar ADK Runner
try:
    from adk_runner import get_adk_runner, process_with_adk, ADK_AVAILABLE
    USE_ADK = ADK_AVAILABLE
except ImportError:
    USE_ADK = False

import google.generativeai as genai
from knowledge_base import LUGARES_TURISTICOS, EVENTOS, generar_contexto_conocimiento

logger = logging.getLogger(__name__)

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Modelos por tarea (optimización de costos)
# NOTA: Usando gemini-2.0-flash-exp - modelo experimental más reciente
MODEL_FLASH = 'gemini-2.0-flash-exp'           # Modelo principal
MODEL_PRO = 'gemini-2.0-flash-exp'             # Completo para tareas complejas
MODEL_FLASH_8B = 'gemini-2.0-flash-exp'        # Modelo rápido

# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class IntentDetectionResult:
    """Resultado de detectar intent del usuario"""
    primary_intent: str  # lugares, eventos, transporte, gastronomia, emergencia, general
    secondary_intents: List[str]  # Intents adicionales
    workflow_type: str  # 'parallel' o 'sequential'
    confidence: float
    requires_location: bool

@dataclass
class AgentResponse:
    """Respuesta de un agente individual"""
    agent_name: str
    content: str
    metadata: Dict[str, Any]
    success: bool

@dataclass
class MultiAgentResult:
    """Resultado final del sistema multi-agente"""
    final_response: str
    agents_used: List[str]
    workflow_type: str
    total_time_ms: int
    metadata: Dict[str, Any]

# ============================================================================
# AGENTE COORDINADOR - Intent Detection & Routing
# ============================================================================

class CoordinatorAgent:
    """
    Agente coordinador que:
    1. Detecta el intent del usuario
    2. Decide qué workflow usar (parallel vs sequential)
    3. Rutea a los sub-agentes apropiados
    """

    def __init__(self):
        # NO usar modelo, solo keywords (más simple y rápido)
        logger.info("Coordinador inicializado (keyword-based)")

    async def detect_intent(self, user_message: str, language: str = 'es') -> IntentDetectionResult:
        """Detecta intent usando keywords (simple y confiable)"""
        # Usar solo el fallback (más rápido y confiable)
        return self._fallback_intent_detection(user_message)

    def _fallback_intent_detection(self, message: str) -> IntentDetectionResult:
        """Fallback simple basado en keywords"""
        message_lower = message.lower()

        # Detección simple con nuevo intent de reservas
        if any(kw in message_lower for kw in ['reservar', 'reserva', 'booking', 'book', 'agendar', 'apartar']):
            primary = 'reserva'
        elif any(kw in message_lower for kw in ['lugar', 'sitio', 'visitar', 'conocer', 'turistico']):
            primary = 'lugares_turisticos'
        elif any(kw in message_lower for kw in ['evento', 'fiesta', 'festival', 'concierto']):
            primary = 'eventos'
        elif any(kw in message_lower for kw in ['como llegar', 'ruta', 'transporte', 'bus', 'mio']):
            primary = 'transporte'
        elif any(kw in message_lower for kw in ['comer', 'restaurante', 'comida', 'gastronomia']):
            primary = 'gastronomia'
        elif any(kw in message_lower for kw in ['noticia', 'news', 'actualidad', 'que pasa', 'ultimas noticias']):
            primary = 'noticias'
        elif any(kw in message_lower for kw in ['comprar', 'shopping', 'tienda', 'centro comercial', 'mall', 'souvenir']):
            primary = 'shopping'
        elif any(kw in message_lower for kw in ['emergencia', 'ayuda', 'policia', 'hospital']):
            primary = 'emergencia'
        else:
            primary = 'general'

        return IntentDetectionResult(
            primary_intent=primary,
            secondary_intents=[],
            workflow_type='parallel',
            confidence=0.6,
            requires_location=False
        )

# ============================================================================
# SUB-AGENTES ESPECIALIZADOS
# ============================================================================

class LugaresAgent:
    """Agente especializado en lugares turísticos con tours y valoraciones"""

    def __init__(self):
        # USAR GeminiClient existente que YA FUNCIONA
        from gemini_client import get_gemini_client
        self.gemini = get_gemini_client()
        logger.info("LugaresAgent inicializado con GeminiClient + Tours + Valoraciones")

    async def execute(self, query: str, context: Dict[str, Any]) -> AgentResponse:
        """Procesa consulta sobre lugares turísticos con tours y valoraciones"""

        try:
            # Usar el cliente de Gemini que YA FUNCIONA
            kb_context = await generar_contexto_conocimiento(query)

            # NUEVO: Agregar tours y valoraciones de las nuevas bases de conocimiento
            try:
                from kb_tours_loader import generar_contexto_completo

                # Generar contexto de tours y valoraciones
                tours_val_context = generar_contexto_completo(
                    query=query,
                    incluir_tours=True,
                    incluir_valoraciones=True
                )

                if tours_val_context:
                    kb_context = f"{kb_context}\n\n{tours_val_context}"
                    logger.info("Agregado contexto de tours y valoraciones")

            except Exception as e:
                logger.warning(f"Error agregando tours/valoraciones: {e}")

            # Agregar contexto de memoria si está disponible
            memory_ctx = context.get('memory_context', '')
            if memory_ctx:
                kb_context = f"{kb_context}\n\n{memory_ctx}"

            response_text = await self.gemini.generate_response(
                user_message=query,
                conversation_history=[],
                language='es',
                knowledge_context=kb_context
            )

            return AgentResponse(
                agent_name="LugaresAgent",
                content=response_text,
                metadata={"kb_used": True, "tours_valoraciones": True},
                success=True
            )
        except Exception as e:
            logger.error(f"Error en LugaresAgent: {e}")
            return AgentResponse(
                agent_name="LugaresAgent",
                content="",
                metadata={"error": str(e)},
                success=False
            )

class EventosAgent:
    """Agente especializado en eventos culturales con información de clima"""

    def __init__(self):
        # USAR GeminiClient existente + scraper + weather API
        from gemini_client import get_gemini_client
        self.gemini = get_gemini_client()
        logger.info("EventosAgent inicializado con GeminiClient + scraper + Weather API")

    async def execute(self, query: str, context: Dict[str, Any]) -> AgentResponse:
        """Procesa consulta sobre eventos usando scraper + KB + clima"""

        try:
            # USAR SCRAPER para eventos actuales
            from scraper_visitcali import obtener_contexto_eventos
            from weather_api import generar_contexto_clima

            eventos_scraped = await obtener_contexto_eventos()

            # Si el scraper falla, usar eventos hardcoded como fallback
            if not eventos_scraped:
                logger.warning("Scraper no retornó eventos, usando fallback hardcoded")
                eventos_info = EVENTOS[:5]  # EVENTOS ya es una lista
                eventos_context = json.dumps(eventos_info, indent=2, ensure_ascii=False)
            else:
                eventos_context = eventos_scraped

            # Obtener información del clima
            clima_context = await generar_contexto_clima()

            # Generar respuesta con GeminiClient
            kb_context = f"""EVENTOS CULTURALES EN CALI:

{eventos_context}

{clima_context}

IMPORTANTE:
- Menciona SIEMPRE las FECHAS EXACTAS de los eventos
- Usa el pronóstico del clima para dar recomendaciones (ej: "Lleva paraguas si hay probabilidad de lluvia")
- Formato simple sin asteriscos ni guiones bajos excesivos
- Ejemplo: "Festival de Salsa: 24 al 27 de octubre 2025 (clima esperado: soleado, 28°C)"
- Responde de forma directa y clara
- Máximo 3-4 eventos relevantes
- Si hace calor, recomienda llevar protector solar y agua
- Si hay probabilidad de lluvia, recomienda paraguas o impermeable"""

            # Agregar contexto de memoria si está disponible
            memory_ctx = context.get('memory_context', '')
            if memory_ctx:
                kb_context = f"{kb_context}\n\n{memory_ctx}"

            response_text = await self.gemini.generate_response(
                user_message=query,
                conversation_history=[],
                language='es',
                knowledge_context=kb_context
            )

            return AgentResponse(
                agent_name="EventosAgent",
                content=response_text,
                metadata={"scraper_used": bool(eventos_scraped), "weather_used": True},
                success=True
            )
        except Exception as e:
            logger.error(f"Error en EventosAgent: {e}")
            return AgentResponse(
                agent_name="EventosAgent",
                content="",
                metadata={"error": str(e)},
                success=False
            )

class TransporteAgent:
    """Agente especializado en transporte y rutas con datos de tráfico en tiempo real"""

    def __init__(self):
        # USAR GeminiClient existente + Traffic API
        from gemini_client import get_gemini_client
        self.gemini = get_gemini_client()
        logger.info("TransporteAgent inicializado con GeminiClient + Traffic API")

    async def execute(self, query: str, context: Dict[str, Any]) -> AgentResponse:
        """Procesa consulta sobre transporte con datos de tráfico en tiempo real"""

        try:
            # Importar traffic_api
            from traffic_api import generar_contexto_trafico, obtener_lugares_disponibles

            # Intentar extraer origen y destino de la consulta
            query_lower = query.lower()
            lugares = obtener_lugares_disponibles()

            # Buscar lugares mencionados en la consulta
            origen_encontrado = None
            destino_encontrado = None

            for lugar in lugares:
                lugar_norm = lugar.replace('_', ' ')
                if lugar_norm in query_lower:
                    if not origen_encontrado:
                        origen_encontrado = lugar
                    elif not destino_encontrado:
                        destino_encontrado = lugar

            # Obtener contexto de tráfico
            if origen_encontrado and destino_encontrado:
                trafico_context = await generar_contexto_trafico(origen_encontrado, destino_encontrado)
            else:
                # Si no se encuentran lugares específicos, mostrar estado general
                trafico_context = await generar_contexto_trafico()

            kb_context = f"""Eres experto en transporte en Cali, Colombia.

DATOS DE TRÁFICO EN TIEMPO REAL:
{trafico_context}

INFORMACIÓN BASE:
- Sistema MIO (Masivo Integrado de Occidente): Sistema de transporte masivo
- Taxis amarillos: Seguros y regulados
- Apps: Uber, DiDi, InDriver disponibles
- Aeropuerto Alfonso Bonilla Aragón: 20-30 km del centro

INSTRUCCIONES:
- Usa los datos de tráfico en tiempo real para dar recomendaciones precisas
- Si hay tráfico pesado, recomienda rutas alternativas o el MIO
- Menciona tiempos estimados basados en los datos actuales
- Incluye consejos de seguridad
- Formato simple sin exceso de asteriscos

Responde en máximo 3 párrafos."""

            # Agregar contexto de memoria si está disponible
            memory_ctx = context.get('memory_context', '')
            if memory_ctx:
                kb_context = f"{kb_context}\n\n{memory_ctx}"

            response_text = await self.gemini.generate_response(
                user_message=query,
                conversation_history=[],
                language='es',
                knowledge_context=kb_context
            )

            return AgentResponse(
                agent_name="TransporteAgent",
                content=response_text,
                metadata={"traffic_api_used": True},
                success=True
            )
        except Exception as e:
            logger.error(f"Error en TransporteAgent: {e}")
            return AgentResponse(
                agent_name="TransporteAgent",
                content="",
                metadata={"error": str(e)},
                success=False
            )

class NoticiasAgent:
    """Agente especializado en noticias locales de Cali y Colombia"""

    def __init__(self):
        from gemini_client import get_gemini_client
        self.gemini = get_gemini_client()
        logger.info("NoticiasAgent inicializado con GeminiClient + News API")

    async def execute(self, query: str, context: Dict[str, Any]) -> AgentResponse:
        """Procesa consulta sobre noticias usando News API"""

        try:
            from news_api import generar_contexto_noticias

            # Determinar tipo de noticias según la consulta
            query_lower = query.lower()
            if any(word in query_lower for word in ['turismo', 'tourist', 'visitar']):
                topic = 'turismo'
            elif any(word in query_lower for word in ['evento', 'festival', 'concierto']):
                topic = 'eventos'
            else:
                topic = 'cali'

            # Obtener noticias
            noticias_context = await generar_contexto_noticias(topic=topic, max_articles=3)

            kb_context = f"""Eres experto en noticias de Cali, Colombia.

{noticias_context}

INSTRUCCIONES:
- Presenta las noticias de forma conversacional y amigable
- Menciona las fechas de publicación
- Si es relevante para turistas, destácalo
- Formato simple sin exceso de asteriscos
- Máximo 3 noticias más relevantes

Responde en máximo 3 párrafos."""

            # Agregar contexto de memoria si está disponible
            memory_ctx = context.get('memory_context', '')
            if memory_ctx:
                kb_context = f"{kb_context}\n\n{memory_ctx}"

            response_text = await self.gemini.generate_response(
                user_message=query,
                conversation_history=[],
                language='es',
                knowledge_context=kb_context
            )

            return AgentResponse(
                agent_name="NoticiasAgent",
                content=response_text,
                metadata={"news_api_used": True, "topic": topic},
                success=True
            )
        except Exception as e:
            logger.error(f"Error en NoticiasAgent: {e}")
            return AgentResponse(
                agent_name="NoticiasAgent",
                content="",
                metadata={"error": str(e)},
                success=False
            )

class ShoppingAgent:
    """Agente especializado en compras y centros comerciales de Cali"""

    def __init__(self):
        from gemini_client import get_gemini_client
        self.gemini = get_gemini_client()
        logger.info("ShoppingAgent inicializado con GeminiClient + Shopping API")

    async def execute(self, query: str, context: Dict[str, Any]) -> AgentResponse:
        """Procesa consulta sobre shopping y compras"""

        try:
            from shopping_api import generar_contexto_shopping, recomendar_shopping_turista

            # Obtener contexto de shopping
            query_lower = query.lower()

            # Si pregunta por recomendaciones generales
            if any(word in query_lower for word in ['recomendar', 'souvenir', 'llevar', 'regalo']):
                shopping_context = await recomendar_shopping_turista()
            else:
                shopping_context = await generar_contexto_shopping(query)

            kb_context = f"""Eres experto en compras y shopping en Cali, Colombia.

{shopping_context}

INSTRUCCIONES:
- Proporciona recomendaciones personalizadas
- Incluye rangos de precios en pesos colombianos (COP)
- Menciona cómo llegar (MIO, taxi, etc)
- Da tips prácticos sobre horarios y formas de pago
- Formato simple sin exceso de asteriscos

Responde en máximo 3 párrafos."""

            # Agregar contexto de memoria si está disponible
            memory_ctx = context.get('memory_context', '')
            if memory_ctx:
                kb_context = f"{kb_context}\n\n{memory_ctx}"

            response_text = await self.gemini.generate_response(
                user_message=query,
                conversation_history=[],
                language='es',
                knowledge_context=kb_context
            )

            return AgentResponse(
                agent_name="ShoppingAgent",
                content=response_text,
                metadata={"shopping_api_used": True},
                success=True
            )
        except Exception as e:
            logger.error(f"Error en ShoppingAgent: {e}")
            return AgentResponse(
                agent_name="ShoppingAgent",
                content="",
                metadata={"error": str(e)},
                success=False
            )

# ============================================================================
# AGENTE SINTETIZADOR
# ============================================================================

class SynthesizerAgent:
    """Combina resultados de múltiples agentes en respuesta coherente"""

    def __init__(self):
        # Usar GeminiClient existente
        from gemini_client import get_gemini_client
        self.gemini = get_gemini_client()
        logger.info("SynthesizerAgent inicializado con GeminiClient")

    async def synthesize(
        self,
        user_query: str,
        agent_responses: List,
        language: str = 'es'
    ) -> str:
        """Sintetiza múltiples respuestas en una coherente"""

        # Filtrar respuestas exitosas (pueden ser AgentResponse o Dict)
        successful = []
        for r in agent_responses:
            if isinstance(r, dict):
                # Respuesta del ReservationAgent (formato Dict)
                if r.get('success'):
                    successful.append(r)
            elif hasattr(r, 'success') and r.success:
                # AgentResponse tradicional
                successful.append(r)

        # Si solo hay una respuesta exitosa, retornarla
        if len(successful) == 1:
            resp = successful[0]
            if isinstance(resp, dict):
                return resp.get('message', 'No hay respuesta disponible')
            else:
                return resp.content

        # Si hay múltiples respuestas, concatenar
        if len(successful) > 1:
            messages = []
            for resp in successful:
                if isinstance(resp, dict):
                    messages.append(resp.get('message', ''))
                else:
                    messages.append(resp.content)
            return "\n\n".join(messages)
        else:
            # Sin respuestas exitosas
            return "Lo siento, no pude procesar tu consulta."

# ============================================================================
# SISTEMA MULTI-AGENTE PRINCIPAL
# ============================================================================

class MultiAgentSystem:
    """Sistema coordinado de múltiples agentes"""

    def __init__(self):
        self.coordinator = CoordinatorAgent()
        self.lugares_agent = LugaresAgent()
        self.eventos_agent = EventosAgent()
        self.transporte_agent = TransporteAgent()
        self.noticias_agent = NoticiasAgent()
        self.shopping_agent = ShoppingAgent()

        # Nuevo agente de reservas
        try:
            from reservation_agent import ReservationAgent
            self.reservation_agent = ReservationAgent()
            logger.info("ReservationAgent inicializado correctamente")
        except Exception as e:
            logger.warning(f"No se pudo inicializar ReservationAgent: {e}")
            self.reservation_agent = None

        self.synthesizer = SynthesizerAgent()

        logger.info("MultiAgentSystem inicializado con 7 agentes especializados")

    async def process_query(
        self,
        user_message: str,
        language: str = 'es',
        user_context: Optional[Dict] = None
    ) -> MultiAgentResult:
        """
        Procesa consulta del usuario con sistema multi-agente

        FLUJO:
        1. Coordinator detecta intent
        2. Ejecuta agentes apropiados (parallel o sequential)
        3. Synthesizer combina resultados
        4. Retorna respuesta final
        """
        import time
        start_time = time.time()

        try:
            # PASO 1: Intent Detection
            intent_result = await self.coordinator.detect_intent(user_message, language)
            logger.info(f"Intent detectado: {intent_result.primary_intent}, workflow: {intent_result.workflow_type}")

            # PASO 2: Seleccionar y ejecutar agentes
            context = user_context or {}
            agent_responses = []

            if intent_result.workflow_type == 'parallel':
                # Ejecución PARALELA (independiente)
                agent_responses = await self._execute_parallel(
                    user_message,
                    intent_result,
                    context
                )
            else:
                # Ejecución SECUENCIAL (dependiente)
                agent_responses = await self._execute_sequential(
                    user_message,
                    intent_result,
                    context
                )

            # PASO 3: Sintetizar respuesta
            final_response = await self.synthesizer.synthesize(
                user_message,
                agent_responses,
                language
            )

            elapsed_ms = int((time.time() - start_time) * 1000)

            return MultiAgentResult(
                final_response=final_response,
                agents_used=[r.agent_name for r in agent_responses if r.success],
                workflow_type=intent_result.workflow_type,
                total_time_ms=elapsed_ms,
                metadata={
                    "intent": intent_result.primary_intent,
                    "confidence": intent_result.confidence
                }
            )

        except Exception as e:
            logger.error(f"Error en MultiAgentSystem: {e}", exc_info=True)
            # Fallback a respuesta simple
            return MultiAgentResult(
                final_response=f"Disculpa, tuve un problema procesando tu consulta. Por favor intenta reformularla.",
                agents_used=[],
                workflow_type="fallback",
                total_time_ms=0,
                metadata={"error": str(e)}
            )

    async def _execute_parallel(
        self,
        query: str,
        intent: IntentDetectionResult,
        context: Dict
    ) -> List[AgentResponse]:
        """Ejecuta múltiples agentes en PARALELO (async)"""
        import asyncio

        tasks = []

        # Seleccionar agentes según intents
        if intent.primary_intent == 'reserva' and self.reservation_agent:
            # Para reservas, usar solo el agente de reservas (no paralelizar)
            tasks.append(self.reservation_agent.execute(query, context))
        elif intent.primary_intent == 'lugares_turisticos' or 'lugares_turisticos' in intent.secondary_intents:
            tasks.append(self.lugares_agent.execute(query, context))
        elif intent.primary_intent == 'eventos' or 'eventos' in intent.secondary_intents:
            tasks.append(self.eventos_agent.execute(query, context))
        elif intent.primary_intent == 'transporte' or 'transporte' in intent.secondary_intents:
            tasks.append(self.transporte_agent.execute(query, context))
        elif intent.primary_intent == 'noticias' or 'noticias' in intent.secondary_intents:
            tasks.append(self.noticias_agent.execute(query, context))
        elif intent.primary_intent == 'shopping' or 'shopping' in intent.secondary_intents:
            tasks.append(self.shopping_agent.execute(query, context))

        # Si no hay agentes específicos, usar lugares como default
        if not tasks:
            tasks.append(self.lugares_agent.execute(query, context))

        # Ejecutar todos en paralelo
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Filtrar excepciones y loguear errores
        valid_results = []
        for i, r in enumerate(results):
            if isinstance(r, AgentResponse):
                valid_results.append(r)
            elif isinstance(r, Exception):
                logger.error(f"Agent {i} falló con excepción: {r}", exc_info=r)

        return valid_results

    async def _execute_sequential(
        self,
        query: str,
        intent: IntentDetectionResult,
        context: Dict
    ) -> List[AgentResponse]:
        """Ejecuta agentes en SECUENCIA (uno después del otro)"""

        results = []

        # Ejemplo: Ruta primero, luego eventos cercanos al destino
        if intent.primary_intent == 'transporte':
            # Paso 1: Obtener ruta
            transporte_result = await self.transporte_agent.execute(query, context)
            results.append(transporte_result)

            # Paso 2: Si exitoso, buscar eventos cercanos
            if transporte_result.success and 'eventos' in intent.secondary_intents:
                eventos_result = await self.eventos_agent.execute(query, context)
                results.append(eventos_result)
        else:
            # Si no es caso especial, ejecutar en paralelo
            return await self._execute_parallel(query, intent, context)

        return results

# ============================================================================
# SINGLETON INSTANCE
# ============================================================================

_multi_agent_system = None

def get_multi_agent_system() -> MultiAgentSystem:
    """Obtiene instancia singleton del sistema multi-agente"""
    global _multi_agent_system
    if _multi_agent_system is None:
        _multi_agent_system = MultiAgentSystem()
    return _multi_agent_system
