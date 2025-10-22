# 🎯 Prompt para Gemini: Diagrama de Flujo del Bot Turístico de Cali

**Propósito**: Generar esquema de flujo de código para presentación en hackathon enfocada en Google Cloud y aprobación de la Alcaldía de Cali.

---

## 📋 Prompt para Gemini Nano/Bard

```
Actúa como un arquitecto de software experto en Google Cloud y visualización de sistemas.

Necesito que generes un DIAGRAMA DE FLUJO DETALLADO y ESQUEMA DE ARQUITECTURA para presentar en una hackathon de Google Cloud y a la Alcaldía de Cali, Colombia.

=== CONTEXTO DEL PROYECTO ===

Nombre: "AnaMilé - Bot Turístico Inteligente de Cali"
Descripción: Bot de Telegram con IA y personalidad propia que funciona como asistente turística virtual inteligente para la ciudad de Cali, Colombia. AnaMilé es una asistente cálida, profesional y conocedora de la ciudad que responde en 4 idiomas.

=== TECNOLOGÍAS GOOGLE CLOUD UTILIZADAS ===

1. Google Cloud Functions Gen2 (Serverless)
   - Runtime: Python 3.11
   - Deployment automático desde código
   - Escalamiento automático
   - Pay-per-use (solo pagas por uso real)

2. Google Gemini AI (IA Generativa)
   - Modelo: gemini-pro-latest
   - Generación de respuestas conversacionales
   - Procesamiento de lenguaje natural en español
   - Context-aware responses

3. Artifact Registry
   - Almacenamiento de imágenes Docker
   - Versionamiento automático

4. Cloud Build
   - CI/CD automático
   - Build de funciones en la nube

=== ARQUITECTURA DEL SISTEMA ===

CAPA 1: ENTRADA
- Telegram Bot API (Webhook)
- Usuario envía mensaje en Telegram
- Webhook HTTP POST a Cloud Function

CAPA 2: COORDINADOR (Intent Detection)
- CoordinatorAgent analiza el mensaje
- Detecta intent usando keywords:
  * lugares_turisticos
  * eventos
  * transporte
  * noticias
  * shopping
  * gastronomia
- Decide workflow (parallel o sequential)

CAPA 3: SISTEMA MULTI-AGENTE (6 Agentes Especializados)

1. LugaresAgent
   - Integra: LUGARES_TURISTICOS + Lighthouse Tours (21 tours) + TripAdvisor (30 valoraciones)
   - Recomienda: Lugares, tours guiados, actividades

2. EventosAgent
   - Integra: EVENTOS + Weather API (Open-Meteo)
   - Scraping: VisitCali.travel
   - Proporciona: Eventos con fechas + pronóstico del clima

3. TransporteAgent
   - Integra: Traffic API + estimaciones de rutas
   - 10 lugares clave monitoreados
   - Proporciona: Rutas, tráfico en tiempo real, tiempos estimados

4. NoticiasAgent
   - Integra: GNews.io API
   - Noticias de: Cali, Colombia, turismo
   - Fuentes: El Tiempo, El País, RCN, etc.

5. ShoppingAgent
   - Integra: 5 centros comerciales + categorías de souvenirs
   - Proporciona: Precios en COP, ubicaciones, horarios

6. SynthesizerAgent
   - Combina respuestas de múltiples agentes
   - Genera respuesta coherente única

CAPA 4: BASES DE CONOCIMIENTO

- knowledge_base.py: 9 lugares turísticos hardcoded
- EVENTOS: 4 festivales principales 2025
- RAG: 349 chunks de guías turísticas (cali_rag_chunks.jsonl)
- lighthouse_tours.json: 21 tours disponibles
- tripadvisor.json: 30 lugares con valoraciones
- Total: 400+ items de conocimiento

CAPA 5: APIs EXTERNAS EN TIEMPO REAL

1. Open-Meteo (Clima)
   - Gratis, sin API key
   - Clima actual + pronóstico 7 días

2. Traffic API (Tráfico)
   - Estimaciones básicas (gratis)
   - Opcional: Google Maps Distance Matrix

3. GNews.io (Noticias)
   - 100 requests/día gratis
   - Noticias en español de Colombia

4. VisitCali.travel (Scraper)
   - Eventos culturales actualizados

CAPA 6: MEMORIA CONVERSACIONAL

- MemoryManager
- Tracking de intereses (7 categorías)
- Detección de follow-ups
- Perfiles de usuario (Foodie, Salsero, etc.)
- Recomendaciones personalizadas cada 5 mensajes

CAPA 7: SALIDA
- Gemini genera respuesta conversacional
- Fallback si falla Markdown parsing
- Telegram envía mensaje al usuario

=== FLUJO DE DATOS PASO A PASO ===

1. Usuario envía: "¿Qué hacer en Cali este fin de semana?"
2. Telegram → Webhook → Cloud Function
3. Database: get_or_create_user() → SQLite
4. MemoryManager: analyze_message() → detecta interés en "eventos"
5. CoordinatorAgent: detect_intent() → "eventos"
6. MultiAgentSystem: _execute_parallel()
   - EventosAgent.execute()
     * Llama scraper_visitcali
     * Llama weather_api.generar_contexto_clima()
     * Combina: eventos + clima
7. GeminiClient.generate_response()
   - Contexto: KB + eventos + clima + memoria
   - Genera respuesta en español
8. MemoryManager: save_to_history()
9. Telegram API: sendMessage()
10. Usuario recibe respuesta inteligente

=== MÉTRICAS Y BENEFICIOS ===

Para la Alcaldía de Cali:
- ✅ Promoción 24/7 de turismo en Cali
- ✅ Información actualizada en tiempo real
- ✅ Respuestas en español e inglés
- ✅ Recomendaciones personalizadas por turista
- ✅ Datos de 400+ lugares, eventos, tours
- ✅ Integración con fuentes locales (VisitCali, Lighthouse Tours)
- ✅ Gratis para turistas (WhatsApp/Telegram)

Métricas técnicas:
- Latencia promedio: 10-15 segundos
- Usuarios activos: tracking en SQLite
- Cost-effective: Solo paga por uso real (serverless)
- Escalable: Hasta 10 instancias simultáneas
- Disponibilidad: 99.9% (Google Cloud SLA)

Para la Hackathon Google Cloud:
- ✅ Uso extensivo de Google Cloud (Functions, Build, Registry)
- ✅ Gemini AI como cerebro del sistema
- ✅ Arquitectura multi-agente innovadora
- ✅ 6 agentes especializados trabajando en paralelo
- ✅ RAG con 349 chunks de conocimiento
- ✅ APIs externas integradas (clima, tráfico, noticias)
- ✅ Sistema de memoria conversacional
- ✅ Serverless 100% (sin servidores que administrar)

=== DIAGRAMA SOLICITADO ===

Por favor genera:

1. Un DIAGRAMA DE FLUJO en formato Mermaid que muestre:
   - Flujo completo desde mensaje de usuario hasta respuesta
   - Los 6 agentes especializados claramente identificados
   - APIs externas (Open-Meteo, GNews, Traffic)
   - Bases de conocimiento (Tours, TripAdvisor, RAG)
   - Google Cloud components (Functions, Gemini, Build)
   - Código de colores: Azul=Google Cloud, Verde=Agentes, Naranja=APIs externas

2. Un ESQUEMA DE ARQUITECTURA en texto ASCII/Unicode que muestre:
   - Capas del sistema (7 capas)
   - Componentes principales por capa
   - Flujo de datos con flechas
   - Iconos o símbolos para cada tipo de componente

3. BULLETS POINTS para presentación:
   - 3-5 puntos clave de arquitectura
   - 3-5 beneficios para la Alcaldía
   - 3-5 innovaciones técnicas
   - Métricas de impacto (usuarios, respuestas, conocimiento)

4. SCRIPT DE PRESENTACIÓN (30-60 segundos):
   - Gancho inicial atractivo
   - Problema que resuelve
   - Solución con Google Cloud
   - Demo rápida (ejemplo de interacción)
   - Cierre con impacto

=== ESTILO Y TONO ===

- Profesional pero accesible
- Destacar tecnologías Google Cloud
- Enfatizar valor para Cali y turistas
- Mostrar innovación técnica
- Números y métricas concretas
- Visualización clara y atractiva

=== FORMATO DE SALIDA ===

Genera la respuesta en 4 secciones claramente separadas:

## 1. DIAGRAMA DE FLUJO (Mermaid)
[código mermaid aquí]

## 2. ESQUEMA DE ARQUITECTURA (ASCII/Unicode)
[diagrama en texto aquí]

## 3. PUNTOS CLAVE PARA PRESENTACIÓN
[bullets aquí]

## 4. SCRIPT DE PRESENTACIÓN (45 segundos)
[texto del pitch aquí]

¡Adelante! Genera el contenido más impactante y claro posible.
```

