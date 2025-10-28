"""
Agente especializado en manejo de reservas
- Extrae información de reserva de la conversación
- Valida datos completos
- Busca contacto del proveedor
- Genera solicitud formateada
- Envía email o provee información para contacto manual
"""

import os
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import re

logger = logging.getLogger(__name__)


class ReservationAgent:
    """Agente especializado en gestión de reservas"""

    def __init__(self):
        """Inicializa el agente de reservas"""
        from gemini_client import get_gemini_client
        self.gemini = get_gemini_client()

        # Importar servicios
        try:
            from contacts_database import (
                get_contact_by_tour,
                search_contact_by_name,
                get_primary_contact_method,
                format_contact_info
            )
            self.contacts = {
                'get_by_tour': get_contact_by_tour,
                'search_by_name': search_contact_by_name,
                'get_primary_contact': get_primary_contact_method,
                'format_contact': format_contact_info
            }
        except Exception as e:
            logger.error(f"Error importando contacts_database: {e}")
            self.contacts = None

        logger.info("ReservationAgent inicializado")

    async def execute(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Procesa una solicitud de reserva

        Args:
            query: Mensaje del usuario
            context: Contexto que incluye user_id, conversation_state, etc.

        Returns:
            Dict con resultado de la reserva
        """
        try:
            logger.info(f"ReservationAgent procesando: {query}")

            # Extraer información de reserva usando Gemini
            extraction = await self._extract_reservation_info(query, context)

            # Verificar si la extracción fue exitosa
            if not extraction or extraction.get('confidence', 0) < 0.3:
                return {
                    "agent_name": "ReservationAgent",
                    "success": False,
                    "needs_more_info": True,
                    "message": self._get_help_message(context.get('language', 'es')),
                    "metadata": {"extraction_failed": True}
                }

            # Verificar campos faltantes
            missing_fields = extraction.get('missing_fields', [])
            if missing_fields:
                return {
                    "agent_name": "ReservationAgent",
                    "success": False,
                    "needs_more_info": True,
                    "missing_fields": missing_fields,
                    "message": self._generate_missing_fields_prompt(missing_fields, context.get('language', 'es')),
                    "metadata": {"partial_extraction": extraction}
                }

            # Buscar contacto del proveedor
            contact = self._find_provider_contact(extraction)

            if not contact:
                return {
                    "agent_name": "ReservationAgent",
                    "success": False,
                    "message": self._generate_no_provider_message(extraction, context.get('language', 'es')),
                    "metadata": {"provider_not_found": True}
                }

            # Generar solicitud de reserva formateada
            reservation_text = self._format_reservation_request(extraction, contact, context)

            # Preparar respuesta con información de contacto
            response = {
                "agent_name": "ReservationAgent",
                "success": True,
                "reservation_details": extraction,
                "provider_contact": contact,
                "formatted_request": reservation_text,
                "message": self._generate_success_message(extraction, contact, context.get('language', 'es')),
                "metadata": {
                    "service_name": extraction.get('service_name'),
                    "num_people": extraction.get('num_people'),
                    "date": extraction.get('date_mentioned')
                }
            }

            # Intentar enviar email si está configurado
            if os.environ.get('SMTP_USER') and os.environ.get('SMTP_PASSWORD'):
                email_result = await self._send_email_to_provider(extraction, contact, context)
                response['email_sent'] = email_result.get('success', False)
                response['email_info'] = email_result

            return response

        except Exception as e:
            logger.error(f"Error en ReservationAgent: {e}", exc_info=True)
            return {
                "agent_name": "ReservationAgent",
                "success": False,
                "message": "Lo siento, hubo un error procesando tu reserva. Por favor intenta nuevamente.",
                "metadata": {"error": str(e)}
            }

    async def _extract_reservation_info(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extrae información de reserva usando Gemini

        Args:
            query: Mensaje del usuario
            context: Contexto de la conversación

        Returns:
            Dict con información extraída
        """
        try:
            # Prompt especializado para extracción de datos de reserva
            extraction_prompt = f"""Eres un asistente experto en extraer información de reservas turísticas.

Del siguiente mensaje del usuario, extrae TODA la información disponible sobre una reserva:

Mensaje del usuario: "{query}"

Información a extraer (marca como null si no está presente):
1. service_name: Nombre del tour, hotel o servicio mencionado
2. num_people: Número de personas (extraer número específico)
3. date_mentioned: Fecha mencionada (puede ser relativa como "próximo sábado", "15 de noviembre", "mañana")
4. time_mentioned: Hora mencionada si existe
5. special_requests: Solicitudes especiales o preferencias
6. user_name: Nombre del usuario si lo menciona
7. user_phone: Teléfono si lo menciona
8. user_email: Email si lo menciona

IMPORTANTE:
- Si la fecha es relativa (ej: "próximo sábado", "mañana"), menciona la expresión exacta
- Para números de personas, extrae el número exacto
- Si no encuentras un dato, ponlo como null
- Calcula tu nivel de confianza (0.0 a 1.0) en la extracción

Responde ÚNICAMENTE en formato JSON así:
{{
  "service_name": "nombre del servicio o null",
  "num_people": número o null,
  "date_mentioned": "fecha o null",
  "time_mentioned": "hora o null",
  "special_requests": "solicitudes o null",
  "user_name": "nombre o null",
  "user_phone": "teléfono o null",
  "user_email": "email o null",
  "confidence": 0.0 a 1.0,
  "missing_fields": ["lista", "de", "campos", "faltantes"]
}}"""

            # Generar respuesta con Gemini
            response = await self.gemini.generate_response(
                user_message=extraction_prompt,
                conversation_history=[],
                language=context.get('language', 'es'),
                knowledge_context=""
            )

            # Parsear JSON de la respuesta
            extraction = self._parse_json_from_text(response)

            if extraction:
                # Normalizar fecha si es relativa
                if extraction.get('date_mentioned'):
                    extraction['date_normalized'] = self._normalize_date(extraction['date_mentioned'])

                # Identificar campos faltantes
                required_fields = ['service_name', 'num_people', 'date_mentioned']
                missing = [f for f in required_fields if not extraction.get(f)]

                # Agregar campos opcionales si faltan datos del usuario
                if not extraction.get('user_name'):
                    missing.append('user_name')
                if not extraction.get('user_phone'):
                    missing.append('user_phone')

                extraction['missing_fields'] = missing

                return extraction

            return None

        except Exception as e:
            logger.error(f"Error extrayendo información de reserva: {e}", exc_info=True)
            return None

    def _parse_json_from_text(self, text: str) -> Optional[Dict]:
        """
        Extrae JSON de un texto que puede contener markdown o texto adicional

        Args:
            text: Texto que contiene JSON

        Returns:
            Dict parseado o None
        """
        try:
            # Intentar parsear directamente
            import json
            return json.loads(text)
        except:
            pass

        try:
            # Buscar JSON entre ```json y ```
            import json
            match = re.search(r'```json\s*(\{.*?\})\s*```', text, re.DOTALL)
            if match:
                return json.loads(match.group(1))

            # Buscar JSON entre { y }
            match = re.search(r'\{.*\}', text, re.DOTALL)
            if match:
                return json.loads(match.group(0))

        except Exception as e:
            logger.error(f"Error parseando JSON: {e}")

        return None

    def _normalize_date(self, date_text: str) -> str:
        """
        Normaliza una fecha en texto natural a formato YYYY-MM-DD

        Args:
            date_text: Fecha en texto natural

        Returns:
            Fecha en formato YYYY-MM-DD
        """
        try:
            date_lower = date_text.lower()
            today = datetime.now()

            # Casos específicos
            if 'hoy' in date_lower or 'today' in date_lower:
                return today.strftime('%Y-%m-%d')

            if 'mañana' in date_lower or 'tomorrow' in date_lower:
                return (today + timedelta(days=1)).strftime('%Y-%m-%d')

            if 'próximo sábado' in date_lower or 'next saturday' in date_lower:
                days_ahead = (5 - today.weekday()) % 7
                if days_ahead == 0:
                    days_ahead = 7
                return (today + timedelta(days=days_ahead)).strftime('%Y-%m-%d')

            if 'próximo domingo' in date_lower or 'next sunday' in date_lower:
                days_ahead = (6 - today.weekday()) % 7
                if days_ahead == 0:
                    days_ahead = 7
                return (today + timedelta(days=days_ahead)).strftime('%Y-%m-%d')

            # Intentar parsear fecha directa (DD/MM/YYYY, DD-MM-YYYY, etc)
            for fmt in ['%d/%m/%Y', '%d-%m-%Y', '%Y-%m-%d', '%d de %B', '%d %B']:
                try:
                    parsed = datetime.strptime(date_text, fmt)
                    # Si no tiene año, usar el año actual o próximo
                    if parsed.year == 1900:
                        parsed = parsed.replace(year=today.year)
                        if parsed < today:
                            parsed = parsed.replace(year=today.year + 1)
                    return parsed.strftime('%Y-%m-%d')
                except:
                    continue

            # Si no se puede parsear, devolver el texto original
            return date_text

        except Exception as e:
            logger.error(f"Error normalizando fecha: {e}")
            return date_text

    def _find_provider_contact(self, extraction: Dict[str, Any]) -> Optional[Dict]:
        """
        Busca el contacto del proveedor basado en el servicio

        Args:
            extraction: Datos extraídos de la reserva

        Returns:
            Dict con información de contacto o None
        """
        if not self.contacts:
            return None

        try:
            service_name = extraction.get('service_name', '')

            # Intentar buscar por nombre de tour
            contact = self.contacts['get_by_tour'](service_name)

            # Si no se encuentra, intentar búsqueda por nombre general
            if not contact:
                contact = self.contacts['search_by_name'](service_name)

            return contact

        except Exception as e:
            logger.error(f"Error buscando contacto: {e}")
            return None

    def _format_reservation_request(
        self,
        extraction: Dict[str, Any],
        contact: Dict[str, Any],
        context: Dict[str, Any]
    ) -> str:
        """
        Formatea la solicitud de reserva para enviar al proveedor

        Args:
            extraction: Datos de la reserva
            contact: Información de contacto del proveedor
            context: Contexto adicional

        Returns:
            Texto formateado
        """
        from reservation_models import format_reservation_for_whatsapp, ReservationRequest

        try:
            # Crear ReservationRequest
            reservation = ReservationRequest(
                user_id=context.get('user_id', 'unknown'),
                user_name=extraction.get('user_name', 'A confirmar'),
                user_phone=extraction.get('user_phone', 'A confirmar'),
                user_email=extraction.get('user_email'),
                service_type='tour',
                service_name=extraction.get('service_name', 'Servicio turístico'),
                service_provider=contact.get('nombre', 'Proveedor'),
                num_people=extraction.get('num_people', 1),
                reservation_date=extraction.get('date_normalized', extraction.get('date_mentioned', 'A confirmar')),
                reservation_time=extraction.get('time_mentioned'),
                special_requests=extraction.get('special_requests'),
                language=context.get('language', 'es')
            )

            return format_reservation_for_whatsapp(reservation)

        except Exception as e:
            logger.error(f"Error formateando reserva: {e}")
            return "Error generando solicitud de reserva"

    async def _send_email_to_provider(
        self,
        extraction: Dict[str, Any],
        contact: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Envía email al proveedor (si SMTP está configurado)

        Args:
            extraction: Datos de la reserva
            contact: Contacto del proveedor
            context: Contexto

        Returns:
            Dict con resultado del envío
        """
        try:
            from email_service import EmailService
            from reservation_models import ReservationRequest

            # Verificar que el contacto tenga email
            if not contact.get('email'):
                return {"success": False, "reason": "no_email"}

            # Crear servicio de email
            email_service = EmailService(provider="gmail")

            # Crear ReservationRequest
            reservation_data = {
                "user_name": extraction.get('user_name', 'A confirmar'),
                "user_phone": extraction.get('user_phone', 'A confirmar'),
                "user_email": extraction.get('user_email'),
                "service_name": extraction.get('service_name'),
                "reservation_date": extraction.get('date_normalized', extraction.get('date_mentioned')),
                "reservation_time": extraction.get('time_mentioned'),
                "num_people": extraction.get('num_people'),
                "language": context.get('language', 'es'),
                "special_requests": extraction.get('special_requests'),
                "created_at": datetime.now().isoformat()
            }

            # Enviar email
            result = email_service.send_reservation_email(
                to_email=contact['email'],
                reservation_data=reservation_data
            )

            return result

        except Exception as e:
            logger.error(f"Error enviando email: {e}")
            return {"success": False, "error": str(e)}

    def _generate_missing_fields_prompt(self, missing_fields: list, language: str = 'es') -> str:
        """Genera prompt para solicitar campos faltantes"""
        if language == 'es':
            field_names = {
                'service_name': 'qué tour o servicio deseas reservar',
                'num_people': 'para cuántas personas',
                'date_mentioned': 'para qué fecha',
                'user_name': 'tu nombre completo',
                'user_phone': 'tu número de teléfono'
            }
            missing_text = ', '.join([field_names.get(f, f) for f in missing_fields])
            return f"Para completar tu reserva, necesito saber {missing_text}. ¿Podrías proporcionarme esa información?"
        else:
            field_names = {
                'service_name': 'which tour or service you want to book',
                'num_people': 'for how many people',
                'date_mentioned': 'for what date',
                'user_name': 'your full name',
                'user_phone': 'your phone number'
            }
            missing_text = ', '.join([field_names.get(f, f) for f in missing_fields])
            return f"To complete your reservation, I need to know {missing_text}. Could you provide that information?"

    def _generate_success_message(
        self,
        extraction: Dict[str, Any],
        contact: Dict[str, Any],
        language: str = 'es'
    ) -> str:
        """Genera mensaje de éxito con instrucciones de contacto"""
        service_name = extraction.get('service_name', 'el servicio')
        num_people = extraction.get('num_people', '')
        date = extraction.get('date_normalized', extraction.get('date_mentioned', ''))

        # Obtener método de contacto principal
        if self.contacts:
            primary_contact = self.contacts['get_primary_contact'](contact)
        else:
            primary_contact = {'type': 'unknown'}

        if language == 'es':
            msg = f"¡Perfecto! He preparado tu solicitud de reserva para **{service_name}**"

            if num_people:
                msg += f" para {num_people} persona{'s' if num_people > 1 else ''}"
            if date:
                msg += f" el {date}"

            msg += ".\n\n"

            # Instrucciones según método de contacto
            if primary_contact['type'] == 'whatsapp':
                msg += f"📱 **Contacta por WhatsApp:**\n"
                msg += f"Puedes enviar tu solicitud directamente aquí:\n"
                msg += f"{primary_contact['link']}\n\n"
            elif primary_contact['type'] == 'email':
                msg += f"📧 **Contacta por Email:**\n"
                msg += f"Envía tu solicitud a: {primary_contact['value']}\n\n"
            elif primary_contact['type'] == 'phone':
                msg += f"📞 **Contacta por Teléfono:**\n"
                msg += f"Llama a: {primary_contact['value']}\n\n"

            msg += f"**Información de contacto:**\n"
            msg += self.contacts['format_contact'](contact) if self.contacts else ""

            return msg
        else:
            msg = f"Perfect! I've prepared your reservation request for **{service_name}**"

            if num_people:
                msg += f" for {num_people} person{'s' if num_people > 1 else ''}"
            if date:
                msg += f" on {date}"

            msg += ".\n\n"

            if primary_contact['type'] == 'whatsapp':
                msg += f"📱 **Contact via WhatsApp:**\n"
                msg += f"You can send your request directly here:\n"
                msg += f"{primary_contact['link']}\n\n"
            elif primary_contact['type'] == 'email':
                msg += f"📧 **Contact via Email:**\n"
                msg += f"Send your request to: {primary_contact['value']}\n\n"

            msg += f"**Contact Information:**\n"
            msg += self.contacts['format_contact'](contact) if self.contacts else ""

            return msg

    def _generate_no_provider_message(self, extraction: Dict[str, Any], language: str = 'es') -> str:
        """Mensaje cuando no se encuentra el proveedor"""
        service = extraction.get('service_name', 'ese servicio')

        if language == 'es':
            return f"Lo siento, no tengo información de contacto para '{service}'. ¿Podrías especificar otro tour o servicio turístico de Cali?"
        else:
            return f"Sorry, I don't have contact information for '{service}'. Could you specify another tour or tourist service in Cali?"

    def _get_help_message(self, language: str = 'es') -> str:
        """Mensaje de ayuda para reservas"""
        if language == 'es':
            return """Para hacer una reserva, por favor dime:

1. ¿Qué tour o servicio deseas reservar?
2. ¿Para cuántas personas?
3. ¿Para qué fecha?
4. Tu nombre y teléfono de contacto

Ejemplo: "Quiero reservar el Narcos Tour para 2 personas el próximo sábado. Soy Juan Pérez, mi teléfono es +573001234567" """
        else:
            return """To make a reservation, please tell me:

1. Which tour or service do you want to book?
2. For how many people?
3. For what date?
4. Your name and contact phone

Example: "I want to book the Narcos Tour for 2 people next Saturday. I'm Juan Pérez, my phone is +573001234567" """


# ============================================================================
# FUNCIÓN DE PRUEBA
# ============================================================================

async def main():
    """Función de prueba"""
    print("🎫 ReservationAgent - Prueba\n")

    agent = ReservationAgent()

    # Caso de prueba 1
    query1 = "Quiero reservar el Narcos Tour para 2 personas el próximo sábado"
    context1 = {
        'user_id': '12345',
        'language': 'es'
    }

    print(f"Query 1: {query1}")
    result1 = await agent.execute(query1, context1)
    print(f"Resultado: {result1.get('message', 'Error')}\n")

    # Caso de prueba 2
    query2 = "Street Food Tour para 3 personas mañana, soy María y mi teléfono es +573201234567"
    context2 = {
        'user_id': '67890',
        'language': 'es'
    }

    print(f"Query 2: {query2}")
    result2 = await agent.execute(query2, context2)
    print(f"Resultado: {result2.get('message', 'Error')}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
