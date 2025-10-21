# Guia de Configuracion de Facturacion y APIs en GCP

## Problema Actual
```
ERROR: ResponseError: status=[403]
Read access to project 'gen-lang-client-0128571443' was denied:
please check billing account associated and retry
```

## Por que necesitas esta cuenta personal
- La cuenta institucional (`josegonzales@unicauca.edu.co`) tiene restricciones
- No permite activar Google Gemini API (necesaria para el bot turistico con IA)
- Esta cuenta personal (`joselulogo2@gmail.com`) SI puede activar Gemini

---

## PASO 1: Verificar y Configurar Facturacion

### 1.1 Acceder a Facturacion
1. Abre: https://console.cloud.google.com/billing
2. Deberas ver tu cuenta de facturacion activa
3. Si NO tienes cuenta de facturacion:
   - Click en "Crear cuenta de facturacion"
   - Ingresa informacion de tarjeta (NO te cobraran sin autorizacion)
   - Google ofrece $300 USD de credito gratis por 90 dias

### 1.2 Vincular Proyecto a Facturacion
1. En la consola de facturacion, ve a "Mis proyectos"
2. Busca el proyecto: `gen-lang-client-0128571443` (travel-recomender)
3. Si NO esta vinculado:
   - Click en "Vincular cuenta de facturacion"
   - Selecciona tu proyecto
   - Selecciona la cuenta de facturacion activa
   - Click en "Establecer cuenta"

**Verificacion:**
- El proyecto debe aparecer listado bajo tu cuenta de facturacion
- Estado debe ser: "Activo" o "Billing enabled"

---

## PASO 2: Habilitar APIs Requeridas

El bot necesita estas APIs habilitadas. Debes habilitarlas MANUALMENTE desde la consola:

### 2.1 Cloud Functions API
1. Abre: https://console.cloud.google.com/apis/library/cloudfunctions.googleapis.com?project=gen-lang-client-0128571443
2. Click en "HABILITAR"
3. Espera confirmacion (puede tomar 1-2 minutos)

### 2.2 Cloud Build API
1. Abre: https://console.cloud.google.com/apis/library/cloudbuild.googleapis.com?project=gen-lang-client-0128571443
2. Click en "HABILITAR"
3. Espera confirmacion

### 2.3 Cloud Run API
1. Abre: https://console.cloud.google.com/apis/library/run.googleapis.com?project=gen-lang-client-0128571443
2. Click en "HABILITAR"
3. Espera confirmacion

### 2.4 Artifact Registry API
1. Abre: https://console.cloud.google.com/apis/library/artifactregistry.googleapis.com?project=gen-lang-client-0128571443
2. Click en "HABILITAR"
3. Espera confirmacion

### 2.5 Cloud Logging API
1. Abre: https://console.cloud.google.com/apis/library/logging.googleapis.com?project=gen-lang-client-0128571443
2. Click en "HABILITAR"
3. Espera confirmacion

### 2.6 Google Gemini API (CRITICO para el bot con IA)
1. Abre: https://console.cloud.google.com/apis/library/generativelanguage.googleapis.com?project=gen-lang-client-0128571443
2. Click en "HABILITAR"
3. Espera confirmacion
4. **IMPORTANTE:** Esta es la razon por la que necesitas esta cuenta personal

---

## PASO 3: Verificar que Todo Este Configurado

### 3.1 Verificar Facturacion
```bash
gcloud beta billing projects describe gen-lang-client-0128571443
```
**Debe mostrar:** billingEnabled: true

### 3.2 Listar APIs Habilitadas
```bash
gcloud services list --enabled --project=gen-lang-client-0128571443 | grep -E "(functions|build|run|artifact|logging|generative)"
```
**Debe mostrar:** Las 6 APIs listadas arriba

---

## PASO 4: Obtener API Key de Gemini

Una vez habilitada la Gemini API:

1. Ve a: https://makersuite.google.com/app/apikey
2. O: https://aistudio.google.com/app/apikey
3. Click en "Create API Key"
4. Selecciona el proyecto: `gen-lang-client-0128571443`
5. Click en "Create API Key in existing project"
6. **COPIA LA KEY** (ejemplo: AIzaSyC...)

### 4.1 Actualizar .env.yaml
Edita el archivo `.env.yaml` y reemplaza:
```yaml
GEMINI_API_KEY: "YOUR_GEMINI_API_KEY"
```
Por:
```yaml
GEMINI_API_KEY: "AIzaSyC...tu-key-aqui..."
```

**IMPORTANTE:** Nunca compartas esta key publicamente

---

## PASO 5: Reintentar Deployment

Despues de completar los pasos 1-4, ejecuta:

```bash
gcloud functions deploy telegram-bot-webhook \
    --gen2 \
    --runtime=python312 \
    --region=us-central1 \
    --source=. \
    --entry-point=webhook \
    --trigger-http \
    --allow-unauthenticated \
    --env-vars-file=.env.yaml \
    --memory=256MB \
    --timeout=60s \
    --max-instances=10
```

**Tiempo estimado:** 3-5 minutos

**Salida esperada:**
```
✓ Deploying function...
✓ Building image...
✓ Creating service...
✓ Routing traffic...
Done.
Service URL: https://telegram-bot-webhook-XXXXX.a.run.app
```

---

## Troubleshooting

### Error: "Billing not enabled"
- **Solucion:** Completa PASO 1 completo
- **Espera:** 5-10 minutos despues de vincular facturacion

### Error: "API not enabled"
- **Solucion:** Completa PASO 2, habilita cada API manualmente
- **Verifica:** Que cada API muestre estado "Enabled" en la consola

### Error: "Permission denied"
- **Solucion:** Verifica que estas autenticado con la cuenta correcta
- **Comando:** `gcloud auth list` debe mostrar `joselulogo2@gmail.com`

### Error: "Quota exceeded"
- **Causa:** Free tier tiene limites
- **Solucion:** Verifica uso en https://console.cloud.google.com/iam-admin/quotas

---

## Costos Estimados

Con el Free Tier de Google Cloud:

- **$300 USD de credito gratis** por 90 dias
- **Cloud Functions:** Primeros 2 millones de invocaciones gratis/mes
- **Gemini API:**
  - Free tier: 15 requests/minuto
  - 1500 requests/dia
  - Suficiente para pruebas y concurso
- **Cloud Run:** Primeros 2 millones de requests gratis/mes

**Para el concurso:** Con uso moderado (100-500 mensajes/dia), todo deberia ser GRATIS.

---

## Checklist de Configuracion

Marca cada item cuando lo completes:

- [ ] Cuenta de facturacion creada
- [ ] Proyecto vinculado a facturacion
- [ ] Cloud Functions API habilitada
- [ ] Cloud Build API habilitada
- [ ] Cloud Run API habilitada
- [ ] Artifact Registry API habilitada
- [ ] Cloud Logging API habilitada
- [ ] Gemini API habilitada (CRITICO)
- [ ] Gemini API Key obtenida
- [ ] .env.yaml actualizado con Gemini API Key
- [ ] Deployment ejecutado exitosamente
- [ ] URL de Cloud Function obtenida

---

## Siguiente Paso Despues del Deployment

Una vez que el deployment funcione, necesitaras:

1. Configurar el webhook de Telegram con la nueva URL
2. Probar comandos basicos del bot
3. Probar integracion con Gemini
4. Continuar con FASE 2.2 y FASE 3 del plan

**Avisame cuando completes estos pasos y te ayudo con el deployment!**