---

## 🎨 Cómo Usar Este Prompt

### Opción 1: Gemini Web
1. Ir a https://gemini.google.com/
2. Copiar y pegar el prompt completo
3. Gemini generará el diagrama y esquema
4. Copiar el resultado en tu presentación

### Opción 2: Gemini API (Programático)
```python
import google.generativeai as genai

genai.configure(api_key='TU_API_KEY')
model = genai.GenerativeModel('gemini-pro')

with open('PROMPT_DIAGRAMA_FLUJO.md', 'r') as f:
    prompt = f.read()

response = model.generate_content(prompt)
print(response.text)
```

### Opción 3: Claude/ChatGPT (Alternativa)
Si prefieres usar Claude o ChatGPT, el prompt también funciona con ellos.

---

## 📊 Ejemplo de Output Esperado

El prompt generará algo como:

```mermaid
graph TB
    A[👤 Usuario en Telegram] -->|Mensaje| B[☁️ Cloud Function Gen2]
    B --> C{🎯 CoordinatorAgent}
    C -->|Intent: eventos| D[🎭 EventosAgent]
    C -->|Intent: lugares| E[🏛️ LugaresAgent]
    C -->|Intent: transporte| F[🚌 TransporteAgent]

    D --> G[📚 Knowledge Base]
    D --> H[🌤️ Weather API]
    D --> I[🌐 VisitCali Scraper]

    E --> J[🎫 Lighthouse Tours]
    E --> K[⭐ TripAdvisor]

    F --> L[🚦 Traffic API]

    G & H & I & J & K & L --> M[🤖 Gemini AI]
    M --> N[💬 Respuesta al Usuario]
    N --> A

    style B fill:#4285F4,color:#fff
    style M fill:#4285F4,color:#fff
    style D fill:#34A853,color:#fff
    style E fill:#34A853,color:#fff
    style F fill:#34A853,color:#fff
```

