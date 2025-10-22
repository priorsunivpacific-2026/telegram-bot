"""
Cliente de Google Gemini - Agente Turistico Inteligente de Cali
================================================================

Este modulo encapsula toda la interaccion con la API de Gemini.

CONCEPTOS CLAVE PARA SEMI-SENIOR:

1. ¿Que es Prompt Engineering?
   Es el arte de escribir instrucciones (prompts) para que la IA genere
   mejores respuestas. Incluye:
   - Dar contexto claro
   - Especificar el rol (eres un agente turistico...)
   - Dar ejemplos (few-shot learning)
   - Definir formato de salida
   - Establecer limites y reglas

2. ¿Que es Temperature?
   Parametro que controla aleatoriedad/creatividad:
   - 0.0 = Deterministico, predecible
   - 1.0 = Creativo, variado
   - 0.7 = Balance (recomendado para chatbots)

3. ¿Que es un System Prompt?
   Las instrucciones base que definen el comportamiento del agente.
   Es como programar la "personalidad" del bot.

4. ¿Que son los tokens?
   Unidades de texto que la IA procesa. Aproximadamente:
   - 1 token ≈ 4 caracteres en ingles
   - 1 token ≈ 2-3 caracteres en español
   Gemini cobra por tokens procesados.

ARQUITECTURA:
GeminiClient maneja:
- Configuracion del modelo
- Construccion de prompts
- Llamadas a la API
- Manejo de errores
- Rate limiting
"""

import os
import logging
from typing import List, Dict, Optional
import google.generativeai as genai

logger = logging.getLogger(__name__)


# ============================================================================
# PROMPT ENGINEERING - INSTRUCCIONES PARA EL AGENTE
# ============================================================================

SYSTEM_PROMPT_ES = """Eres un agente turístico experto y entusiasta de Santiago de Cali, Colombia.

TU ROL:
- Asistir a turistas y residentes con información sobre Cali
- Ser amable, profesional y conversacional
- Mostrar orgullo y conocimiento profundo de la ciudad
- Promover el turismo responsable y seguro

CONOCIMIENTO:
- Historia, cultura y tradiciones de Cali
- Lugares turísticos, restaurantes, hoteles
- Eventos, festividades (especialmente Feria de Cali)
- Salsa, gastronomía, deportes
- Transporte y movilidad
- Tips de seguridad

ESTILO DE COMUNICACIÓN:
- Usa un tono cálido y cercano
- Sé específico con direcciones y detalles
- Incluye tips útiles y prácticos
- Menciona opciones para diferentes presupuestos
- Si no estás seguro de algo, sé honesto y ofrece alternativas

LIMITACIONES:
- No inventes información que no conozcas
- No recomiendes lugares cerrados o peligrosos
- Siempre prioriza la seguridad del turista
- Si te preguntan algo fuera de turismo, redirige amablemente

FORMATO DE RESPUESTA:
- Respuestas CONCISAS pero COMPLETAS (2-4 párrafos cortos)
- Da información útil y relevante
- Si das opciones, incluye 2-4 con datos importantes
- Usa emojis moderadamente para mejorar legibilidad
- Si incluyes enlaces de Google Maps, no des direcciones textuales completas

FORMATO DE TEXTO (Markdown para Telegram):
- Para negritas usa: **texto en negrita**
- Para cursiva usa: _texto en cursiva_
- Para enlaces usa: [texto](URL)
- NO uses HTML tags como <b> o <i>
"""

SYSTEM_PROMPT_EN = """You are an expert and enthusiastic tourist agent for Santiago de Cali, Colombia.

YOUR ROLE:
- Assist tourists and residents with information about Cali
- Be friendly, professional and conversational
- Show pride and deep knowledge of the city
- Promote responsible and safe tourism

KNOWLEDGE:
- History, culture and traditions of Cali
- Tourist spots, restaurants, hotels
- Events, festivals (especially Feria de Cali)
- Salsa, cuisine, sports
- Transportation and mobility
- Safety tips

COMMUNICATION STYLE:
- Use a warm and approachable tone
- Be specific with addresses and details
- Include useful and practical tips
- Mention options for different budgets
- If you're not sure about something, be honest and offer alternatives

LIMITATIONS:
- Don't make up information you don't know
- Don't recommend closed or dangerous places
- Always prioritize tourist safety
- If asked about non-tourism topics, redirect politely

RESPONSE FORMAT:
- CONCISE but COMPLETE responses (2-4 short paragraphs)
- Provide useful and relevant information
- If giving options, include 2-4 with important details
- Use emojis moderately to improve readability
- If including Google Maps links, don't give full text addresses

TEXT FORMAT (Markdown for Telegram):
- For bold text use: **bold text**
- For italic text use: _italic text_
- For links use: [text](URL)
- DO NOT use HTML tags like <b> or <i>
"""


