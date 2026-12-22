-- Línea base: el esquema tal como está en supabase_schema.sql (16/08/2026).
-- PENDIENTE: confirmar contra la base viva de Supabase antes de aplicar
-- cualquier migración nueva. Esta no se vuelve a ejecutar; solo documenta
-- el punto de partida.

create table if not exists reports (
  id bigint generated always as identity primary key,
  email text not null,
  certified text,
  predio text,
  overall_pct int,
  created_at timestamptz not null default now()
);

-- Un correo no puede tener más de un reporte gratuito
create unique index if not exists reports_email_unique on reports (email);
