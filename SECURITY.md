# 🔐 Seguridad y Configuración de Claves

## ⚠️ IMPORTANTE: Claves Expuestas Detectadas

Este repositorio contenía claves sensibles que fueron expuestas accidentalmente. Si encontraste este repositorio:

### 🚨 Claves que DEBEN ser rotadas:

1. **Token de Telegram Bot**
   - Las claves visibles en el historial de Git están **REVOCADAS**
   - Genera un nuevo token en: https://t.me/BotFather
   - Usa el comando `/revoke` para revocar el token anterior

2. **Gemini API Key**
   - La clave expuesta ha sido **DESACTIVADA**
   - Genera una nueva en: https://aistudio.google.com/app/apikey
   - Revoca la clave anterior en la consola de Google Cloud

## 📝 Configuración Correcta

### Paso 1: Crear archivo .env.yaml

Copia el template:
```bash
cp .env.yaml.template .env.yaml
```

Edita `.env.yaml` y agrega tus claves:
```yaml
TELEGRAM_TOKEN: "TU_NUEVO_TOKEN_AQUI"
GEMINI_API_KEY: "TU_NUEVA_API_KEY_AQUI"
```

### Paso 2: Crear deploy.sh

Copia el template:
```bash
cp deploy.sh.template deploy.sh
chmod +x deploy.sh
```

El script `deploy.sh` leerá las claves desde `.env.yaml` automáticamente.

### Paso 3: Verificar .gitignore

Asegúrate de que `.gitignore` incluya:
```
.env.yaml
.env
deploy.sh
*.db
```

## 🔒 Mejores Prácticas

### ✅ Hacer:
- Usar variables de entorno
- Mantener claves en archivos locales (no commitear)
- Rotar claves periódicamente
- Usar `.env.yaml` para desarrollo local
- Usar Google Secret Manager para producción

### ❌ NO Hacer:
- Commitear claves en Git
- Hardcodear tokens en código
- Compartir archivos .env
- Usar las mismas claves en dev y prod

## 🛡️ Limpieza del Historial de Git

Si necesitas limpiar el historial de Git para eliminar claves expuestas:

```bash
# ADVERTENCIA: Esto reescribe el historial
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch deploy.sh" \
  --prune-empty --tag-name-filter cat -- --all

# Forzar push (cuidado!)
git push origin --force --all
```

**Nota:** Después de limpiar el historial, todas las claves expuestas DEBEN ser rotadas de todas formas.

## 📞 Contacto de Seguridad

Si encuentras vulnerabilidades de seguridad, por favor reporta a:
- Email: [TU_EMAIL_AQUI]
- No abras issues públicos con información sensible

## 🔄 Estado Actual

- [ ] Token de Telegram rotado
- [ ] Gemini API Key rotada
- [ ] Historial de Git limpiado
- [ ] Deploy.sh removido del repositorio
- [ ] .env.yaml.template creado
- [ ] Documentación de seguridad creada

---
**Última actualización:** 2025-10-22
