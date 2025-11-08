"""
Servicio de envío de emails para reservas
Soporta Gmail SMTP y SendGrid
"""

import os
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional, Dict
from datetime import datetime

logger = logging.getLogger(__name__)


class EmailService:
    """Servicio para enviar emails de reservas"""

    def __init__(self, provider: str = "gmail"):
        """
        Inicializa el servicio de email

        Args:
            provider: "gmail" o "sendgrid"
        """
        self.provider = provider

        # Configuración desde variables de entorno
        self.from_email = os.environ.get('EMAIL_FROM', 'anamile.cali@gmail.com')
        self.from_name = os.environ.get('EMAIL_FROM_NAME', 'AnaMilé - Bot Turístico Cali')

        if provider == "gmail":
            self.smtp_host = os.environ.get('SMTP_HOST', 'smtp.gmail.com')
            self.smtp_port = int(os.environ.get('SMTP_PORT', '587'))
            self.smtp_user = os.environ.get('SMTP_USER')
            self.smtp_password = os.environ.get('SMTP_PASSWORD')
        elif provider == "sendgrid":
            self.sendgrid_api_key = os.environ.get('SENDGRID_API_KEY')

        logger.info(f"EmailService inicializado con provider: {provider}")

    def _send_via_gmail(
        self,
        to_email: str,
        subject: str,
        html_body: str,
        text_body: Optional[str] = None
    ) -> bool:
        """
        Envía email vía Gmail SMTP

        Args:
            to_email: Email destinatario
            subject: Asunto del email
            html_body: Cuerpo HTML
            text_body: Cuerpo de texto plano (opcional)

        Returns:
            True si se envió exitosamente
        """
        try:
            # Verificar credenciales
            if not self.smtp_user or not self.smtp_password:
                logger.error("SMTP_USER o SMTP_PASSWORD no configurados")
                return False

            # Crear mensaje
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = to_email

            # Agregar partes del mensaje
            if text_body:
                part1 = MIMEText(text_body, 'plain', 'utf-8')
                msg.attach(part1)

            part2 = MIMEText(html_body, 'html', 'utf-8')
            msg.attach(part2)

            # Conectar y enviar
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)

            logger.info(f"Email enviado exitosamente a {to_email}")
            return True

        except Exception as e:
            logger.error(f"Error enviando email vía Gmail: {e}", exc_info=True)
            return False

    def _send_via_sendgrid(
        self,
        to_email: str,
        subject: str,
        html_body: str,
        text_body: Optional[str] = None
    ) -> bool:
        """
        Envía email vía SendGrid API

        Args:
            to_email: Email destinatario
            subject: Asunto del email
            html_body: Cuerpo HTML
            text_body: Cuerpo de texto plano (opcional)

        Returns:
            True si se envió exitosamente
        """
        try:
            # Nota: Requiere instalar sendgrid en requirements.txt
            # from sendgrid import SendGridAPIClient
            # from sendgrid.helpers.mail import Mail

            if not self.sendgrid_api_key:
                logger.error("SENDGRID_API_KEY no configurado")
                return False

            # TODO: Implementar cuando se agregue sendgrid a requirements.txt
            logger.warning("SendGrid no implementado aún")
            return False

        except Exception as e:
            logger.error(f"Error enviando email vía SendGrid: {e}", exc_info=True)
            return False

    def send_reservation_email(
        self,
        to_email: str,
        reservation_data: Dict,
        template: str = "default"
    ) -> Dict[str, any]:
        """
        Envía email de reserva al proveedor

        Args:
            to_email: Email del proveedor
            reservation_data: Datos de la reserva
            template: Tipo de template a usar

        Returns:
            Dict con resultado del envío
        """
        try:
            # Generar asunto y cuerpo
            subject = self._generate_subject(reservation_data)
            html_body = self._generate_html_body(reservation_data, template)
            text_body = self._generate_text_body(reservation_data)

            # Enviar según proveedor
            if self.provider == "gmail":
                success = self._send_via_gmail(to_email, subject, html_body, text_body)
            elif self.provider == "sendgrid":
                success = self._send_via_sendgrid(to_email, subject, html_body, text_body)
            else:
                logger.error(f"Provider desconocido: {self.provider}")
                success = False

            return {
                "success": success,
                "to_email": to_email,
                "subject": subject,
                "sent_at": datetime.now().isoformat() if success else None,
                "provider": self.provider
            }

        except Exception as e:
            logger.error(f"Error en send_reservation_email: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "to_email": to_email
            }

    def _generate_subject(self, reservation_data: Dict) -> str:
        """Genera asunto del email"""
        service_name = reservation_data.get('service_name', 'Servicio')
        date = reservation_data.get('reservation_date', 'Fecha no especificada')
        return f"Nueva Reserva: {service_name} - {date}"

    def _generate_text_body(self, reservation_data: Dict) -> str:
        """Genera cuerpo de texto plano"""
        text = f"""
NUEVA SOLICITUD DE RESERVA

=== Información del Cliente ===
Nombre: {reservation_data.get('user_name', 'N/A')}
Teléfono: {reservation_data.get('user_phone', 'N/A')}
Email: {reservation_data.get('user_email', 'N/A')}

=== Detalles de la Reserva ===
Servicio: {reservation_data.get('service_name', 'N/A')}
Fecha: {reservation_data.get('reservation_date', 'N/A')}
Hora: {reservation_data.get('reservation_time', 'No especificada')}
Número de personas: {reservation_data.get('num_people', 'N/A')}
Idioma preferido: {reservation_data.get('language', 'es').upper()}

{'=== Solicitudes Especiales ===' + chr(10) + reservation_data.get('special_requests') if reservation_data.get('special_requests') else ''}

---
Solicitud generada automáticamente por AnaMilé Bot de Turismo Cali
Fecha de solicitud: {reservation_data.get('created_at', datetime.now().isoformat())}
        """.strip()

        return text

    def _generate_html_body(self, reservation_data: Dict, template: str = "default") -> str:
        """Genera cuerpo HTML del email"""

        # Template moderno y profesional
        html = f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Nueva Reserva</title>
