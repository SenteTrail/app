# Wat in de Alpen, op de Balkan of in het hoge noorden anders is dan hier, bij elke route zetten. Bron: streek.json (gemeten, zie de uitleg daarin).
# - ld: alle landen waar een route over de grens komt (voor de noodnummers), het langste stuk eerst; c wordt rechtgezet als de route niet in dat land ligt
# - safe.warn: grens met paspoortcontrole, landmijnen in Bosnië, skipiste, winterpad, vallende stenen, lange tunnel, getij, meer dat soms vol staat
# - routes die er niet horen (weg) komen in qc_report.json, qc_apply.py houdt ze er dan ook later uit
# Mag telkens opnieuw draaien. Gebruik: python3 streek_apply.py <repo-root>, daarna qc_apply.py en mkindex_repo.py
import json,os,re,sys
ROOT=sys.argv[1];H=os.path.dirname(os.path.abspath(__file__));S=json.load(open(f"{H}/streek.json"));Q=json.load(open(f"{H}/qc_report.json"))
C=dict(FR='Frankrijk',DE='Duitsland',NL='Nederland',ES='Spanje',IT='Italië',BE='België',CH='Zwitserland',AT='Oostenrijk',NO='Noorwegen',GB='Verenigd Koninkrijk',SE='Zweden',SI='Slovenië',CZ='Tsjechië',DK='Denemarken',PL='Polen',FI='Finland',HU='Hongarije',SK='Slowakije',PT='Portugal',GR='Griekenland',RO='Roemenië',BG='Bulgarije',HR='Kroatië',LT='Litouwen',LU='Luxemburg',ME='Montenegro',EE='Estland',IS='IJsland',RS='Servië',LV='Letland',AL='Albanië',AD='Andorra',IE='Ierland',BA='Bosnië',MK='Noord-Macedonië',XK='Kosovo',LI='Liechtenstein',UA='Oekraïne')
CONTROLE={'BA','RS','ME','MK','AL','XK','UA'} # geen vrij verkeer: aan deze grenzen is er paspoortcontrole
PRE=("Over de grens met ","Vlak langs de grens met ","In Bosnië liggen nog landmijnen","Skipiste over ","Winterpad over ","Vallende stenen of aardverschuivingen","Tunnel van ","Strook die onder water","Door een meer dat")
def km(v):return str(v).rstrip('0').rstrip('.') if v%1==0 else str(v)
def teksten(o,c):
  t=[];l=o.get('land',[])
  for b in l:
    if C.get(b)==c or len(l)<2:continue
    if b=='UA':t.append("Vlak langs de grens met Oekraïne: blijf op het gemarkeerde pad en neem je paspoort mee")
    elif b in CONTROLE or any(C.get(x)==c and x in CONTROLE for x in l):t.append(f"Over de grens met {C[b]}: neem je paspoort mee en vraag vooraf na of je hier te voet mag oversteken")
  if 'BA' in l:t.append("In Bosnië liggen nog landmijnen: blijf altijd op het gemarkeerde pad")
  if 'winter' in o:t.append(f"Winterpad over {km(o['winter'])} km: zonder sneeuw is er vaak geen spoor en is het er drassig")
  if 'getij' in o:t.append(f"Strook die onder water kan lopen over {km(o['getij'])} km: kijk vooraf naar het getij")
  if 'droogmeer' in o:t.append(f"Door een meer dat soms vol staat over {km(o['droogmeer'])} km: kijk ter plaatse of je erdoor kan")
  if 'steen' in o:t.append(f"Vallende stenen of aardverschuivingen over {km(o['steen'])} km: loop door en stop er niet")
  if 'ski' in o:t.append(f"Skipiste over {km(o['ski'])} km: in het skiseizoen vaak verboden en gevaarlijk, ook 's avonds")
  if 'tunnel' in o:t.append(f"Tunnel van {km(o['tunnel'])} km: neem een lamp mee, de gps valt daar weg")
  return t
weg=0
for f in ["sug.json"]+["sug/"+x for x in sorted(os.listdir(f"{ROOT}/sug")) if x.endswith(".json") and x!="index.json"]:
  p=f"{ROOT}/{f}";ruw=open(p).read();A=json.loads(ruw);reg="ardennen" if f=="sug.json" else f[4:-5];oud=json.dumps(A)
  for r in A:
    if r["id"] in S["weg"]:
      L=Q.setdefault(reg,dict(checked=len(A),removed=[]))["removed"];why,m=S["weg"][r["id"]]
      if not any(x["id"]==r["id"] for x in L):L.append(dict(id=r["id"],n=r["n"],why=why,m=m));weg+=1
    o=S["routes"].get(r["id"],{});l=[C[x] for x in o.get("land",[]) if x in C];r.pop("ld",None)
    if l and r["c"] not in l:r["c"]=l[0]
    if len(l)>1:r["ld"]=sorted(l,key=lambda x:x!=r["c"])
    if not isinstance(r.get("safe"),dict):continue
    w=[x for x in r["safe"].get("warn") or [] if not str(x[1]).startswith(PRE)]+[[0,t] for t in teksten(o,r["c"])]
    if w!=(r["safe"].get("warn") or []):r["safe"]["warn"]=w
  if json.dumps(A)!=oud:open(p,"w").write(json.dumps(A,ensure_ascii=False,separators=(",",":"))+("\n" if ruw.endswith("\n") else ""))
json.dump(Q,open(f"{H}/qc_report.json","w"),ensure_ascii=False,indent=0);print("uit te halen:",weg)
