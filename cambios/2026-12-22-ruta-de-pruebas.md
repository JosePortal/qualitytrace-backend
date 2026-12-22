# Ficha de cambio: ruta de pruebas

- **Fecha:** 2026-12-22
- **Rama:** `ruta-de-pruebas`
- **Nivel de control:** medio. Cambia una sola respuesta de la API (`/health`); todo lo demás es nuevo y no corre en producción.

## Qué cambia
| Archivo | Antes | Después |
| --- | --- | --- |
| `app/main.py`, función `health` | Devuelve `{"status": "ok"}` | Devuelve además `version`: el commit que Render desplegó (variable `RENDER_GIT_COMMIT`), o `desconocida` |
| `tests/` (nuevo) | No había pruebas | 20 pruebas: cálculo del puntaje, envío con Supabase y Resend simulados, PDF real y comparación con el cuestionario del sitio |
| `.github/workflows/pruebas.yml` (nuevo) | Solo existía el mantenimiento de la base | Corre las pruebas en cada pull request a main y en cada cambio que entra a main, dentro de la misma imagen Docker de Render |
| `requirements-dev.txt` (nuevo) | — | pytest y httpx, solo para pruebas. Render no los instala |
| `docs/REGLAS.md` (nuevo) | — | Las 11 reglas del autodiagnóstico, cada una con su prueba. **Para validar por José** |
| `supabase/migrations/` (nuevo) | El esquema solo en `supabase_schema.sql` | Línea base del esquema y la regla de un archivo por cambio |
| `VERSIONES.md` (nuevo) | — | Registro de versiones conformes |
| `cambios/` (nuevo) | — | Esta ficha; cada cambio futuro deja la suya aquí |
| `.gitignore` (nuevo) | — | Evita subir `.env` y archivos temporales |

## Funciones que dependen
- `health` no la llama nadie del sistema. El mantenimiento de la base no la usa.
- `create_assessment`, `compute_assessment`, la plantilla del PDF y el sitio no cambian.

## Supabase y configuración
- Supabase: ninguna migración se aplica. La línea base solo documenta el esquema y falta confirmarla contra la base viva.
- Render: ninguna variable nueva. `RENDER_GIT_COMMIT` la pone Render solo.

## Versiones
- **Base:** main en `7501b52` (26/08/2026). Falta confirmar que es lo que corre en Render.
- **Destino:** el último commit de la rama `ruta-de-pruebas`.

## Atributos que se conservan
Cada regla de `docs/REGLAS.md` tiene una prueba que la fija con el código de hoy:
- R1 a R5 (cálculo): probadas en el entorno de Claude, en verde.
- R6 (sitio y backend iguales): probada en el entorno de Claude. Encontró una diferencia real: en proveedores ámbar el sitio dice "They are reviewed informally" y el PDF "They're reviewed informally". Quedó marcada como diferencia conocida; la prueba avisa cuando se corrija.
- R7 a R11 (envío) y el PDF: se corren por primera vez en GitHub, porque necesitan las librerías de `requirements.txt` que el entorno de Claude no instaló.

## Prueba para José
1. Abre el pull request de `ruta-de-pruebas` hacia main. La revisión "Pruebas" debe quedar en verde, con 1 diferencia conocida (xfail).
2. Después de fusionar y de que Render despliegue, abre `https://qualitytrace-backend.onrender.com/health`: debe mostrar `version` con el commit de main.
3. Haz un autodiagnóstico con un correo de prueba: el PDF llega igual que antes.

## Pasos que hace José (configuración, fuera del código)
1. **Dar acceso al repo a Claude:** en GitHub, Settings > Applications > Claude > Configure, y en Repository access agregar `qualitytrace-backend`. Sin esto no puedo subir la rama.
2. **Proteger main** (después de que la revisión "Pruebas" haya corrido una vez): Settings > Branches > Add branch ruleset (o classic rule) para `main`: exigir pull request y exigir que pase la revisión "Pruebas".
3. **Render despliega solo con pruebas en verde:** en Render, servicio `qualitytrace-backend` > Settings > Build & Deploy > Auto-Deploy: elegir la opción que espera a que pasen las revisiones de GitHub (After CI Checks Pass). Si el servicio tiene Auto-Deploy apagado, anotar cómo se despliega hoy.

## Vuelta atrás
Revertir el commit de fusión en GitHub. Render vuelve a desplegar la versión anterior; `/health` vuelve a responder sin `version`. Las pruebas y documentos nuevos no afectan producción.
