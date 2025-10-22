"""
MCP (Model Context Protocol) Orchestrator - FASE 6
===================================================

Sistema de orquestacion para coordinar interacciones entre:
- Telegram (entrada del usuario)
- Gemini AI (generacion de respuestas)
- Knowledge Base (datos estructurados)
- Database (historial y contexto)

ARQUITECTURA MCP:

┌─────────────┐
│   Telegram  │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│ MCP Orchestrator│
│  - Intent       │
│  - Context      │
│  - Tools        │
└────┬───┬───┬────┘
     │   │   │
     ▼   ▼   ▼
┌────────┐ ┌──────────┐ ┌─────────┐
│ Gemini │ │Knowledge │ │Database │
│   AI   │ │   Base   │ │         │
└────────┘ └──────────┘ └─────────┘

BENEFICIOS:
- Contexto mas rico para Gemini
- Respuestas mas precisas
- Seleccion inteligente de herramientas
- Mejor gestion de memoria conversacional
"""

import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


# ============================================================================
# ENUMS Y TIPOS
# ============================================================================

class IntentType(Enum):
    """Tipos de intencion del usuario"""
    LUGARES_TURISTICOS = "lugares_turisticos"
    EVENTOS = "eventos"
    EMERGENCIA = "emergencia"
    GASTRONOMIA = "gastronomia"
    TRANSPORTE = "transporte"
    GENERAL = "general"
    SALUDO = "saludo"
    DESPEDIDA = "despedida"


class ToolType(Enum):
    """Herramientas disponibles"""
    KNOWLEDGE_BASE = "knowledge_base"
    EVENTS_SCRAPER = "events_scraper"
    DATABASE = "database"
    GEMINI = "gemini"


@dataclass
class UserContext:
    """Contexto del usuario"""
    user_id: int
    language: str
    conversation_history: List[Dict]
    current_intent: Optional[IntentType] = None
    session_data: Dict = None

    def __post_init__(self):
        if self.session_data is None:
            self.session_data = {}


@dataclass
class OrchestrationResult:
    """Resultado de la orquestacion"""
    response_text: str
    tools_used: List[ToolType]
    intent_detected: IntentType
    context_enriched: bool
    confidence: float


# ============================================================================
# CLASE PRINCIPAL: MCPOrchestrator
# ============================================================================

