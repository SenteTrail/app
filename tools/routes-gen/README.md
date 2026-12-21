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

## Hoogtemeters
`python3 tools/routes-gen/recalc_ele.py [regio ...]` herrekent `e` van bestaande suggesties met dezelfde methode als de app (`eleCalc` in `src/src.html`). Wijzig je de methode in de app, pas dan ook `elev()` in `pipeline.py` aan en draai dit script opnieuw. `node src/tests/eletest.js` bewaakt de uitkomst bij elke release.

## Ondergrond (onverhard en smalle paden)
Eén indeling voor app en suggesties: `wayCls` in `src/src.html` en `cls` in `recalc_surf.py` (samen aanpassen). `surface` beslist; zonder `surface` is
`tracktype=grade1` verhard, andere paden en bos- of veldwegen onverhard, voet- en fietspaden verhard. Overture heeft geen tracktype en geeft de ondergrond soms per stuk
weg (`between`): `tracktype_scan.py` haalt tracktype uit de open OSM-planeet op S3 (kopie in `/mnt/project-files/sente-routes/tracktype.npz`),
`build_graph.py` rekent per stuk. `python3 tools/routes-gen/recalc_surf.py [regio ...]` herrekent `off` en `single` van bestaande suggesties (`--dry` = enkel tonen).

## Onzekere cijfers (Jonah: "beter niet tonen dan fout")
`unk` = deel van de route waarvan de ondergrond nergens staat (`recalc_surf.py`); boven 0,3 toont de app geen percentage onverhard maar "Ondergrond deels onbekend".
`eu` = 1 als Copernicus GLO-30, een onafhankelijk radarmodel, meer dan 20% en 40 m afwijkt (`check_ele.py`); de app toont dan "±". `daily.sh` doet beide voor nieuwe gebieden.
