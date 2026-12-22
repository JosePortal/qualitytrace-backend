# Ficha de cambio: ruta de pruebas

- **Fecha:** 2026-12-22
- **Rama:** `ruta-de-pruebas`
- **Nivel de control:** medio. Cambia una sola respuesta de la API (`/health`); todo lo demás es nuevo y no corre en producción.

## Qué cambia
| Archivo | Antes | Después |
| --- | --- | --- |
| `app/main.py`, función `health` | Devuelve `{"status": "ok"}` | Devuelve además `version`: el commit que Render desplegó (variable `RENDER_GIT_COMMIT`), o `desconocida` |
| `tests/` (nuevo) | No había pruebas | 20 pruebas: cálculo del puntaje, envío con Supabase y Resend simulados, PDF real y comparación con el cuestionario del sitio |
| `.github/workflows/pruebas.yml` (nuevo) | Solo existía el mantenimiento de la base | Corre las pruebas en cada pull request a main, en cada cambio que entra a main y a mano, dentro de la misma imagen Docker de Render. Una prueba saltada cuenta como fallo |
| `requirements-dev.txt` (nuevo) | — | pytest y httpx, solo para pruebas. Render no los instala |
| `docs/REGLAS.md` (nuevo) | — | Las 11 reglas del autodiagnóstico, cada una con su prueba. **Para validar por José** |
| `supabase/migrations/` y `supabase/README.md` (nuevos) | El esquema solo en `supabase_schema.sql` | Línea base del esquema (idéntica a `supabase_schema.sql`) y la regla de un archivo por cambio |
| `VERSIONES.md` (nuevo) | — | Registro de versiones conformes |
| `cambios/` (nuevo) | — | Esta ficha; cada cambio futuro deja la suya aquí |
| `.gitignore` (nuevo) | — | Evita subir `.env` y archivos temporales. No oculta nada que hoy esté en el repo |
| `README.md` | Instrucciones de montaje | Agrega la sección "Cómo se hacen los cambios" |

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
1. **Dar acceso al repo a Claude:** hecho el 22/12.
2. **Proteger main** (después de que la revisión "Pruebas" haya corrido una vez): Settings > Branches > Add branch ruleset (o classic rule) para `main`: exigir pull request y exigir que pase la revisión "Pruebas".
3. **Render despliega solo con pruebas en verde:** en Render, servicio `qualitytrace-backend` > Settings > Build & Deploy > Auto-Deploy: elegir la opción que espera a que pasen las revisiones de GitHub (After CI Checks Pass). Si el servicio tiene Auto-Deploy apagado, anotar cómo se despliega hoy.

## Dependencias que esto crea
- **El backend depende del sitio.** Cada corrida descarga la versión actual de `joseportal.github.io` para comparar el cuestionario (R6). Si el sitio cambia categorías, Forms, acciones o textos sin que cambie el backend, la revisión de main queda en rojo y, con Render esperando las pruebas, se frenan los despliegues del backend hasta alinear los dos. Es lo que se busca, pero hay que saberlo.
- **Corregir "They are" en el sitio también pone la revisión en rojo**, porque la diferencia conocida está marcada para avisar cuando desaparezca. Ese arreglo se hace en los dos repos el mismo día y se quita la marca en el backend.
- **El sitio debe seguir público.** La descarga funciona sin clave solo porque `joseportal.github.io` es público (también lo exige GitHub Pages gratis). Si pasara a privado, la revisión fallaría.

## Vuelta atrás
- **Solo producción:** volver a la implementación anterior con Rollback en Render, o revertir las líneas de `health` en `app/main.py`. `/health` vuelve a responder `{"status": "ok"}`.
- **Todo el cambio:** revertir el commit de fusión. Si main ya exige la revisión "Pruebas", primero hay que quitar ese requisito de la protección de main, porque al borrar `pruebas.yml` el pull request de reversa nunca produce esa revisión y no se puede fusionar.

## Revisión independiente (22/12/2026)
Otra sesión comparó el código con esta ficha: coincide, con observaciones. Se corrigieron en este pull request:
- Una prueba saltada en GitHub ahora cuenta como fallo (antes, si faltaba una librería o el archivo del sitio cambiaba de lugar, las pruebas se saltaban y la revisión seguía en verde).
- R3 se reescribió con los resultados que se pueden dar (con 2 preguntas solo existen 0, 25, 50, 75 y 100%).
- R5 ahora también prueba el texto y la acción del caso ámbar.
- Esta ficha declara las dependencias de arriba y la vuelta atrás completa.

Quedan como observaciones sin cambio: el sitio calcula su propio puntaje en pantalla con los mismos valores y umbrales, pero ninguna prueba lo compara con el backend; y no se pudo verificar desde aquí que Render ponga `RENDER_GIT_COMMIT` en este servicio (lo detecta el paso 2 de la prueba para José).
