"""
ADK Runner - Integración con Telegram Bot
==========================================

Este módulo proporciona la integración entre los agentes ADK y el
sistema de Telegram existente.
"""

import os
import logging
from typing import Optional, AsyncGenerator

logger = logging.getLogger(__name__)

# Intentar importar ADK
try:
    from google.adk.agents import Agent
    from google.adk.sessions import InMemorySessionService
    from google.adk.runners import Runner
    from google import genai
    
    ADK_AVAILABLE = True
    logger.info("✅ Google ADK importado correctamente")
except ImportError as e:
    ADK_AVAILABLE = False
    logger.warning(f"⚠️ Google ADK no disponible: {e}. Usando sistema legacy.")


class ADKRunner:
    """
    Runner para ejecutar agentes ADK en el contexto del bot de Telegram.
    """
    
    def __init__(self):
        self.session_service = None
        self.runner = None
        self.root_agent = None
        self._initialized = False
        
        if ADK_AVAILABLE:
            self._initialize()
    
    def _initialize(self):
        """Inicializa el runner ADK"""
        try:
            # Importar root_agent
            from adk_agents import root_agent
            
            # Configurar API key
            api_key = os.environ.get('GEMINI_API_KEY')
            if not api_key:
                logger.error("GEMINI_API_KEY no configurada")
                return
            
            # Configurar genai
            genai.configure(api_key=api_key)
            
            # Crear session service
            self.session_service = InMemorySessionService()
            
            # Crear runner
            self.runner = Runner(
                agent=root_agent,
                app_name="cali_tourism_bot",
                session_service=self.session_service
            )
            
            self.root_agent = root_agent
            self._initialized = True
            logger.info(f"✅ ADK Runner inicializado con agente: {root_agent.name}")
            
        except Exception as e:
            logger.error(f"Error inicializando ADK Runner: {e}", exc_info=True)
            self._initialized = False
    
    @property
    def is_available(self) -> bool:
        """Verifica si ADK está disponible y configurado"""
        return ADK_AVAILABLE and self._initialized
    
    async def process_message(
        self,
        user_message: str,
        user_id: str,
        session_id: Optional[str] = None
    ) -> str:
        """
        Procesa un mensaje usando el agente ADK.
        
        Args:
            user_message: Mensaje del usuario
            user_id: ID del usuario de Telegram
            session_id: ID de sesión (opcional, se genera si no se proporciona)
        
        Returns:
            str: Respuesta del agente
        """
        if not self.is_available:
            raise RuntimeError("ADK no está disponible")
        
        try:
            from google.genai import types
            
            # Usar session_id proporcionado o generar uno
            session_id = session_id or f"telegram_{user_id}"
            
            # Crear o recuperar sesión
            session = self.session_service.get_session(
                app_name="cali_tourism_bot",
                user_id=user_id,
                session_id=session_id
            )
            
            if session is None:
                session = self.session_service.create_session(
                    app_name="cali_tourism_bot",
                    user_id=user_id,
                    session_id=session_id
                )
            
            # Crear contenido del mensaje
            content = types.Content(
                role='user',
                parts=[types.Part(text=user_message)]
            )
            
            # Ejecutar agente
            final_response = ""
            async for event in self.runner.run_async(
                session_id=session_id,
                user_id=user_id,
                new_message=content
            ):
                # Acumular respuesta de texto
                if hasattr(event, 'text') and event.text:
                    final_response += event.text
                elif hasattr(event, 'content') and event.content:
                    for part in event.content.parts:
                        if hasattr(part, 'text') and part.text:
                            final_response += part.text
            
            return final_response.strip() if final_response else "Lo siento, no pude procesar tu mensaje."
            
        except Exception as e:
            logger.error(f"Error procesando mensaje con ADK: {e}", exc_info=True)
            raise
    
    async def process_message_streaming(
        self,
        user_message: str,
        user_id: str,
        session_id: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        """
        Procesa un mensaje con streaming de respuesta.
        
        Yields:
            str: Fragmentos de la respuesta
        """
        if not self.is_available:
            raise RuntimeError("ADK no está disponible")
        
        try:
            from google.genai import types
            
            session_id = session_id or f"telegram_{user_id}"
            
            # Crear o recuperar sesión
            session = self.session_service.get_session(
                app_name="cali_tourism_bot",
                user_id=user_id,
                session_id=session_id
            )
            
            if session is None:
                session = self.session_service.create_session(
                    app_name="cali_tourism_bot",
                    user_id=user_id,
                    session_id=session_id
                )
            
            content = types.Content(
                role='user',
                parts=[types.Part(text=user_message)]
            )
            
            async for event in self.runner.run_async(
                session_id=session_id,
                user_id=user_id,
                new_message=content
            ):
                if hasattr(event, 'text') and event.text:
                    yield event.text
                elif hasattr(event, 'content') and event.content:
                    for part in event.content.parts:
                        if hasattr(part, 'text') and part.text:
                            yield part.text
                            
        except Exception as e:
            logger.error(f"Error en streaming ADK: {e}", exc_info=True)
            raise


# Singleton instance
_adk_runner: Optional[ADKRunner] = None


def get_adk_runner() -> ADKRunner:
    """Obtiene la instancia singleton del ADK Runner"""
    global _adk_runner
    if _adk_runner is None:
        _adk_runner = ADKRunner()
    return _adk_runner


async def process_with_adk(
    user_message: str,
    user_id: str,
    session_id: Optional[str] = None,
    use_fallback: bool = True
) -> str:
    """
    Función de conveniencia para procesar mensajes con ADK.
    
    Si ADK no está disponible y use_fallback es True, usa el sistema legacy.
    
    Args:
        user_message: Mensaje del usuario
        user_id: ID del usuario
        session_id: ID de sesión opcional
        use_fallback: Si usar sistema legacy como fallback
    
    Returns:
        str: Respuesta generada
    """
    runner = get_adk_runner()
    
    if runner.is_available:
        try:
            return await runner.process_message(user_message, user_id, session_id)
        except Exception as e:
            logger.warning(f"ADK falló, intentando fallback: {e}")
            if not use_fallback:
                raise
    
    if use_fallback:
        # Fallback al sistema legacy
        logger.info("Usando sistema legacy (multi_agent_system)")
        from multi_agent_system import get_multi_agent_system
        
        mas = get_multi_agent_system()
        result = await mas.process_query(user_message, language='es')
        return result.final_response
    
    raise RuntimeError("ADK no disponible y fallback deshabilitado")
