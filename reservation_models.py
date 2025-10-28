"""
Modelos de datos para el sistema de reservas
"""

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, validator
import json


class ReservationRequest(BaseModel):
    """Modelo de solicitud de reserva"""

    # Información del usuario
    user_id: str = Field(..., description="ID del usuario de Telegram")
    user_name: str = Field(..., description="Nombre completo del usuario")
    user_phone: str = Field(..., description="Teléfono del usuario")
    user_email: Optional[str] = Field(None, description="Email del usuario (opcional)")

    # Información de la reserva
    service_type: str = Field(..., description="Tipo de servicio: tour, hotel, otro")
    service_name: str = Field(..., description="Nombre del tour/hotel/servicio")
    service_provider: str = Field(..., description="Proveedor del servicio")

    # Detalles de la reserva
    num_people: int = Field(..., ge=1, description="Número de personas")
    reservation_date: str = Field(..., description="Fecha de la reserva (YYYY-MM-DD)")
    reservation_time: Optional[str] = Field(None, description="Hora de la reserva (HH:MM)")

    # Información adicional
    special_requests: Optional[str] = Field(None, description="Solicitudes especiales")
    language: str = Field(default="es", description="Idioma de preferencia")

    # Metadata
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    status: str = Field(default="pending", description="Estado: pending, sent, confirmed, cancelled")

    @validator('reservation_date')
    def validate_date(cls, v):
        """Valida que la fecha sea válida"""
        try:
            datetime.fromisoformat(v)
            return v
        except ValueError:
            raise ValueError("Fecha debe estar en formato YYYY-MM-DD")

    @validator('num_people')
    def validate_num_people(cls, v):
        """Valida que el número de personas sea positivo"""
        if v < 1:
            raise ValueError("Número de personas debe ser al menos 1")
        if v > 50:
            raise ValueError("Número de personas no puede exceder 50")
        return v

    def to_dict(self) -> dict:
        """Convierte el modelo a diccionario"""
        return self.model_dump()

    def to_json(self) -> str:
        """Convierte el modelo a JSON"""
        return self.model_dump_json(indent=2)


class ReservationResponse(BaseModel):
    """Modelo de respuesta de reserva"""

    success: bool = Field(..., description="Si la reserva fue exitosa")
    reservation_id: Optional[str] = Field(None, description="ID único de la reserva")
    message: str = Field(..., description="Mensaje descriptivo")
    contact_info: Optional[dict] = Field(None, description="Información de contacto del proveedor")
    whatsapp_link: Optional[str] = Field(None, description="Link directo a WhatsApp")
    email_sent: bool = Field(default=False, description="Si se envió email automático")

    def to_dict(self) -> dict:
        """Convierte el modelo a diccionario"""
        return self.model_dump()


class ReservationExtraction(BaseModel):
    """Modelo para extracción de datos de reserva desde texto conversacional"""

    # Datos extraídos
    service_name: Optional[str] = Field(None, description="Nombre del servicio mencionado")
    num_people: Optional[int] = Field(None, description="Número de personas")
    date_mentioned: Optional[str] = Field(None, description="Fecha mencionada en texto natural")
    time_mentioned: Optional[str] = Field(None, description="Hora mencionada")
    special_requests: Optional[str] = Field(None, description="Solicitudes especiales")

    # Datos faltantes
    missing_fields: List[str] = Field(default_factory=list, description="Campos que faltan por recopilar")

    # Confianza de la extracción
    confidence: float = Field(default=0.0, ge=0.0, le=1.0, description="Nivel de confianza en la extracción")

    def is_complete(self) -> bool:
        """Verifica si la extracción está completa"""
        required_fields = ["service_name", "num_people", "date_mentioned"]
        return all(getattr(self, field) is not None for field in required_fields)

    def get_missing_fields_text(self, language: str = "es") -> str:
        """
        Genera texto describiendo los campos faltantes

        Args:
            language: Idioma para el texto (es/en)

        Returns:
            String con campos faltantes
        """
        if not self.missing_fields:
            return ""

        if language == "es":
            field_names = {
                "service_name": "el tour o servicio que deseas reservar",
                "num_people": "el número de personas",
                "date_mentioned": "la fecha de la reserva",
                "user_name": "tu nombre completo",
                "user_phone": "tu número de teléfono"
            }
            missing = [field_names.get(f, f) for f in self.missing_fields]
            return "Necesito saber: " + ", ".join(missing)
        else:
            field_names = {
                "service_name": "the tour or service you want to book",
                "num_people": "the number of people",
                "date_mentioned": "the reservation date",
                "user_name": "your full name",
                "user_phone": "your phone number"
            }
            missing = [field_names.get(f, f) for f in self.missing_fields]
            return "I need to know: " + ", ".join(missing)


class ReservationHistory(BaseModel):
    """Modelo para historial de reservas de un usuario"""

    user_id: str
    reservations: List[ReservationRequest] = Field(default_factory=list)
    total_reservations: int = Field(default=0)
    last_reservation: Optional[str] = Field(None, description="Timestamp de última reserva")

    def add_reservation(self, reservation: ReservationRequest):
        """Agrega una reserva al historial"""
        self.reservations.append(reservation)
        self.total_reservations = len(self.reservations)
        self.last_reservation = datetime.now().isoformat()

    def get_pending_reservations(self) -> List[ReservationRequest]:
        """Obtiene reservas pendientes"""
        return [r for r in self.reservations if r.status == "pending"]

    def to_dict(self) -> dict:
        """Convierte el modelo a diccionario"""
        return self.model_dump()


