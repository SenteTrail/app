# Sente-suggesties: routegenerator

Berekent offroad-trailroutes (lussen 8-100 km) uit OpenStreetMap-data en schrijft ze naar `sug.json` in de repo-root.
De app laadt dat bestand en toont de routes als **Sente-suggestie (nog niet gecheckt)**, naast Jonahs eigen **Gecheckt door Sente**-routes.

## Bron en licentie
- Paden, ondergrond, bos, water, rotsen, parkings, plaatsen: **Overture Maps** (S3, `overturemaps-us-west-2`), afgeleid van OpenStreetMap. Licentie **ODbL**: vermelding "© OpenStreetMap-bijdragers" staat bij elke suggestie in de app.
- Hoogte: AWS Terrain Tiles (Terrarium, z13), publiek domein / open.
- Overpass (overpass-api.de) is vanuit de bouwcontainer niet bereikbaar; daarom Overture.
- **Niet gebruikt** zolang de licentie niet nagekeken is: open data van Wallonië, Extratrail, trailroutes.be. Nooit: Komoot, Strava, AllTrails, Outdooractive (gebruiksvoorwaarden). GR-tracés enkel via de OSM-weergave (ODbL), niet uit de gidsen van de GR-verenigingen.

## Stappen
1. `fetch_overture.py <theme> <type> <kolommen> <uit.parquet>` voor transportation/segment, base/land, land_cover, water, infrastructure, places/place, divisions/division(+_area).
2. `fetch_dem.py 13` haalt de hoogtetegels.
3. `build_graph.py`: routeerbare graaf (kruispunten = Overture-connectors) + per stuk: onverhard, smal pad, bos, water, afgelegen, rotsen.
4. `run.py N`: kiest N startpunten (parkings/stations in de Ardennen, met goed padennet en horeca in de buurt, ≥5 km uit elkaar) en rekent per start lussen van 8 tot 100 km (A* met kosten die verhard, drukke wegen en hergebruik straffen; bos/water/afgelegen belonen).
5. `select.py N`: ontdubbelt (≥40% overlap), kiest een spreiding over niveaus en afstanden, geeft namen "Plaats – gebied N km" en schrijft `sug.json`.

## Eisen per route
- ≥70% onverhard, max 4% heen-en-terug, max ~100 m + 2,5 m/km langs secondary/primary, max 25 m/km langs tertiary.
- Niveau: Beginner / Trail / Expert / Extreem (km-effort = km + hm/100, steilte, techniek: rotsen, kliffen, steile afdalingen, smalle paden).
- Veiligheid: verste punt van verharde weg, gekruiste wegen (uitstappen), drinkwater, bevoorrading, geschat gsm-bereik (afstand tot zendmasten), waarschuwingen (rotsranden, afdalingen >20%, oversteek drukke weg, afgelegen).
