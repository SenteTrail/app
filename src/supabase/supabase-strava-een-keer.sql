-- Skovra: één run gaat hoogstens één keer naar Strava, ook bij twee verzoeken tegelijk of vanaf twee toestellen.
-- NOG NIET UITGEVOERD: enkel na een ja van Jonah. Eerst dit script, dan de nieuwe versie van de Edge Function "strava".
-- Mag meer dan eens uitgevoerd worden. Raakt geen bestaande gegevens en niets op Strava.
create table if not exists public.strava_uploads (
  user_id uuid not null references auth.users on delete cascade,
  run_start timestamptz not null,
  at timestamptz not null default now(),
  upload_id bigint,
  activity_id bigint,
  primary key (user_id, run_start)
);
alter table public.strava_uploads enable row level security;
-- enkel de Edge Function (service role) mag eraan
revoke all on public.strava_uploads from anon, authenticated;
grant select, insert, update, delete on public.strava_uploads to service_role;
