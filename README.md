# Bot de Telegram en Google Cloud Functions

Bot de Telegram corriendo en Google Cloud Functions Gen2 con Python 3.12.

## Estado: ✅ LISTO PARA DEPLOYMENT

Todos los problemas han sido corregidos y verificados. El proyecto está listo para desplegarse.

## Quick Start

### 1. Verificar que todo está OK
```bash
./pre-deploy-check.sh
```

### 2. Desplegar
```bash
./deploy.sh
```

### 3. Probar el bot
Abre Telegram y envía `/start` a tu bot.

## Estructura del Proyecto

```
telegram-bot/
├── main.py                         # Código principal del bot
├── requirements.txt                # Dependencias Python
├── .env.yaml                       # Variables de entorno (TELEGRAM_TOKEN)
├── deploy.sh                       # Script de deployment automático
├── pre-deploy-check.sh             # Verificación pre-deployment
├── DEPLOYMENT_INSTRUCTIONS.md      # Guía detallada de deployment
├── RESUMEN.md                      # Resumen de correcciones realizadas
└── README.md                       # Este archivo
```

## Comandos del Bot

- `/start` - Mensaje de bienvenida
- `/help` - Ver ayuda
- `/info` - Información del bot
- `/button` - Botones interactivos
- `/echo [texto]` - Repetir texto

## Tecnologías

- **Runtime:** Python 3.12
- **Framework:** python-telegram-bot 20.7
- **Plataforma:** Google Cloud Functions Gen2
- **Región:** us-central1
- **Memoria:** 256MB
- **Timeout:** 60s

## Problemas Corregidos

El proyecto original tenía varios problemas críticos que fueron identificados y corregidos:

1. ✅ Archivos vacíos (main.py y requirements.txt)
2. ✅ Formato HTTP incorrecto para Cloud Functions Gen2
3. ✅ Errores de sintaxis por encoding UTF-8
4. ✅ Archivo con typo (requeriments.txt)

Ver [RESUMEN.md](RESUMEN.md) para detalles completos.

## Documentación

- **[RESUMEN.md](RESUMEN.md)** - Resumen completo de correcciones
- **[DEPLOYMENT_INSTRUCTIONS.md](DEPLOYMENT_INSTRUCTIONS.md)** - Guía paso a paso

## Verificaciones Pasadas

✓ Sintaxis Python válida
✓ Dependencias correctas
✓ Token de Telegram configurado
✓ Formato HTTP correcto (Cloud Functions Gen2)
✓ gcloud configurado correctamente

## Costos

Este bot se mantiene en el tier gratuito de Google Cloud Platform:
- 2M invocaciones/mes gratis
- Uso estimado: $0/mes con tráfico moderado

## Troubleshooting

Si tienes problemas, consulta [DEPLOYMENT_INSTRUCTIONS.md](DEPLOYMENT_INSTRUCTIONS.md) para soluciones comunes.

## Commits

Ver historial completo:
```bash
git log --oneline --graph
```

6 commits realizados con documentación detallada de cada cambio.

---

**Proyecto corregido y documentado con [Claude Code](https://claude.com/claude-code)**
