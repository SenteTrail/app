-- Skovra: trailrun, wandeling of hike ook in je account bewaren, zodat een nieuwe telefoon het weet.
-- NOG NIET UITGEVOERD: enkel na een ja van Jonah. Mag meer dan eens uitgevoerd worden. Bestaande runs blijven leeg (= trailrun, zoals nu).
-- De app gebruikt de kolom vanzelf zodra ze bestaat. Ze volgt de regels die al op de tabel runs staan.
alter table public.runs add column if not exists sport text;
alter table public.runs drop constraint if exists runs_sport_soort;
alter table public.runs add constraint runs_sport_soort check (sport is null or sport in ('TrailRun','Walk','Hike'));