class MCPOrchestrator:
    """
    Orquestador MCP - Coordina todas las interacciones del bot

    RESPONSABILIDADES:
    1. Detectar intencion del usuario
    2. Seleccionar herramientas apropiadas
    3. Enriquecer contexto para Gemini
    4. Coordinar respuesta final
    """

    def __init__(self):
        """Inicializar orquestador MCP"""
        logger.info("MCP Orchestrator inicializado")

        # Keywords para deteccion de intents
        self.intent_keywords = {
            IntentType.LUGARES_TURISTICOS: [
                'lugar', 'lugares', 'turistico', 'visitar', 'ver', 'conocer',
                'monumento', 'museo', 'parque', 'mirador', 'atraccion',
                'donde ir', 'que ver', 'recomendar', 'place', 'visit', 'attraction'
            ],
            IntentType.EVENTOS: [
                'evento', 'eventos', 'festival', 'feria', 'concierto',
                'actividad', 'actividades', 'show', 'presentacion',
                'que hacer', 'event', 'activity', 'concert'
            ],
            IntentType.EMERGENCIA: [
                'emergencia', 'ayuda', 'policia', 'hospital', 'urgencia',
                'peligro', 'seguridad', 'emergency', 'help', 'police', 'danger'
            ],
            IntentType.GASTRONOMIA: [
                'comer', 'comida', 'restaurante', 'bar', 'cafe',
                'gastronomia', 'plato', 'tipico', 'food', 'restaurant', 'eat'
            ],
            IntentType.TRANSPORTE: [
                'transporte', 'taxi', 'bus', 'mio', 'uber',
                'llegar', 'como ir', 'movilidad', 'transport', 'how to get'
            ],
            IntentType.SALUDO: [
                'hola', 'buenos', 'buenas', 'saludos', 'hey',
                'hello', 'hi', 'good morning', 'good afternoon'
            ],
            IntentType.DESPEDIDA: [
                'adios', 'chao', 'gracias', 'hasta luego',
                'bye', 'goodbye', 'thank you', 'thanks'
            ]
        }

    def detect_intent(self, user_message: str) -> Tuple[IntentType, float]:
        """
        Detectar intencion del usuario usando keywords

        Args:
            user_message: Mensaje del usuario

        Returns:
            Tuple[IntentType, confidence_score]
        """
        message_lower = user_message.lower()

        # Scoring por intent
        intent_scores = {}

        for intent, keywords in self.intent_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in message_lower:
                    score += 1

            if score > 0:
                intent_scores[intent] = score

        # Si no hay matches, es conversacion general
        if not intent_scores:
            return IntentType.GENERAL, 0.5

        # Obtener intent con mayor score
        best_intent = max(intent_scores, key=intent_scores.get)
        max_score = intent_scores[best_intent]

        # Calcular confidence (normalizado)
        confidence = min(max_score / 3, 1.0)  # Max 3 keywords = 100%

        logger.info(f"Intent detectado: {best_intent.value} (confidence: {confidence:.2f})")

        return best_intent, confidence

    def select_tools(self, intent: IntentType) -> List[ToolType]:
        """
        Seleccionar herramientas apropiadas segun intent

        Args:
            intent: Intencion detectada

        Returns:
            Lista de herramientas a usar
        """
        tool_mapping = {
            IntentType.LUGARES_TURISTICOS: [
                ToolType.KNOWLEDGE_BASE,
                ToolType.DATABASE,
                ToolType.GEMINI
            ],
            IntentType.EVENTOS: [
                ToolType.EVENTS_SCRAPER,
                ToolType.KNOWLEDGE_BASE,
                ToolType.GEMINI
            ],
            IntentType.EMERGENCIA: [
                ToolType.KNOWLEDGE_BASE,
                ToolType.GEMINI
            ],
            IntentType.GASTRONOMIA: [
                ToolType.KNOWLEDGE_BASE,
                ToolType.GEMINI
            ],
            IntentType.TRANSPORTE: [
                ToolType.KNOWLEDGE_BASE,
                ToolType.GEMINI
            ],
            IntentType.GENERAL: [
                ToolType.DATABASE,
                ToolType.GEMINI
            ],
            IntentType.SALUDO: [
                ToolType.GEMINI
            ],
            IntentType.DESPEDIDA: [
                ToolType.GEMINI
            ]
        }

        tools = tool_mapping.get(intent, [ToolType.GEMINI])
        logger.info(f"Herramientas seleccionadas: {[t.value for t in tools]}")

        return tools

    def enrich_context(
        self,
        user_context: UserContext,
        intent: IntentType,
        tools: List[ToolType],
        knowledge_context: str = ""
    ) -> str:
        """
        Enriquecer contexto para Gemini con informacion relevante

        Args:
            user_context: Contexto del usuario
            intent: Intencion detectada
            tools: Herramientas seleccionadas
            knowledge_context: Contexto de knowledge base

        Returns:
            Contexto enriquecido como string
        """
        context_parts = []

        # 1. Informacion de intent
        context_parts.append(f"[INTENT: {intent.value}]")

        # 2. Herramientas disponibles
        context_parts.append(f"[TOOLS: {', '.join([t.value for t in tools])}]")

        # 3. Knowledge base context si existe
        if knowledge_context:
            context_parts.append("[KNOWLEDGE BASE DATA]")
            context_parts.append(knowledge_context)

        # 4. Historial reciente (ultimos 3 mensajes)
        if user_context.conversation_history:
            context_parts.append("[RECENT CONVERSATION]")
            for msg in user_context.conversation_history[-3:]:
                role = msg.get('role', 'user')
                content = msg.get('message', '')[:100]  # Max 100 chars
                context_parts.append(f"{role}: {content}")

        # 5. Preferencias del usuario si existen
        if user_context.session_data:
            context_parts.append(f"[USER PREFERENCES: {user_context.session_data}]")

        enriched_context = "\n".join(context_parts)

        logger.info(f"Contexto enriquecido: {len(enriched_context)} chars")

        return enriched_context

    async def orchestrate(
        self,
        user_message: str,
        user_context: UserContext,
        knowledge_context: str = "",
        gemini_generate_func = None
    ) -> OrchestrationResult:
        """
        Orquestar toda la interaccion

        FLUJO:
        1. Detectar intent
        2. Seleccionar tools
        3. Enriquecer contexto
        4. Generar respuesta con Gemini
        5. Retornar resultado

        Args:
            user_message: Mensaje del usuario
            user_context: Contexto del usuario
            knowledge_context: Contexto de knowledge base
            gemini_generate_func: Funcion para generar con Gemini

        Returns:
            OrchestrationResult con respuesta y metadata
        """
        try:
            # PASO 1: Detectar intent
            intent, confidence = self.detect_intent(user_message)
            user_context.current_intent = intent

            # PASO 2: Seleccionar tools
            tools = self.select_tools(intent)

            # PASO 3: Enriquecer contexto
            enriched_context = self.enrich_context(
                user_context=user_context,
                intent=intent,
                tools=tools,
                knowledge_context=knowledge_context
            )

            # PASO 4: Generar respuesta con Gemini
            if gemini_generate_func:
                response_text = await gemini_generate_func(
                    user_message=user_message,
                    conversation_history=user_context.conversation_history,
                    language=user_context.language,
                    knowledge_context=enriched_context
                )
            else:
                response_text = "Error: No Gemini function provided"

            # PASO 5: Crear resultado
            result = OrchestrationResult(
                response_text=response_text,
                tools_used=tools,
                intent_detected=intent,
                context_enriched=True,
                confidence=confidence
            )

            logger.info(f"Orquestacion completada: intent={intent.value}, tools={len(tools)}")

            return result

        except Exception as e:
            logger.error(f"Error en orquestacion: {e}")

            # Fallback result
            return OrchestrationResult(
                response_text="Lo siento, ocurrio un error procesando tu mensaje.",
                tools_used=[ToolType.GEMINI],
                intent_detected=IntentType.GENERAL,
                context_enriched=False,
                confidence=0.0
            )

    def analyze_conversation_flow(
        self,
        conversation_history: List[Dict]
    ) -> Dict:
        """
        Analizar flujo de conversacion para insights

        Args:
            conversation_history: Historial de conversacion

        Returns:
            Dict con analisis (intents comunes, temas, etc)
        """
        if not conversation_history:
            return {"total_messages": 0}

        analysis = {
            "total_messages": len(conversation_history),
            "user_messages": 0,
            "assistant_messages": 0,
            "intents_detected": {},
            "avg_message_length": 0
        }

        total_length = 0

        for msg in conversation_history:
            role = msg.get('role', 'user')
            message = msg.get('message', '')

            if role == 'user':
                analysis["user_messages"] += 1
                # Detectar intent historico
                intent, _ = self.detect_intent(message)
                intent_key = intent.value
                analysis["intents_detected"][intent_key] = \
                    analysis["intents_detected"].get(intent_key, 0) + 1
            else:
                analysis["assistant_messages"] += 1

            total_length += len(message)

        if analysis["total_messages"] > 0:
            analysis["avg_message_length"] = total_length / analysis["total_messages"]

        return analysis


