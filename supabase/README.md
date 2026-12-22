# Cambios de la base de datos

Cada cambio de la base de Supabase va en un archivo nuevo de `migrations/`,
con fecha y hora en el nombre (`AAAAMMDDHHMMSS_descripcion.sql`), nunca
editando uno anterior.

- `20260816000000_reports_inicial.sql` es la línea base. Copia el esquema de
  `supabase_schema.sql`; falta confirmar que coincide con la base viva.
- Una migración se aplica solo con el sí de José, antes de desplegar el
  código que la necesita. La ficha del cambio dice en qué orden.
- Ninguna clave ni contraseña va en estos archivos.
