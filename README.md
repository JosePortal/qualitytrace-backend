# QualityTrace — Backend del Autodiagnóstico

API en FastAPI que recibe las respuestas del cuestionario web, recalcula el
resultado en el servidor, genera el PDF con WeasyPrint y lo envía por correo
con Resend. Supabase controla que cada correo solo reciba un reporte gratis.

## Qué vas a aprender montando esto

- Cómo se estructura una API real (FastAPI) más allá de un script suelto
- Por qué el cálculo del resultado se hace en el servidor y no se confía en
  lo que manda el navegador (integridad de datos)
- Cómo empaquetar una app con dependencias de sistema (Docker) para que
  WeasyPrint funcione en un entorno que no es tu computadora
- Cómo conectar tres servicios externos (DB, PDF, email) en un solo flujo

## Piezas que necesitas crear (cuentas gratuitas)

1. **Supabase** → [supabase.com](https://supabase.com) → New Project
   - Ve a *SQL Editor* y ejecuta el contenido de `supabase_schema.sql`
   - Copia `Project URL` y la clave `anon public` (Settings → API) → van en
     `SUPABASE_URL` y `SUPABASE_KEY`

2. **Resend** → [resend.com](https://resend.com) → crea cuenta
   - Verifica un dominio propio (o usa el dominio de prueba de Resend
     mientras validas) para poder enviar correos
   - Genera una API key → va en `RESEND_API_KEY`

3. **Render** → [render.com](https://render.com) → New → Web Service
   - Conecta tu repositorio de GitHub con esta carpeta
   - Render detecta el `Dockerfile` automáticamente — no necesitas
     configurar build/start command a mano
   - En *Environment*, agrega las variables de `.env.example` con tus
     valores reales
   - Plan gratuito alcanza de sobra para esta fase de validación

## Desarrollo local

```bash
cp .env.example .env
# edita .env con tus claves reales

pip install -r requirements.txt
uvicorn app.main:app --reload
```

Prueba con:

```bash
curl -X POST http://localhost:8000/diagnostico \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "certified": "no",
    "predio": "Test Farm",
    "answers": {
      "traceability_0": "no", "traceability_1": "no",
      "chemicals_0": "yes", "chemicals_1": "partial",
      "training_0": "yes", "training_1": "no",
      "cold_chain_0": "yes", "cold_chain_1": "yes",
      "suppliers_0": "partial", "suppliers_1": "no"
    }
  }'
```

## Conectar el frontend

En `autodiagnostico-flow.html`, actualiza esta línea con tu URL real de Render:

```js
const API_URL = 'https://TU-SERVICIO.onrender.com/diagnostico';
```

Y en Render, asegúrate que `ALLOWED_ORIGINS` incluya el dominio real donde
vive el HTML (ej. `https://joseportal.github.io`).

## Nota sobre el plan gratuito de Render

Los servicios gratuitos "duermen" tras ~15 min de inactividad y tardan unos
segundos en despertar en la primera petición. Para esta fase de validación
no es un problema — pero si en algún momento el volumen crece, vale la pena
pasar a un plan pago para evitar esa demora inicial.

## Siguientes pasos sugeridos

- [ ] Agregar rate limiting básico (evitar que alguien spamee el endpoint)
- [ ] Guardar las respuestas completas (no solo el email/score) si más
      adelante quieres analizar qué brechas son más comunes entre productores
- [ ] Endpoint de salud (`/health`) ya incluido — útil para monitoreo simple

## Cómo se hacen los cambios

Cada cambio va en una rama y entra a `main` por pull request, con las pruebas
en verde. Lo que el sistema debe hacer está en `docs/REGLAS.md`; cada cambio
deja su ficha en `cambios/` y, al llegar a producción, una fila en
`VERSIONES.md`. Los cambios de la base van en `supabase/migrations/`.

Para correr las pruebas en local:

```bash
pip install -r requirements-dev.txt
FRONTEND_PATH=../joseportal.github.io python -m pytest
```