</head>
<body style="margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f4f4;">
    <div style="max-width: 600px; margin: 20px auto; background-color: #ffffff; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); overflow: hidden;">

        <!-- Header -->
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px 20px; text-align: center;">
            <h1 style="color: #ffffff; margin: 0; font-size: 28px; font-weight: 300;">
                🎫 Nueva Solicitud de Reserva
            </h1>
            <p style="color: #ffffff; margin: 10px 0 0 0; opacity: 0.9; font-size: 14px;">
                Recibida el {datetime.now().strftime('%d/%m/%Y a las %H:%M')}
            </p>
        </div>

        <!-- Content -->
        <div style="padding: 30px 20px;">

            <!-- Cliente -->
            <div style="margin-bottom: 30px;">
                <h2 style="color: #333; font-size: 18px; margin-bottom: 15px; border-bottom: 2px solid #667eea; padding-bottom: 8px;">
                    👤 Información del Cliente
                </h2>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr>
                        <td style="padding: 8px 0; color: #666; font-weight: 600; width: 140px;">Nombre:</td>
                        <td style="padding: 8px 0; color: #333;">{reservation_data.get('user_name', 'N/A')}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0; color: #666; font-weight: 600;">Teléfono:</td>
                        <td style="padding: 8px 0; color: #333;">
                            <a href="tel:{reservation_data.get('user_phone', '')}" style="color: #667eea; text-decoration: none;">
                                {reservation_data.get('user_phone', 'N/A')}
                            </a>
                        </td>
                    </tr>
                    {f'''<tr>
                        <td style="padding: 8px 0; color: #666; font-weight: 600;">Email:</td>
                        <td style="padding: 8px 0; color: #333;">
                            <a href="mailto:{reservation_data.get('user_email')}" style="color: #667eea; text-decoration: none;">
                                {reservation_data.get('user_email')}
                            </a>
                        </td>
                    </tr>''' if reservation_data.get('user_email') else ''}
                </table>
            </div>

            <!-- Detalles de la Reserva -->
            <div style="margin-bottom: 30px;">
                <h2 style="color: #333; font-size: 18px; margin-bottom: 15px; border-bottom: 2px solid #667eea; padding-bottom: 8px;">
                    📋 Detalles de la Reserva
                </h2>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr>
                        <td style="padding: 8px 0; color: #666; font-weight: 600; width: 140px;">Servicio:</td>
                        <td style="padding: 8px 0; color: #333; font-weight: 600; font-size: 16px;">
                            {reservation_data.get('service_name', 'N/A')}
                        </td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0; color: #666; font-weight: 600;">Fecha:</td>
                        <td style="padding: 8px 0; color: #333;">{reservation_data.get('reservation_date', 'N/A')}</td>
                    </tr>
                    {f'''<tr>
                        <td style="padding: 8px 0; color: #666; font-weight: 600;">Hora:</td>
                        <td style="padding: 8px 0; color: #333;">{reservation_data.get('reservation_time')}</td>
                    </tr>''' if reservation_data.get('reservation_time') else ''}
                    <tr>
                        <td style="padding: 8px 0; color: #666; font-weight: 600;">Personas:</td>
                        <td style="padding: 8px 0; color: #333;">{reservation_data.get('num_people', 'N/A')}</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px 0; color: #666; font-weight: 600;">Idioma:</td>
                        <td style="padding: 8px 0; color: #333;">{reservation_data.get('language', 'es').upper()}</td>
                    </tr>
                </table>
            </div>

            <!-- Solicitudes Especiales -->
            {f'''<div style="margin-bottom: 30px; background-color: #f8f9ff; padding: 15px; border-radius: 8px; border-left: 4px solid #667eea;">
                <h2 style="color: #333; font-size: 18px; margin-top: 0; margin-bottom: 10px;">
                    💬 Solicitudes Especiales
                </h2>
                <p style="color: #555; margin: 0; line-height: 1.6;">
                    {reservation_data.get('special_requests')}
                </p>
            </div>''' if reservation_data.get('special_requests') else ''}

            <!-- CTA -->
            <div style="text-align: center; margin-top: 30px;">
                <a href="tel:{reservation_data.get('user_phone', '')}"
                   style="display: inline-block; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: #ffffff; text-decoration: none; padding: 14px 30px; border-radius: 25px; font-weight: 600; font-size: 16px;">
                    📞 Contactar Cliente
                </a>
            </div>

        </div>

        <!-- Footer -->
        <div style="background-color: #f8f9fa; padding: 20px; text-align: center; border-top: 1px solid #e9ecef;">
            <p style="color: #6c757d; margin: 0; font-size: 12px; line-height: 1.6;">
                Solicitud generada automáticamente por <strong>AnaMilé Bot</strong><br>
                Bot Turístico Inteligente de Cali<br>
                <a href="https://www.visitcali.travel" style="color: #667eea; text-decoration: none;">visitcali.travel</a>
            </p>
        </div>

    </div>
