-- Ejecuta esto en Supabase: Project → SQL Editor → New query → Run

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
