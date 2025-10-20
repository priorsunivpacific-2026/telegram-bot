# Arquitectura - Agente Turístico Inteligente de Cali

## Visión General

Bot de Telegram con IA que funciona como agente turístico autónomo para Santiago de Cali, usando Google Gemini y patrones de diseño agentic.

---

## Componentes Principales

### 1. **Interfaz de Usuario (Telegram)**
- Entrada: Mensajes de texto, comandos, botones
- Salida: Respuestas texto, imágenes, mapas, botones interactivos

### 2. **Motor de IA (Google Gemini)**
- Modelo: `gemini-1.5-flash` o `gemini-1.5-pro`
- Capacidades:
  - Procesamiento de lenguaje natural (ES/EN)
  - Razonamiento sobre contexto turístico
  - Generación de respuestas personalizadas
  - Multimodal (texto + imágenes)

### 3. **Sistema de Conocimiento**
- **Fuentes de datos:**
  - VisitCali.travel (scraping o API)
  - Calendario de eventos
  - Base de conocimientos local (JSON/DB)
  - Datos abiertos de Cali

- **Técnica RAG (Retrieval-Augmented Generation):**
  ```
  Pregunta usuario → Buscar en KB → Contexto + Pregunta → Gemini → Respuesta
  ```

### 4. **Base de Datos (SQLite)**
```sql
-- Tabla de usuarios
users (
    id INTEGER PRIMARY KEY,
    telegram_id INTEGER UNIQUE,
    username TEXT,
    language TEXT DEFAULT 'es',
    preferences TEXT, -- JSON
    created_at TIMESTAMP
)

-- Historial de conversaciones
conversations (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    message TEXT,
    response TEXT,
    context TEXT, -- JSON con metadata
    timestamp TIMESTAMP
)

-- Lugares turísticos (cache local)
places (
    id INTEGER PRIMARY KEY,
    name TEXT,
    category TEXT,
    description TEXT,
    location TEXT,
    images TEXT, -- URLs separadas por coma
    rating REAL
)

-- Eventos
events (
    id INTEGER PRIMARY KEY,
    name TEXT,
    date DATE,
    description TEXT,
    location TEXT,
    url TEXT
)
```

### 5. **Sistema de Prompt Engineering**

**Prompt base para Gemini:**
```
Eres un agente turístico experto de Santiago de Cali, Colombia.

CONTEXTO:
- Usuario: {user_info}
- Idioma: {language}
- Conversación previa: {history}

FUENTES DE INFORMACIÓN:
{knowledge_base}

INSTRUCCIONES:
1. Sé amable, profesional y entusiasta
2. Da información precisa basada en las fuentes
3. Personaliza según preferencias del usuario
4. Si no sabes algo, ofrece alternativas
5. Recomienda lugares seguros y verificados
6. Incluye tips de seguridad cuando sea relevante

PREGUNTA DEL USUARIO:
{user_message}

Responde de forma conversacional y útil.
```

---

## Flujo de Datos

### Flujo típico de una consulta:

```
1. Usuario: "¿Qué lugares turísticos puedo visitar hoy?"
   ↓
2. Bot recibe mensaje en webhook()
   ↓
3. Identifica usuario en DB (o crea nuevo)
   ↓
4. Recupera historial de conversación (últimos 5 mensajes)
   ↓
5. Busca en base de conocimientos:
   - Lugares turísticos en Cali
   - Eventos de hoy
   - Clima actual (si disponible)
   ↓
6. Construye prompt con todo el contexto
   ↓
7. Envía a Gemini API
   ↓
8. Gemini procesa y genera respuesta
   ↓
9. Bot recibe respuesta, la formatea
   ↓
10. Envía a usuario + guarda en historial
    ↓
11. Usuario recibe respuesta personalizada
```

---

## Decisiones Técnicas

### ¿Por qué Google Gemini?
- **Multimodal:** Puede procesar texto e imágenes
- **Multiidioma nativo:** ES/EN sin configuración extra
- **Contexto largo:** Hasta 1M tokens (mucha memoria)
- **Gratis tier generoso:** 15 requests/minuto
- **Integración con Google Cloud:** Ya estamos en GCP

### ¿Por qué SQLite?
- **Simplicidad:** No requiere servidor separado
- **Suficiente para MVP:** <10K usuarios
- **Incluido en Cloud Functions:** Sin costo extra
- **Fácil migración:** A PostgreSQL si crece

### ¿Por qué RAG en vez de fine-tuning?
- **Actualizable:** Datos de eventos cambian constantemente
- **Sin reentrenamiento:** Actualiza JSON y listo
- **Más barato:** No hay costo de fine-tuning
- **Explicable:** Sabemos de dónde viene la info

---

## Fases de Implementación

### MVP (Minimum Viable Product)
- ✅ Bot básico funcional
- 🔄 Integración Gemini
- 🔄 Base de datos usuarios
- 🔄 5-10 lugares turísticos hardcodeados
- 🔄 Soporte ES/EN
- 🔄 Comandos básicos

### V1.0
- 📋 Scraping de VisitCali.travel
- 📋 Calendario de eventos (Google Calendar API?)
- 📋 Búsqueda por categoría
- 📋 Recomendaciones personalizadas
- 📋 Imágenes de lugares

### V2.0
- 📋 Rutas turísticas sugeridas
- 📋 Integración con mapas
- 📋 Alertas de seguridad
- 📋 Sistema de ratings
- 📋 Compartir itinerarios

---

## Límites y Consideraciones

### Cloud Functions Gen2
- ⏱️ Timeout: 60 segundos max
- 💾 Memoria: 256-512 MB
- 🔄 Stateless: DB para persistencia

### Gemini API (Free tier)
- 📊 15 requests/minuto
- 📏 32K tokens por request
- 💰 Después: $0.00025/1K tokens

### Estrategia de Rate Limiting
- Cache de respuestas comunes
- Queue para requests largos
- Respuesta inmediata + procesamiento async

---

## Métricas de Éxito

- **Funcionalidad:** 95% uptime
- **Rendimiento:** <3s tiempo de respuesta
- **UX:** Respuestas coherentes en contexto
- **Precisión:** >90% info correcta
- **Engagement:** >5 mensajes por sesión promedio

---

## Próximos Pasos

1. ✅ Crear este documento
2. 🔄 Actualizar requirements.txt
3. 🔄 Configurar Gemini API
4. 🔄 Crear esquema de DB
5. 🔄 Implementar integración básica Gemini
6. 🔄 Agregar primeros datos turísticos
7. 🔄 Testing y ajuste de prompts

---

**Última actualización:** 2025-10-20
**Estado:** En desarrollo - Fase 1