</body>
</html>
        """

        return html

    def send_test_email(self, to_email: str) -> Dict:
        """
        Envía un email de prueba

        Args:
            to_email: Email de prueba

        Returns:
            Dict con resultado
        """
        test_data = {
            "user_name": "Juan Pérez (PRUEBA)",
            "user_phone": "+573001234567",
            "user_email": "test@example.com",
            "service_name": "Narcos Tour: Cali Cartel",
            "reservation_date": "2025-11-15",
            "reservation_time": "15:00",
            "num_people": 2,
            "language": "es",
            "special_requests": "Queremos tour en inglés y fotos incluidas",
            "created_at": datetime.now().isoformat()
        }

        return self.send_reservation_email(to_email, test_data)


# ============================================================================
# FUNCIÓN DE PRUEBA
# ============================================================================

def main():
    """Función de prueba"""
    print("📧 Email Service - Prueba\n")

    # Crear servicio
    service = EmailService(provider="gmail")

    print(f"Provider: {service.provider}")
    print(f"From: {service.from_name} <{service.from_email}>")
    print(f"SMTP configurado: {bool(service.smtp_user and service.smtp_password)}\n")

    # Datos de prueba
    reservation_data = {
        "user_name": "María González",
        "user_phone": "+573201234567",
        "user_email": "maria@example.com",
        "service_name": "Street Food Tour",
        "reservation_date": "2025-11-10",
        "reservation_time": "10:00",
        "num_people": 3,
        "language": "es",
        "special_requests": "Somos vegetarianos, por favor considerar opciones sin carne",
        "created_at": datetime.now().isoformat()
    }

    print("Generando preview del email...")
    html = service._generate_html_body(reservation_data)
    print(f"HTML generado: {len(html)} caracteres")

    print("\nTexto plano:")
    print(service._generate_text_body(reservation_data))

    print("\n✅ EmailService listo para usar")
    print("💡 Configura SMTP_USER y SMTP_PASSWORD en .env para enviar emails reales")


if __name__ == "__main__":
    main()