# ============================================================================
# SINGLETON INSTANCE
# ============================================================================

_orchestrator_instance = None

def get_orchestrator() -> MCPOrchestrator:
    """
    Obtener instancia singleton del orquestrador

    Returns:
        MCPOrchestrator instance
    """
    global _orchestrator_instance
    if _orchestrator_instance is None:
        _orchestrator_instance = MCPOrchestrator()
    return _orchestrator_instance


# ============================================================================
# TESTING
# ============================================================================

if __name__ == '__main__':
    # Test basico
    orchestrator = get_orchestrator()

    # Test 1: Intent detection
    test_messages = [
        "Que lugares turisticos me recomiendas?",
        "Donde puedo comer comida tipica?",
        "Que eventos hay este fin de semana?",
        "Necesito un taxi",
        "Hola como estas?"
    ]

    print("=== TEST: Intent Detection ===\n")
    for msg in test_messages:
        intent, conf = orchestrator.detect_intent(msg)
        print(f"Mensaje: {msg}")
        print(f"Intent: {intent.value}, Confidence: {conf:.2f}\n")

    # Test 2: Tool selection
    print("\n=== TEST: Tool Selection ===\n")
    for intent in IntentType:
        tools = orchestrator.select_tools(intent)
        print(f"{intent.value}: {[t.value for t in tools]}")