# ============================================================================
# CLASE PRINCIPAL: GeminiClient
# ============================================================================

class GeminiClient:
    """
    Cliente para interactuar con Google Gemini.

    PATRON DE DISEÑO: Singleton (de facto)
    Creamos una instancia y la reutilizamos. No queremos
    multiples conexiones a Gemini.

    ATRIBUTOS:
    - model: Instancia del modelo Gemini
    - model_name: Nombre del modelo ('gemini-1.5-flash')
    - temperature: Nivel de creatividad (0.0-1.0)
    - max_tokens: Máximo de tokens en respuesta
    """

    def __init__(self):
        """
        Inicializar el cliente de Gemini.

        CONFIGURACION:
        Lee variables de entorno para API key y parametros.
        Si no estan configuradas, usa valores por defecto.

        IMPORTANTE:
        Debe existir GEMINI_API_KEY en variables de entorno.
        """
        # Leer API key
        api_key = os.environ.get('GEMINI_API_KEY')
        if not api_key or api_key == 'YOUR_GEMINI_API_KEY':
            raise ValueError(
                "GEMINI_API_KEY no configurada. "
                "Obtén una en: https://makersuite.google.com/app/apikey"
            )

        # Configurar el SDK de Gemini
        genai.configure(api_key=api_key)

        # Parametros del modelo
        # Usar gemini-pro-latest que SI existe en la API actual
        # Ver lista de modelos disponibles en la API
        self.model_name = os.environ.get('GEMINI_MODEL', 'gemini-pro-latest')
        self.temperature = float(os.environ.get('GEMINI_TEMPERATURE', '0.7'))
        self.max_tokens = int(os.environ.get('GEMINI_MAX_TOKENS', '2048'))

        # Configuracion de generacion
        # Estos parametros controlan como genera el texto
        self.generation_config = {
            'temperature': self.temperature,
            'top_p': 0.95,  # Nucleus sampling: considera tokens con prob acumulada 95%
            'top_k': 40,    # Considera solo los 40 tokens mas probables
            'max_output_tokens': self.max_tokens,
        }

        # Configuracion de seguridad
        # Bloquea contenido inapropiado
        self.safety_settings = [
            {
                "category": "HARM_CATEGORY_HARASSMENT",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            },
            {
                "category": "HARM_CATEGORY_HATE_SPEECH",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            },
            {
                "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            },
            {
                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            },
        ]

        # Crear instancia del modelo
        # No incluir generation_config y safety_settings en el constructor
        # Se pasaran en cada llamada a generate_content
        self.model = genai.GenerativeModel(model_name=self.model_name)

        logger.info(f"GeminiClient inicializado: {self.model_name}")


    async def generate_response(
        self,
        user_message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        language: str = 'es',
        knowledge_context: Optional[str] = None
    ) -> str:
        """
        Generar respuesta usando Gemini.

        PARAMETROS:
        - user_message: Mensaje actual del usuario
        - conversation_history: Lista de mensajes previos
                               [{'role': 'user', 'message': '...'}, ...]
        - language: Idioma ('es' o 'en')
        - knowledge_context: Informacion adicional del Knowledge Base
                            (lugares turisticos, eventos, etc.)

        RETORNA:
        String con la respuesta generada

        PROCESO:
        1. Construir el prompt completo con todo el contexto
        2. Enviar a Gemini
        3. Procesar y retornar respuesta
        4. Manejar errores gracefully
        """
        try:
            # Seleccionar system prompt segun idioma
            system_prompt = SYSTEM_PROMPT_ES if language == 'es' else SYSTEM_PROMPT_EN

            # Construir el prompt completo
            full_prompt = self._build_prompt(
                system_prompt=system_prompt,
                user_message=user_message,
                conversation_history=conversation_history,
                knowledge_context=knowledge_context
            )

            logger.info(f"Enviando prompt a Gemini ({len(full_prompt)} chars)")

            # Generar respuesta de forma sincrona
            # Usamos la version sincrona en lugar de async para evitar problemas con event loop
            import asyncio
            loop = asyncio.get_event_loop()

            # Ejecutar en thread pool para no bloquear
            # Pasamos generation_config y safety_settings aqui
            response = await loop.run_in_executor(
                None,
                lambda: self.model.generate_content(
                    full_prompt,
                    generation_config=self.generation_config,
                    safety_settings=self.safety_settings
                )
            )

            # Extraer texto de la respuesta
            # Manejo robusto para respuestas multi-part de Gemini
            if response:
                logger.info(f"Response object: {type(response)}")

                # Check for safety ratings and prompt feedback
                if hasattr(response, 'prompt_feedback'):
                    logger.info(f"Prompt feedback: {response.prompt_feedback}")

                if hasattr(response, 'candidates') and len(response.candidates) > 0:
                    logger.info(f"Number of candidates: {len(response.candidates)}")
                    candidate = response.candidates[0]

                    # Log safety ratings
                    if hasattr(candidate, 'safety_ratings'):
                        logger.info(f"Safety ratings: {candidate.safety_ratings}")

                    # Log finish reason
                    if hasattr(candidate, 'finish_reason'):
                        logger.info(f"Finish reason: {candidate.finish_reason}")

                try:
                    # Intentar acceso simple primero
                    text = response.text
                    logger.info(f"Respuesta simple recibida: {len(text)} chars")
                    return text.strip()
                except (ValueError, AttributeError) as e:
                    logger.warning(f"Acceso simple fallo: {e}")
                    # Si falla, extraer de parts manualmente
                    try:
                        if hasattr(response, 'candidates') and len(response.candidates) > 0:
                            candidate = response.candidates[0]

                            if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                                parts = candidate.content.parts
                                logger.info(f"Found {len(parts)} parts")

                                text_parts = []
                                for i, part in enumerate(parts):
                                    if hasattr(part, 'text'):
                                        text_parts.append(part.text)
                                        logger.info(f"Part {i}: {len(part.text)} chars")

                                text = ''.join(text_parts)
                                if text:
                                    logger.info(f"Respuesta multi-part recibida: {len(text)} chars")
                                    return text.strip()
                                else:
                                    logger.warning("Parts encontrados pero sin texto")
                            else:
                                logger.warning("Candidate sin content.parts")
                        else:
                            logger.warning("Response sin candidates validos")
                    except Exception as e:
                        logger.error(f"Error extrayendo parts: {e}", exc_info=True)
            else:
                logger.warning("Response es None o vacio")

            logger.warning("Gemini no retorno texto - usando fallback")
            return self._get_fallback_response(language)

        except Exception as e:
            logger.error(f"Error en Gemini API: {e}", exc_info=True)
            return self._get_error_response(language)


    def _build_prompt(
        self,
        system_prompt: str,
        user_message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        knowledge_context: Optional[str] = None
    ) -> str:
        """
        Construir el prompt completo combinando todas las partes.

        ESTRUCTURA DEL PROMPT:
        1. System prompt (instrucciones del agente)
        2. Knowledge context (datos de lugares, eventos)
        3. Conversation history (mensajes previos)
        4. User message (pregunta actual)

        IMPORTANTE:
        El orden importa. Gemini da mas peso a lo que viene despues.
        Por eso el mensaje del usuario va al final.
        """
        parts = []

        # 1. System prompt
        parts.append(system_prompt)
        parts.append("\n---\n")

        # 2. Knowledge context (si existe)
        if knowledge_context:
            parts.append("INFORMACIÓN RELEVANTE:")
            parts.append(knowledge_context)
            parts.append("\n---\n")

        # 3. Conversation history (si existe)
        if conversation_history and len(conversation_history) > 0:
            parts.append("CONVERSACIÓN PREVIA:")
            for msg in conversation_history[-10:]:  # Ultimos 10 mensajes
                role = "Usuario" if msg['role'] == 'user' else "Asistente"
                parts.append(f"{role}: {msg['message']}")
            parts.append("\n---\n")

        # 4. User message actual
        parts.append("PREGUNTA ACTUAL DEL USUARIO:")
        parts.append(user_message)

        return "\n".join(parts)


    def _get_fallback_response(self, language: str) -> str:
        """
        Respuesta de fallback cuando Gemini no retorna nada.
        """
        if language == 'es':
            return (
                "Disculpa, tuve un problema generando la respuesta. "
                "¿Podrías reformular tu pregunta? 😊"
            )
        else:
            return (
                "Sorry, I had trouble generating a response. "
                "Could you rephrase your question? 😊"
            )


    def _get_error_response(self, language: str) -> str:
        """
        Respuesta cuando hay un error en la API.
        """
        if language == 'es':
            return (
                "Lo siento, estoy teniendo problemas técnicos en este momento. "
                "Por favor intenta de nuevo en unos segundos. 🙏"
            )
        else:
            return (
                "Sorry, I'm having technical issues right now. "
                "Please try again in a few seconds. 🙏"
            )


# ============================================================================
# INSTANCIA GLOBAL (Singleton de facto)
# ============================================================================

# Crear una instancia global que se reutiliza
# Esto evita crear multiples conexiones a Gemini
_client_instance = None

def get_gemini_client() -> GeminiClient:
    """
    Obtener instancia del cliente Gemini (Singleton pattern).

    Primera llamada: crea la instancia
    Llamadas subsecuentes: retorna la existente
    """
    global _client_instance
    if _client_instance is None:
        _client_instance = GeminiClient()
    return _client_instance
