# Sente als app (Android en iPhone)

Capacitor-schil rond https://app.sentetrail.com. De webapp blijft de bron (src/), de app voegt echte app-functies toe:

- opnemen met gps op de achtergrond (scherm uit, telefoon in je zak), met een vaste melding op Android
- meldingen (bv. offline kaart klaar terwijl de app op de achtergrond staat)
- inloggen met Google/Facebook/Apple via de systeembrowser, terug via `com.sentetrail.app://auth`
- Android-terugknop sluit eerst het bovenste scherm
- offline: de service worker bewaart de app, kaarten en routes; zonder verbinding bij de eerste start toont de app `www/offline.html`

## Bouwen

- Android: GitHub Action `android-build` (bij elke push naar main die `native/` raakt, of met de hand). Levert een debug-APK om te testen en een AAB voor Google Play. De AAB wordt gesigneerd als de secrets `SENTE_KEYSTORE_B64`, `SENTE_KEYSTORE_PASSWORD`, `SENTE_KEY_ALIAS` en `SENTE_KEY_PASSWORD` in de repo staan.
- iPhone: op de Mac `cd native && npm ci && npx cap sync ios && npx cap open ios`, dan in Xcode signeren met het Apple Developer-account en uploaden naar App Store Connect.

## Nodig in Supabase

Redirect-URL `com.sentetrail.app://auth` toevoegen (Authentication > URL Configuration).
