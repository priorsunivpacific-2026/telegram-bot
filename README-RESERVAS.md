# 🎫 Sistema de Reservas - AnaMilé Bot

Sistema automatizado de gestión de reservas para tours y servicios turísticos en Cali, integrado con el bot de Telegram.

---

## 📋 Tabla de Contenidos

1. [Características](#características)
2. [Arquitectura](#arquitectura)
3. [Componentes](#componentes)
4. [Flujo de Reserva](#flujo-de-reserva)
5. [Configuración](#configuración)
6. [Uso](#uso)
7. [Ejemplos](#ejemplos)
8. [Troubleshooting](#troubleshooting)

---

## ✨ Características

- ✅ **Extracción Inteligente**: Usa Gemini AI para extraer datos de reserva del lenguaje natural
- ✅ **Multi-turno**: Pide información faltante al usuario en múltiples mensajes
- ✅ **Base de Contactos**: Conecta automáticamente con proveedores de tours/hoteles
- ✅ **Notificación por Email**: Envía solicitudes de reserva a proveedores vía SMTP
- ✅ **WhatsApp Integration**: Genera links directos a WhatsApp de proveedores
- ✅ **Multiidioma**: Soporta español e inglés
- ✅ **Normalización de Fechas**: Interpreta fechas relativas ("próximo sábado", "mañana")

---

## 🏗️ Arquitectura

```
Usuario (Telegram)
       ↓
Webhook (/webhook en agent_backend.py)
       ↓
MultiAgentSystem
       ↓
Coordinator detecta intent="reserva"
       ↓
ReservationAgent
       ↓
    ┌─────────────────────┐
    │  1. Extrae info     │ → Usa Gemini para parsear
    │  2. Busca proveedor │ → contacts_database.py
    │  3. Formatea texto  │ → reservation_models.py
    │  4. Envía email     │ → email_service.py (opcional)
    │  5. Responde user   │ → Con info de contacto
    └─────────────────────┘
       ↓
Usuario recibe:
  - Confirmación de reserva
  - Datos del proveedor
  - Link directo WhatsApp/Email
```

---

## 🧩 Componentes

### 1. **ReservationAgent** (`reservation_agent.py`)

Agente especializado en manejo de reservas.

**Funciones principales:**
- `execute()`: Punto de entrada principal
- `_extract_reservation_info()`: Extrae datos con Gemini
- `_find_provider_contact()`: Busca contacto del proveedor
- `_format_reservation_request()`: Genera texto formateado
- `_send_email_to_provider()`: Envía email (si SMTP configurado)

### 2. **Base de Contactos** (`contacts_database.py`)

Base de datos de proveedores turísticos.

**Estructura:**
```python
TOUR_OPERATORS = {
    "lighthouse_tours": {
        "nombre": "Lighthouse Tours Cali",
        "email": "lighthousetours.co@gmail.com",
        "telefono": "+573147356197",
        "whatsapp": "+573147356197",
        "whatsapp_link": "https://wa.link/eus4l4",
        "website": "https://lighthousetours.co",
        "tours_disponibles": [...]
    }
}
```

**Funciones:**
- `search_contact_by_name()`: Busca por nombre del proveedor
- `get_contact_by_tour()`: Busca por nombre del tour
- `get_primary_contact_method()`: Obtiene mejor método de contacto
- `format_contact_info()`: Formatea info para mostrar

### 3. **Modelos de Datos** (`reservation_models.py`)

Definiciones de datos con Pydantic.

**Modelos principales:**
- `ReservationRequest`: Solicitud completa de reserva
- `ReservationExtraction`: Datos extraídos de conversación
- `ReservationResponse`: Respuesta al usuario
- `ReservationHistory`: Historial por usuario

**Funciones útiles:**
- `format_reservation_for_whatsapp()`: Texto para WhatsApp
- `format_reservation_for_email()`: HTML para email
- `create_reservation_from_extraction()`: Crea request completo

### 4. **Email Service** (`email_service.py`)

Servicio de envío de emails.

**Configuración:**
```python
EmailService(provider="gmail")  # o "sendgrid"
```

**Métodos:**
- `send_reservation_email()`: Envía email al proveedor
- `send_test_email()`: Email de prueba
- `_send_via_gmail()`: Implementación Gmail SMTP
- `_send_via_sendgrid()`: Implementación SendGrid (TODO)

---

## 🔄 Flujo de Reserva

### Escenario 1: Reserva Completa en un Mensaje

```
Usuario: "Quiero reservar el Narcos Tour para 2 personas el próximo sábado.
          Soy Juan Pérez, mi teléfono es +573001234567"

Bot: ¡Perfecto! He preparado tu solicitud de reserva para Narcos Tour: Cali Cartel
     para 2 personas el 2025-11-02.

     📱 Contacta por WhatsApp:
     https://wa.link/eus4l4

     **Lighthouse Tours Cali**
     📧 Email: lighthousetours.co@gmail.com
     📞 Teléfono: +573147356197
     💬 WhatsApp: +573147356197
     🌐 Website: https://lighthousetours.co
     🕐 Horario: Soporte online 24/7
```

### Escenario 2: Conversación Multi-turno

```
Usuario: "Quiero reservar un tour"

Bot: Para completar tu reserva, necesito saber qué tour o servicio deseas reservar,
     para cuántas personas, para qué fecha, tu nombre completo, tu número de teléfono.
     ¿Podrías proporcionarme esa información?

Usuario: "Street Food Tour para 3 personas mañana"

Bot: Perfecto, ¿cuál es tu nombre y teléfono de contacto?

Usuario: "María González, +573201234567"

Bot: ¡Excelente! He preparado tu solicitud de reserva...
     [información de contacto del proveedor]
```

### Escenario 3: Proveedor No Encontrado

```
Usuario: "Quiero reservar el Tour de Ballenas para 4 personas"

Bot: Lo siento, no tengo información de contacto para 'Tour de Ballenas'.
     ¿Podrías especificar otro tour o servicio turístico de Cali?
```

---

## ⚙️ Configuración

### 1. Variables de Entorno

Edita `.env.production`:

```bash
# ============================================================================
# EMAIL SERVICE (para reservas)
# ============================================================================

# Gmail SMTP (recomendado para empezar)
SMTP_USER=tu_email@gmail.com
SMTP_PASSWORD=tu_app_password_aqui
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587

# Email "From" para reservas
EMAIL_FROM=anamile.cali@gmail.com
EMAIL_FROM_NAME=AnaMilé - Bot Turístico Cali
```

### 2. Generar App Password de Gmail

1. Ve a [https://myaccount.google.com/security](https://myaccount.google.com/security)
2. Habilita "Verificación en 2 pasos"
3. Ve a "Contraseñas de aplicaciones"
4. Genera una nueva contraseña para "Correo"
5. Usa esa contraseña en `SMTP_PASSWORD`

**⚠️ IMPORTANTE:** NO uses tu contraseña regular de Gmail.

### 3. Agregar Proveedores

Edita `contacts_database.py` para agregar más tour operadores u hoteles:

```python
TOUR_OPERATORS = {
    "mi_operador": {
        "nombre": "Mi Tour Operador",
        "email": "contacto@mitour.com",
        "telefono": "+573001234567",
        "whatsapp": "+573001234567",
        "website": "https://mitour.com",
        "tours_disponibles": [
            "Tour 1",
            "Tour 2"
        ]
    }
}
```

---

## 🚀 Uso

### Desde Telegram

Simplemente habla con el bot de forma natural:

```
"Reservar Narcos Tour para 2 personas el sábado"
"Quiero booking para Street Food Tour mañana"
"Agendar Comuna 20 Tour para 4 personas el 15 de noviembre"
```

### Desde API REST

```bash
# Endpoint /chat
curl -X POST https://tu-backend.run.app/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Reservar Narcos Tour para 2 personas el sábado",
    "user_id": "12345",
    "language": "es"
  }'
```

### Programáticamente

```python
from reservation_agent import ReservationAgent

agent = ReservationAgent()

result = await agent.execute(
    query="Quiero reservar el Narcos Tour para 2 personas",
    context={
        'user_id': '12345',
        'language': 'es'
    }
)

print(result['message'])
```

---

## 📝 Ejemplos

### Ejemplo 1: Reserva Completa con Email

```python
# Con SMTP configurado
os.environ['SMTP_USER'] = 'anamile@gmail.com'
os.environ['SMTP_PASSWORD'] = 'app_password_aqui'

query = """
Quiero reservar el Narcos Tour para 2 personas el próximo sábado.
Soy Juan Pérez, mi teléfono es +573001234567, email juan@example.com.
Queremos el tour en inglés por favor.
"""

result = await agent.execute(query, {'user_id': '12345', 'language': 'es'})

# Si email_sent es True, el proveedor recibió el email automáticamente
if result.get('email_sent'):
    print("✅ Email enviado al proveedor")
```

### Ejemplo 2: Solo Información de Contacto

```python
# Sin SMTP configurado (solo muestra info)
query = "Reservar Street Food Tour para 3 personas mañana"

result = await agent.execute(query, {'user_id': '67890', 'language': 'es'})

# Usuario recibe información para contactar manualmente
print(result['message'])
print(result['provider_contact'])
```

### Ejemplo 3: Búsqueda de Contacto

```python
from contacts_database import search_contact_by_name, get_contact_by_tour

# Buscar por nombre
lighthouse = search_contact_by_name("lighthouse")
print(lighthouse['whatsapp'])  # +573147356197

# Buscar por tour
contact = get_contact_by_tour("Narcos")
print(contact['email'])  # lighthousetours.co@gmail.com
```

---

## 🐛 Troubleshooting

### Problema: "No se pudo inicializar ReservationAgent"

**Solución:**
- Verifica que todos los archivos estén presentes:
  - `reservation_agent.py`
  - `contacts_database.py`
  - `reservation_models.py`
  - `email_service.py`
- Verifica que `pydantic` esté instalado (`requirements.txt`)

### Problema: Email no se envía

**Síntomas:** `email_sent: False` en la respuesta

**Soluciones:**
1. Verifica que `SMTP_USER` y `SMTP_PASSWORD` estén configurados
2. Usa una App Password, no tu contraseña regular
3. Verifica que el proveedor tenga `email` en `contacts_database.py`
4. Revisa los logs: `gcloud run services logs read cali-tourist-agent-backend`

### Problema: No encuentra el proveedor

**Síntomas:** "no tengo información de contacto para..."

**Soluciones:**
1. Verifica que el tour esté en `tours_disponibles` de `contacts_database.py`
2. Agrega el tour a la lista del operador correspondiente
3. O agrega un nuevo operador con ese tour

### Problema: Extracción falla

**Síntomas:** "Hubo un error procesando tu reserva"

**Soluciones:**
1. Verifica que `GEMINI_API_KEY` esté configurado
2. Asegúrate de que el mensaje incluya información mínima:
   - Nombre del tour/servicio
   - Número de personas
   - Fecha (al menos aproximada)
3. Revisa los logs para ver el error específico

### Problema: Fechas incorrectas

**Síntomas:** Fecha normalizada no es la esperada

**Soluciones:**
1. Usa fechas más explícitas: "15 de noviembre" en vez de "en dos semanas"
2. La normalización de fechas está en `_normalize_date()` de `reservation_agent.py`
3. Puedes agregar más casos especiales en esa función

---

## 📊 Estadísticas y Métricas

### Verificar Base de Datos de Contactos

```bash
python3 contacts_database.py
```

**Salida:**
```
📞 Base de Datos de Contactos Turísticos - Cali

📊 Estadísticas:
   Tour Operadores: 2
   Hoteles: 3
   Puntos Oficiales: 5
   Total contactos: 10
```

### Probar Modelos de Reserva

```bash
python3 reservation_models.py
```

### Probar Email Service

```bash
python3 email_service.py
```

---

## 🔐 Seguridad

### Mejores Prácticas

1. **NO** commitees `.env.production` con valores reales a Git
2. Usa **App Passwords** de Gmail, no contraseñas regulares
3. Mantén `GEMINI_API_KEY` y `SMTP_PASSWORD` como secretos
4. En producción, usa **Secret Manager** de GCP:

```bash
# Crear secretos
gcloud secrets create SMTP_PASSWORD --data-file=- <<< "tu_password_aqui"

# Referenciar en Cloud Run
gcloud run services update cali-tourist-agent-backend \
  --set-secrets="SMTP_PASSWORD=SMTP_PASSWORD:latest"
```

---

## 🚀 Despliegue

### Actualizar Cloud Run con Nuevas Variables

```bash
# Método 1: Usando cloud-run-deploy.sh (actualizado)
./cloud-run-deploy.sh

# Método 2: Manual con gcloud
gcloud run services update cali-tourist-agent-backend \
  --region us-central1 \
  --set-env-vars SMTP_USER=tu_email@gmail.com \
  --set-env-vars SMTP_PASSWORD=tu_app_password \
  --set-env-vars SMTP_HOST=smtp.gmail.com \
  --set-env-vars SMTP_PORT=587 \
  --set-env-vars EMAIL_FROM=anamile.cali@gmail.com \
  --set-env-vars EMAIL_FROM_NAME="AnaMilé - Bot Turístico Cali"
```

### Verificar Despliegue

```bash
# Ver logs en tiempo real
gcloud run services logs read cali-tourist-agent-backend \
  --region us-central1 \
  --follow

# Probar endpoint de reservas
curl -X POST https://cali-tourist-agent-backend-695994022901.us-central1.run.app/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Quiero reservar el Narcos Tour para 2 personas el sábado",
    "user_id": "test_123",
    "language": "es"
  }'
```

---

## 📚 Referencias

- **Lighthouse Tours**: https://lighthousetours.co
- **Visit Cali**: https://www.visitcali.travel
- **Gmail SMTP**: https://support.google.com/mail/answer/7126229
- **SendGrid**: https://sendgrid.com (99K emails gratis/mes)
- **GCP Secret Manager**: https://cloud.google.com/secret-manager

---

## 🎯 Roadmap Futuro

- [ ] Implementar SendGrid como alternativa a Gmail
- [ ] Agregar más proveedores de tours y hoteles
- [ ] Sistema de confirmación bidireccional con proveedores
- [ ] Base de datos SQLite para historial de reservas
- [ ] Dashboard de estadísticas de reservas
- [ ] Integración con sistemas de pago (Stripe, PayU)
- [ ] Notificaciones push a proveedores
- [ ] Sistema de reviews post-reserva

---

## 🤝 Contribuir

Para agregar nuevos proveedores, edita `contacts_database.py` y crea un Pull Request.

---

**Desarrollado por:** AnaMilé Bot Team
**Última actualización:** 2025-10-28
