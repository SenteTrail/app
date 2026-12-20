// Supabase Edge Function "safety": noodcontacten zien via een geheime link waar de loper is en of hij op tijd terug is.
// Verify JWT: UIT (de link wordt geopend door noodcontacten zonder account). Secrets: optioneel RESEND_API_KEY (e-mailalarm),
// CRON_SECRET (voor de automatische controle). SUPABASE_URL en SUPABASE_SERVICE_ROLE_KEY zijn er automatisch.
import { createClient } from "npm:@supabase/supabase-js@2";
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type, x-cron-secret", "Access-Control-Allow-Methods": "POST, GET, OPTIONS" };
const J = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { ...CORS, "Content-Type": "application/json" } });
// Na de domeinverhuis: secret APP_URL=https://app.sentetrail.com/ zetten (geen redeploy nodig).
const APP = Deno.env.get("APP_URL") || "https://sentetrail.github.io/sente/";

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  const admin = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
  const body = await req.json().catch(() => ({}));

  if (body.action === "view") {
    if (typeof body.token !== "string" || body.token.length < 20) return J({ error: "Ongeldige link" }, 400);
    const { data: t } = await admin.from("safety_trips").select("runner_name,route_id,route_name,started_at,expected_back,last_lat,last_lon,last_seen,status").eq("token", body.token).maybeSingle();
    if (!t) return J({ error: "Deze link bestaat niet (meer)." }, 404);
    const old = Date.parse(t.started_at) < Date.now() - 2 * 864e5;
    if (old) return J({ error: "Deze tocht is afgelopen." }, 410);
    return J({ ok: true, trip: { ...t, late: t.status === "actief" && Date.now() > Date.parse(t.expected_back) } });
  }

  if (body.action === "cron") {
    // Geheim staat ofwel als secret CRON_SECRET, ofwel (aangemaakt in de database, door niemand gezien) in public.app_secrets.
    let cronSecret = Deno.env.get("CRON_SECRET") || "";
    if (!cronSecret) { const { data: s } = await admin.from("app_secrets").select("value").eq("name", "cron").maybeSingle(); cronSecret = s?.value || ""; }
    if (!cronSecret || req.headers.get("x-cron-secret") !== cronSecret) return J({ error: "nee" }, 401);
    const limit = new Date(Date.now() - 30 * 60 * 1000).toISOString();
    const { data: due } = await admin.from("safety_trips").select("*").eq("status", "actief").lt("expected_back", limit).is("alerted_at", null).limit(50);
    const key = Deno.env.get("RESEND_API_KEY");
    let sent = 0;
    for (const t of due || []) {
      const { data: cs } = await admin.from("emergency_contacts").select("name,email").eq("user_id", t.user_id);
      const link = APP + "#volg-" + t.token;
      const where = t.last_lat ? `Laatst bekende positie (${new Date(t.last_seen).toLocaleTimeString("nl-BE", { timeZone: "Europe/Brussels", hour: "2-digit", minute: "2-digit" })}): https://www.openstreetmap.org/?mlat=${t.last_lat}&mlon=${t.last_lon}#map=16/${t.last_lat}/${t.last_lon}` : "Geen positie doorgekregen.";
      if (key) for (const c of (cs || []).filter((c) => c.email)) {
        await fetch("https://api.resend.com/emails", { method: "POST", headers: { Authorization: "Bearer " + key, "Content-Type": "application/json" }, body: JSON.stringify({
          from: "Sente <alarm@" + (Deno.env.get("MAIL_DOMAIN") || "resend.dev") + ">", to: c.email,
          subject: `${t.runner_name || "Je contact"} is nog niet terug van een trailrun`,
          text: `Hallo ${c.name},\n\n${t.runner_name || "Je contact"} liep ${t.route_name || "een trailroute"} en verwachtte terug te zijn om ${new Date(t.expected_back).toLocaleTimeString("nl-BE", { timeZone: "Europe/Brussels", hour: "2-digit", minute: "2-digit" })}. Dat is meer dan 30 minuten geleden en we kregen nog geen "veilig terug".\n\n${where}\n\nVolg live: ${link}\n\nProbeer eerst te bellen. Geen antwoord en ongerust? Bel 112.\n\nSente` }) }).then((r) => r.ok && sent++).catch(() => {});
      }
      await admin.from("safety_trips").update({ status: "alarm", alerted_at: new Date().toISOString() }).eq("id", t.id);
    }
    return J({ ok: true, due: (due || []).length, sent });
  }
  return J({ error: "onbekende actie" }, 400);
});