# ============================================================================
# FUNCIONES DE UTILIDAD
# ============================================================================

def create_reservation_from_extraction(
    extraction: ReservationExtraction,
    user_id: str,
    user_name: str,
    user_phone: str,
    service_provider: str,
    language: str = "es"
) -> ReservationRequest:
    """
    Crea una ReservationRequest desde una ReservationExtraction

    Args:
        extraction: Datos extraídos de la conversación
        user_id: ID del usuario
        user_name: Nombre del usuario
        user_phone: Teléfono del usuario
        service_provider: Proveedor del servicio
        language: Idioma

    Returns:
        ReservationRequest completa
    """
    # Determinar tipo de servicio
    service_type = "tour"  # Por defecto, puede ser detectado con lógica adicional

    # Normalizar fecha (convertir texto natural a YYYY-MM-DD)
    reservation_date = extraction.date_mentioned or datetime.now().strftime("%Y-%m-%d")

    return ReservationRequest(
        user_id=user_id,
        user_name=user_name,
        user_phone=user_phone,
        service_type=service_type,
        service_name=extraction.service_name or "Servicio no especificado",
        service_provider=service_provider,
        num_people=extraction.num_people or 1,
        reservation_date=reservation_date,
        reservation_time=extraction.time_mentioned,
        special_requests=extraction.special_requests,
        language=language
    )


def format_reservation_for_email(reservation: ReservationRequest) -> str:
    """
    Formatea una reserva para enviar por email

    Args:
        reservation: ReservationRequest

    Returns:
        String HTML formateado
    """
    html = f"""
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <h2 style="color: #2c3e50;">Nueva Solicitud de Reserva</h2>

        <h3>Información del Cliente:</h3>
        <ul>
            <li><strong>Nombre:</strong> {reservation.user_name}</li>
            <li><strong>Teléfono:</strong> {reservation.user_phone}</li>
            {f'<li><strong>Email:</strong> {reservation.user_email}</li>' if reservation.user_email else ''}
        </ul>

        <h3>Detalles de la Reserva:</h3>
        <ul>
            <li><strong>Servicio:</strong> {reservation.service_name}</li>
            <li><strong>Fecha:</strong> {reservation.reservation_date}</li>
            {f'<li><strong>Hora:</strong> {reservation.reservation_time}</li>' if reservation.reservation_time else ''}
            <li><strong>Número de personas:</strong> {reservation.num_people}</li>
            <li><strong>Idioma preferido:</strong> {reservation.language.upper()}</li>
        </ul>

        {f'<h3>Solicitudes Especiales:</h3><p>{reservation.special_requests}</p>' if reservation.special_requests else ''}

        <hr style="margin: 20px 0;">
        <p style="color: #7f8c8d; font-size: 12px;">
            Solicitud generada automáticamente por AnaMilé Bot de Turismo Cali<br>
            Fecha de solicitud: {reservation.created_at}
        </p>
    </body>
    </html>
    """
    return html


def format_reservation_for_whatsapp(reservation: ReservationRequest) -> str:
    """
    Formatea una reserva para enviar por WhatsApp

    Args:
        reservation: ReservationRequest

    Returns:
        String formateado para WhatsApp
    """
    text = f"""
🎫 *Nueva Solicitud de Reserva*

👤 *Cliente:*
• Nombre: {reservation.user_name}
• Teléfono: {reservation.user_phone}
{f'• Email: {reservation.user_email}' if reservation.user_email else ''}

📋 *Detalles:*
• Servicio: {reservation.service_name}
• Fecha: {reservation.reservation_date}
{f'• Hora: {reservation.reservation_time}' if reservation.reservation_time else ''}
• Personas: {reservation.num_people}
• Idioma: {reservation.language.upper()}

{f'💬 *Solicitudes especiales:* {reservation.special_requests}' if reservation.special_requests else ''}

---
_Solicitud vía AnaMilé Bot - {reservation.created_at}_
    """.strip()

    return text


# ============================================================================
# FUNCIÓN DE PRUEBA
# ============================================================================

def main():
    """Función de prueba"""
    print("🎫 Modelos de Reservas - Prueba\n")

    # Crear extracción de ejemplo
    extraction = ReservationExtraction(
        service_name="Narcos Tour",
        num_people=2,
        date_mentioned="próximo sábado",
        special_requests="Queremos tour en inglés",
        confidence=0.85
    )

    print("1. Extracción de datos:")
    print(extraction.model_dump_json(indent=2))
    print(f"\n¿Completa? {extraction.is_complete()}")

    # Crear reserva completa
    reservation = ReservationRequest(
        user_id="12345",
        user_name="Juan Pérez",
        user_phone="+573001234567",
        user_email="juan@example.com",
        service_type="tour",
        service_name="Narcos Tour: Cali Cartel",
        service_provider="Lighthouse Tours",
        num_people=2,
        reservation_date="2025-11-02",
        reservation_time="15:00",
        special_requests="Tour en inglés por favor",
        language="es"
    )

    print("\n2. Reserva completa:")
    print(reservation.to_json())

    print("\n3. Formato para WhatsApp:")
    print(format_reservation_for_whatsapp(reservation))

    print("\n4. Formato para Email (HTML):")
    print(format_reservation_for_email(reservation)[:200] + "...")


if __name__ == "__main__":
    main()
