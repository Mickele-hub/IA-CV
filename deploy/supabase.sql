create table analyses (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  source text not null,
  success boolean not null,
  match_score int,
  matched_count int,
  missing_count int,
  duration_ms int not null,
  error_type text
);

-- Aucun accès public : seule la clé secrète peut lire et écrire.
alter table analyses enable row level security;
