"""
Memory Manager - Sistema de Gestión de Memoria Conversacional
==============================================================

Sistema para gestionar el contexto, preferencias y seguimiento de conversaciones
del bot turístico de Cali.

Características:
- Seguimiento de temas de conversación
- Detección de preferencias del usuario
- Resumen de conversaciones largas
- Gestión de memoria a corto y largo plazo
- Recomendaciones personalizadas basadas en historial

Autor: Sistema Multi-Agente Cali
Fecha: 2025-10-22
"""

import logging
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from collections import Counter, defaultdict
from database import get_conversation_history

logger = logging.getLogger(__name__)


# ============================================================================
# CONFIGURACIÓN
# ============================================================================

# Ventana de memoria a corto plazo (últimos N mensajes)
SHORT_TERM_WINDOW = 10

# Tiempo para considerar conversación "activa" (minutos)
ACTIVE_CONVERSATION_WINDOW = 30

# Categorías de interés que el bot puede trackear
INTEREST_CATEGORIES = {
    'lugares': ['cristo', 'gato', 'ermita', 'san antonio', 'museo', 'tres cruces', 'zoologico'],
    'gastronomia': ['comida', 'comer', 'restaurante', 'plato', 'sancocho', 'aborrajado'],
    'eventos': ['evento', 'festival', 'feria', 'concierto', 'salsa', 'petronio'],
    'transporte': ['llegar', 'ruta', 'transporte', 'mio', 'taxi', 'bus'],
    'naturaleza': ['naturaleza', 'cerro', 'mirador', 'caminata', 'parque'],
    'salsa': ['salsa', 'bailar', 'discoteca', 'salsoteca', 'baile'],
    'cultura': ['cultura', 'historia', 'colonial', 'iglesia', 'museo']
}


# ============================================================================
# CLASES DE MEMORIA
# ============================================================================