---

## 🎯 Puntos Clave para Destacar

### Para la Alcaldía
1. **Promoción 24/7** - El bot trabaja sin descanso promocionando Cali
2. **Datos reales** - 400+ lugares, eventos, tours con valoraciones
3. **Multilingüe** - Español e inglés para turistas internacionales
4. **Gratis para usuarios** - Acceso via Telegram sin costos
5. **Métricas rastreables** - Sabes qué buscan los turistas

### Para la Hackathon Google Cloud
1. **Serverless completo** - Cloud Functions Gen2, sin infraestructura
2. **Gemini AI integrado** - IA conversacional avanzada
3. **Arquitectura multi-agente** - 6 agentes especializados en paralelo
4. **RAG implementado** - 349 chunks de conocimiento vectorizado
5. **Cost-effective** - Solo pagas por uso real ($0.00 en desarrollo)

---

## 📝 Notas Adicionales

**Personalización del Prompt**:
- Puedes ajustar el tono según tu audiencia
- Agregar/quitar secciones técnicas según profundidad deseada
- Modificar métricas con datos reales de tu deployment

**Tips de Presentación**:
- Usa el diagrama Mermaid en slides (PowerPoint/Google Slides)
- Imprime el esquema ASCII para documentación técnica
- Memoriza el script de 45 segundos para el pitch
- Prepara demo en vivo mostrando el bot respondiendo

**Variaciones**:
- Versión técnica: Más detalles de código y arquitectura
- Versión ejecutiva: Enfoque en ROI y beneficios
- Versión demo: Paso a paso de una interacción real

---

## ✅ Checklist Pre-Presentación

- [ ] Generar diagrama con Gemini usando este prompt
- [ ] Revisar y personalizar output según tu estilo
- [ ] Crear slides con diagrama de flujo
- [ ] Preparar demo en vivo del bot
- [ ] Memorizar script de 45 segundos
- [ ] Tener métricas actualizadas (usuarios, respuestas)
- [ ] Preparar respuestas a preguntas técnicas comunes
- [ ] Verificar que el bot esté funcionando en producción

---

**Última actualización**: Octubre 2025
**Versión del bot**: 1.4.0 (con News, Shopping, Tours y Valoraciones)
**Deployment**: Cloud Functions Gen2 - Revisión 00055-lej
