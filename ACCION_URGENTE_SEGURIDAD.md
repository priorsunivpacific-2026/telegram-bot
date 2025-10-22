# 🚨 ACCIÓN URGENTE - ROTAR CLAVES EXPUESTAS

## ⚠️ SITUACIÓN

Las siguientes claves fueron expuestas en el repositorio público de GitHub:

### 1. Token de Telegram Bot
**Expuesto:** `8167577730:AAGuQ3UN88cRzzbqOr_oP352i9D9JJ28jIk`
**Estado:** 🔴 COMPROMETIDO - Debe ser revocado INMEDIATAMENTE

### 2. Gemini API Key
**Expuesto:** `AIzaSyAVkKzumoJKwsxzcyj9jwjbgvfR9bmetBI`
**Estado:** 🔴 COMPROMETIDO - Debe ser revocado INMEDIATAMENTE

---

## ✅ PASOS A SEGUIR (URGENTE)

### Paso 1: Revocar Token de Telegram ⏱️ 5 minutos

1. Abre Telegram y busca **@BotFather**
2. Envía el comando: `/mybots`
3. Selecciona tu bot: **CaliTurismoAgentbot**
4. Click en **API Token**
5. Click en **Revoke current token**
6. **IMPORTANTE:** Guarda el nuevo token que te dará BotFather

**Nuevo token se verá así:**
```
1234567890:ABCdefGHIjklMNOpqrsTUVwxyz123456789
```

### Paso 2: Revocar Gemini API Key ⏱️ 3 minutos

1. Ve a: https://aistudio.google.com/app/apikey
2. Encuentra la clave que termina en `...metBI`
3. Click en el icono de **eliminar/revoke**
4. Confirma la eliminación
5. Click en **Create API Key**
6. **IMPORTANTE:** Guarda la nueva clave

**Nueva clave se verá así:**
```
AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
```

### Paso 3: Actualizar Configuración Local ⏱️ 2 minutos

1. Copia el template:
```bash
cd /home/jose-luis-orozco/Escritorio/PacificLabs/telegram-bot
cp .env.yaml.template .env.yaml
```

2. Edita `.env.yaml` con tus NUEVAS claves:
```bash
nano .env.yaml
```

Reemplaza con:
```yaml
TELEGRAM_TOKEN: "TU_NUEVO_TOKEN_DE_PASO_1"
GEMINI_API_KEY: "TU_NUEVA_CLAVE_DE_PASO_2"
```

3. Guarda (Ctrl+O, Enter, Ctrl+X)

### Paso 4: Re-desplegar el Bot ⏱️ 5 minutos

```bash
cd /home/jose-luis-orozco/Escritorio/PacificLabs/telegram-bot
bash deploy.sh
```

El script leerá las nuevas claves desde `.env.yaml` automáticamente.

### Paso 5: Actualizar Webhook de Telegram ⏱️ 2 minutos

```bash
# Reemplaza NEW_TOKEN con tu nuevo token
curl -X POST "https://api.telegram.org/botNEW_TOKEN/setWebhook?url=https://us-central1-travel-recomender.cloudfunctions.net/telegram-bot-webhook"
```

---

## ⏱️ TIEMPO TOTAL: ~17 minutos

---

## 📋 Checklist de Seguridad

- [ ] Token de Telegram revocado (@BotFather)
- [ ] Gemini API Key revocada (Google AI Studio)
- [ ] Nuevas claves guardadas en .env.yaml
- [ ] Bot re-desplegado con nuevas claves
- [ ] Webhook de Telegram actualizado
- [ ] Bot testeado (enviar mensaje)
- [ ] Verificar que .env.yaml NO está en Git
- [ ] Verificar que deploy.sh NO está en Git

---

## 🧪 Verificación

Después de completar los pasos, verifica que el bot funciona:

1. Abre Telegram
2. Busca tu bot: **@CaliTurismoAgentbot**
3. Envía: `/start`
4. Deberías recibir respuesta del bot

Si NO recibes respuesta:
- Verifica que el webhook esté actualizado (Paso 5)
- Revisa logs: `gcloud functions logs read telegram-bot-webhook --gen2 --region=us-central1 --limit=20`

---

## 🔒 Prevención Futura

**NUNCA más commits con claves:**

1. Siempre usar `.env.yaml` (está en .gitignore)
2. Usar `deploy.sh.template` como referencia
3. Antes de commit: `git diff` para revisar cambios
4. Verificar que `.gitignore` incluye archivos sensibles

---

## ❓ Ayuda

Si tienes problemas:

1. **Problema:** "Bot no responde después de rotar claves"
   - **Solución:** Ejecuta Paso 5 (actualizar webhook)

2. **Problema:** "Deploy falla con error de permisos"
   - **Solución:** Verifica que estás logueado: `gcloud auth list`

3. **Problema:** "No puedo revocar token en BotFather"
   - **Solución:** Asegúrate de seleccionar el bot correcto en `/mybots`

---

## 📊 Estado Actual

- ✅ .gitignore actualizado
- ✅ deploy.sh removido del repositorio
- ✅ Templates creados (.env.yaml.template, deploy.sh.template)
- ✅ SECURITY.md creado con documentación
- 🔴 **PENDIENTE:** Rotar claves (TÚ debes hacer esto)
- 🔴 **PENDIENTE:** Re-desplegar bot

---

**IMPORTANTE:** Completa estos pasos LO ANTES POSIBLE. Las claves expuestas pueden ser usadas por terceros para:
- Enviar mensajes spam desde tu bot
- Consumir tu cuota de Gemini API
- Acceder a datos de usuarios del bot

**Tiempo estimado para completar:** 15-20 minutos
**Prioridad:** 🔴 CRÍTICA - HACER AHORA

---
**Creado:** 2025-10-22
**Por:** Sistema de Seguridad Automatizado