class ConversationMemory:
    """Gestiona la memoria de una conversación específica"""

    def __init__(self, user_id: int):
        self.user_id = user_id
        self.interests: Counter = Counter()
        self.mentioned_places: List[str] = []
        self.mentioned_topics: List[str] = []
        self.preferences: Dict = {}
        self.last_query: Optional[str] = None
        self.conversation_summary: str = ""

    def to_dict(self) -> Dict:
        """Serializa la memoria a diccionario"""
        return {
            'user_id': self.user_id,
            'interests': dict(self.interests),
            'mentioned_places': self.mentioned_places,
            'mentioned_topics': self.mentioned_topics,
            'preferences': self.preferences,
            'last_query': self.last_query,
            'conversation_summary': self.conversation_summary
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'ConversationMemory':
        """Crea memoria desde diccionario"""
        memory = cls(data['user_id'])
        memory.interests = Counter(data.get('interests', {}))
        memory.mentioned_places = data.get('mentioned_places', [])
        memory.mentioned_topics = data.get('mentioned_topics', [])
        memory.preferences = data.get('preferences', {})
        memory.last_query = data.get('last_query')
        memory.conversation_summary = data.get('conversation_summary', '')
        return memory


class MemoryManager:
    """Gestor principal de memoria del bot"""

    def __init__(self):
        # Cache de memoria activa por usuario
        self._active_memories: Dict[int, ConversationMemory] = {}
        logger.info("MemoryManager inicializado")

    def get_memory(self, user_id: int) -> ConversationMemory:
        """Obtiene o crea memoria para un usuario"""
        if user_id not in self._active_memories:
            self._active_memories[user_id] = ConversationMemory(user_id)
        return self._active_memories[user_id]

    async def analyze_message(self, user_id: int, message: str) -> Dict:
        """
        Analiza un mensaje y actualiza la memoria del usuario

        Returns:
            Dict con análisis del mensaje
        """
        memory = self.get_memory(user_id)
        analysis = {
            'detected_interests': [],
            'detected_places': [],
            'is_follow_up': False,
            'context_needed': False
        }

        message_lower = message.lower()

        # Detectar intereses por categoría
        for category, keywords in INTEREST_CATEGORIES.items():
            for keyword in keywords:
                if keyword in message_lower:
                    memory.interests[category] += 1
                    if category not in analysis['detected_interests']:
                        analysis['detected_interests'].append(category)

        # Detectar si es follow-up (referencias a conversación anterior)
        follow_up_indicators = ['también', 'otro', 'más', 'además', 'y', 'otra']
        if any(ind in message_lower for ind in follow_up_indicators):
            analysis['is_follow_up'] = True
            analysis['context_needed'] = True

        # Detectar preguntas de seguimiento
        if message.startswith(('y ', 'también ', 'otro ', 'más ')):
            analysis['is_follow_up'] = True

        # Guardar último mensaje
        memory.last_query = message
        memory.mentioned_topics.append({
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'interests': analysis['detected_interests']
        })

        # Mantener solo últimos 20 topics
        if len(memory.mentioned_topics) > 20:
            memory.mentioned_topics = memory.mentioned_topics[-20:]

        logger.info(f"Análisis mensaje user {user_id}: {analysis}")
        return analysis

    async def get_conversation_context(self, user_id: int, max_messages: int = SHORT_TERM_WINDOW) -> str:
        """
        Genera contexto de conversación reciente para el usuario

        Returns:
            String con resumen del contexto conversacional
        """
        memory = self.get_memory(user_id)
        context_parts = []

        # Obtener historial de BD
        try:
            history = await get_conversation_history(user_id, limit=max_messages)

            if not history:
                return ""

            # Generar resumen de intereses principales
            if memory.interests:
                top_interests = memory.interests.most_common(3)
                interests_str = ", ".join([f"{cat}" for cat, count in top_interests])
                context_parts.append(f"INTERESES DEL USUARIO: {interests_str}")

            # Resumen de mensajes recientes
            recent_user_messages = [
                msg['message'] for msg in history[-5:]
                if msg['role'] == 'user'
            ]

            if recent_user_messages:
                context_parts.append(f"\nÚLTIMAS CONSULTAS:")
                for i, msg in enumerate(recent_user_messages[-3:], 1):
                    context_parts.append(f"  {i}. {msg[:100]}")

            # Contexto de follow-up
            if memory.last_query:
                context_parts.append(f"\nÚLTIMA PREGUNTA: {memory.last_query}")

        except Exception as e:
            logger.error(f"Error obteniendo contexto: {e}")

        return "\n".join(context_parts) if context_parts else ""

    async def generate_personalized_recommendations(self, user_id: int) -> List[str]:
        """
        Genera recomendaciones personalizadas basadas en el historial del usuario

        Returns:
            Lista de recomendaciones personalizadas
        """
        memory = self.get_memory(user_id)
        recommendations = []

        if not memory.interests:
            return []

        # Top 3 intereses
        top_interests = memory.interests.most_common(3)

        # Recomendaciones por categoría
        for category, count in top_interests:
            if category == 'gastronomia':
                recommendations.append(
                    "💡 Basado en tu interés por la gastronomía, te recomiendo visitar "
                    "el barrio Granada y probar los restaurantes locales."
                )
            elif category == 'salsa':
                recommendations.append(
                    "💃 Como amante de la salsa, no te pierdas Zaperoco o Tin Tin Deo "
                    "los viernes por la noche."
                )
            elif category == 'naturaleza':
                recommendations.append(
                    "🌳 Para más naturaleza, te sugiero las rutas del Río Pance o "
                    "los Farallones de Cali."
                )
            elif category == 'cultura':
                recommendations.append(
                    "🎨 Para cultura, visita el Museo La Tertulia o el barrio "
                    "San Antonio con su arquitectura colonial."
                )

        return recommendations[:2]  # Máximo 2 recomendaciones

    async def summarize_long_conversation(self, user_id: int) -> str:
        """
        Genera un resumen de conversación larga para optimizar tokens

        Returns:
            Resumen compacto de la conversación
        """
        memory = self.get_memory(user_id)

        try:
            # Obtener historial completo
            history = await get_conversation_history(user_id, limit=50)

            if len(history) < 10:
                return ""  # No necesita resumen si es corta

            # Contar temas principales
            all_messages = " ".join([msg['message'].lower() for msg in history if msg['role'] == 'user'])

            summary_parts = []

            # Resumen de intereses
            if memory.interests:
                top_3 = memory.interests.most_common(3)
                summary_parts.append(
                    f"Temas principales: {', '.join([cat for cat, _ in top_3])}"
                )

            # Lugares mencionados
            places_mentioned = []
            place_keywords = ['cristo rey', 'gato de tejada', 'san antonio', 'ermita', 'zoologico']
            for place in place_keywords:
                if place in all_messages:
                    places_mentioned.append(place)

            if places_mentioned:
                summary_parts.append(f"Lugares consultados: {', '.join(places_mentioned[:3])}")

            # Número de interacciones
            user_msgs = len([m for m in history if m['role'] == 'user'])
            summary_parts.append(f"Conversación de {user_msgs} mensajes")

            memory.conversation_summary = " | ".join(summary_parts)
            logger.info(f"Resumen generado para user {user_id}: {memory.conversation_summary}")

            return memory.conversation_summary

        except Exception as e:
            logger.error(f"Error generando resumen: {e}")
            return ""

    def get_user_profile(self, user_id: int) -> Dict:
        """
        Genera perfil completo del usuario basado en su memoria

        Returns:
            Diccionario con perfil del usuario
        """
        memory = self.get_memory(user_id)

        profile = {
            'user_id': user_id,
            'top_interests': memory.interests.most_common(5),
            'total_topics': len(memory.mentioned_topics),
            'preferences': memory.preferences,
            'summary': memory.conversation_summary
        }

        # Clasificar tipo de usuario
        if memory.interests:
            top_interest = memory.interests.most_common(1)[0][0]
            profile['user_type'] = {
                'gastronomia': 'Foodie',
                'salsa': 'Salsero',
                'cultura': 'Explorador Cultural',
                'naturaleza': 'Aventurero',
                'eventos': 'Party Enthusiast'
            }.get(top_interest, 'Turista General')
        else:
            profile['user_type'] = 'Nuevo Usuario'

        return profile

    def clear_memory(self, user_id: int):
        """Limpia la memoria de un usuario"""
        if user_id in self._active_memories:
            del self._active_memories[user_id]
            logger.info(f"Memoria limpiada para user {user_id}")


# ============================================================================
# SINGLETON GLOBAL
# ============================================================================

_memory_manager: Optional[MemoryManager] = None

def get_memory_manager() -> MemoryManager:
    """Obtiene la instancia singleton del MemoryManager"""
    global _memory_manager
    if _memory_manager is None:
        _memory_manager = MemoryManager()
    return _memory_manager


# ============================================================================
# FUNCIONES DE UTILIDAD
# ============================================================================

async def enrich_context_with_memory(user_id: int, current_message: str, base_context: str) -> str:
    """
    Enriquece el contexto base con información de memoria conversacional

    Args:
        user_id: ID del usuario
        current_message: Mensaje actual del usuario
        base_context: Contexto base de knowledge_base

    Returns:
        Contexto enriquecido con memoria conversacional
    """
    manager = get_memory_manager()

    # Analizar mensaje
    analysis = await manager.analyze_message(user_id, current_message)

    # Obtener contexto conversacional
    conv_context = await manager.get_conversation_context(user_id)

    # Construir contexto enriquecido
    enriched_parts = []

    if base_context:
        enriched_parts.append(base_context)

    if conv_context:
        enriched_parts.append(f"\n{'='*60}\n")
        enriched_parts.append("CONTEXTO CONVERSACIONAL:\n")
        enriched_parts.append(conv_context)
        enriched_parts.append(f"\n{'='*60}\n")

    # Si es follow-up, agregar nota
    if analysis['is_follow_up']:
        enriched_parts.append(
            "\n⚠️ NOTA: Esta es una pregunta de seguimiento. "
            "El usuario se refiere a su consulta anterior.\n"
        )

    return "".join(enriched_parts)


async def get_personalized_greeting(user_id: int) -> str:
    """
    Genera saludo personalizado basado en el perfil del usuario

    Returns:
        Saludo personalizado
    """
    manager = get_memory_manager()
    profile = manager.get_user_profile(user_id)

    if profile['user_type'] == 'Nuevo Usuario':
        return "¡Hola! Bienvenido a Cali, la capital mundial de la salsa. ¿En qué puedo ayudarte hoy?"

    # Usuario recurrente
    user_type = profile['user_type']
    greetings = {
        'Foodie': "¡Hola de nuevo! ¿Listo para descubrir más sabores de Cali?",
        'Salsero': "¡Qué hay! ¿Buscando más ritmo salsero en la ciudad?",
        'Explorador Cultural': "¡Bienvenido! ¿Más cultura e historia de Cali hoy?",
        'Aventurero': "¡Hola! ¿Otra aventura en la naturaleza de Cali?",
        'Party Enthusiast': "¡Qué más! ¿Buscando eventos y diversión en Cali?"
    }

    return greetings.get(user_type, "¡Hola de nuevo! ¿En qué puedo ayudarte hoy?")


# Test del módulo
if __name__ == "__main__":
    import asyncio

    async def test():
        print("🧠 Testing Memory Manager\n")

        manager = get_memory_manager()
        test_user_id = 12345

        # Test 1: Analizar mensajes
        print("Test 1: Análisis de mensajes")
        messages = [
            "Dónde puedo comer sancocho en Cali?",
            "Y qué otros platos típicos hay?",
            "Me gusta bailar salsa, dónde recomendas?"
        ]

        for msg in messages:
            analysis = await manager.analyze_message(test_user_id, msg)
            print(f"  Mensaje: '{msg}'")
            print(f"  Intereses: {analysis['detected_interests']}")
            print(f"  Follow-up: {analysis['is_follow_up']}\n")

        # Test 2: Perfil de usuario
        print("Test 2: Perfil de usuario")
        profile = manager.get_user_profile(test_user_id)
        print(f"  Tipo: {profile['user_type']}")
        print(f"  Top intereses: {profile['top_interests']}\n")

        # Test 3: Recomendaciones
        print("Test 3: Recomendaciones personalizadas")
        recs = await manager.generate_personalized_recommendations(test_user_id)
        for rec in recs:
            print(f"  - {rec}")

        print("\n✅ Tests completados")

    asyncio.run(test())
