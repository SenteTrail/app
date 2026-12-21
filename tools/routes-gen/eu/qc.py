# Kwaliteitscontrole Sente-suggesties (Jonah 21/12: "beter niet tonen dan fout").
# Per gebied: Overture land_use (militair terrein, schietterrein, gevarenzone, strikt natuurreservaat) en land (gletsjers).
# Een route die er meer dan 100 m (gletsjer: 50 m) door loopt, gaat eruit. Schrijft tools/routes-gen/eu/qc_report.json.
# Gebruik: python3 qc.py <repo-root> [gebied ...]
import json,os,sys,math,subprocess,shapely,numpy as np
import pyarrow.parquet as pq
from shapely import STRtree
ROOT=sys.argv[1];ONLY=sys.argv[2:]
HERE=os.path.dirname(os.path.abspath(__file__))
IX=json.load(open(f"{ROOT}/sug/index.json"))
BAD_LU={("military",None):"militair terrein",("protected","strict_nature_reserve"):"strikt natuurreservaat (geen toegang)"}
def dec(p):
  o=[];v=[0,0,0];i=0
  while i<len(p):
    for k in range(3):
      sh=0;r=0
      while True:
        b=ord(p[i])-63;i+=1;r|=(b&31)<<sh;sh+=5
        if b<32:break
      v[k]+=~(r>>1) if r&1 else r>>1
    o.append((v[1]/1e5,v[0]/1e5))
  return o
def dense(t,step=20):
  out=[]
  for a,b in zip(t,t[1:]):
    d=math.hypot((b[0]-a[0])*111320*math.cos(math.radians(a[1])),(b[1]-a[1])*110540);n=max(1,int(d/step))
    out+=[(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n,d/n) for k in range(n)]
  return out
def fetch(reg,bb):
  d=f"/tmp/qc/{reg}";os.makedirs(d,exist_ok=True);env=dict(os.environ,BBOX=",".join(map(str,bb)),AWS_CA_BUNDLE="/root/.ccr/ca-bundle.crt")
  for th,ty,cols,f in(("base","land_use","subtype,class,geometry","lu.parquet"),("base","land","class,geometry","la.parquet")):
    if not os.path.exists(f"{d}/{f}"):subprocess.run(["python3",f"{HERE}/ovx.py",th,ty,cols,f"{d}/{f}"],env=env,check=True,capture_output=True)
  G=[];W=[]
  for r in pq.read_table(f"{d}/lu.parquet").to_pylist():
    why="militair terrein" if r["subtype"]=="military" and r["class"] not in("barracks","airfield","office","naval_base") else "strikt natuurreservaat (geen toegang)" if r["class"]=="strict_nature_reserve" else None
    if why:
      g=shapely.from_wkb(r["geometry"])
      if g.geom_type in("Polygon","MultiPolygon"):G.append(g);W.append((why,100))
  for r in pq.read_table(f"{d}/la.parquet").to_pylist():
    if r["class"]=="glacier":
      g=shapely.from_wkb(r["geometry"])
      if g.geom_type in("Polygon","MultiPolygon"):G.append(g);W.append(("gletsjer",50))
  return G,W
rep=json.load(open(f"{HERE}/qc_report.json")) if os.path.exists(f"{HERE}/qc_report.json") else {}
for x in IX:
  reg=x["id"]
  if ONLY and reg not in ONLY:continue
  if not ONLY and reg in rep:continue
  f=f"{ROOT}/sug.json" if reg=="ardennen" else f"{ROOT}/sug/{reg}.json"
  R=json.load(open(f));
  if not R:continue
  T={r["id"]:dec(r["p"]) for r in R if "p" in r}
  allp=[p for t in T.values() for p in t];bb=[min(p[0] for p in allp)-.01,min(p[1] for p in allp)-.01,max(p[0] for p in allp)+.01,max(p[1] for p in allp)+.01]
  try:G,W=fetch(reg,bb)
  except Exception as e:print("fetch fout",reg,e,flush=True);continue
  tree=STRtree(G) if G else None;keep=[];out=[]
  for r in R:
    t=T.get(r["id"]);bad=None
    if t and tree is not None:
      D=dense(t);pts=shapely.points([(p[0],p[1]) for p in D]);ln=np.array([p[2] for p in D])
      pi,gi=tree.query(pts,predicate="within")
      if len(pi):
        acc={}
        for a,b in zip(pi,gi):acc.setdefault(W[b][0],{}).setdefault(a,ln[a])
        for why,m in acc.items():
          L=sum(m.values());lim=dict(W)[why] if False else (50 if why=="gletsjer" else 100)
          if L>=lim:bad=(why,round(L));break
    if bad:out.append(dict(id=r["id"],n=r["n"],why=bad[0],m=bad[1]))
    else:keep.append(r)
  rep[reg]=dict(checked=len(R),removed=out)
  if out:json.dump(keep,open(f,"w"),ensure_ascii=False,separators=(",",":"))
  print(reg,len(R),"weg:",len(out),[o["why"] for o in out][:5],flush=True)
  json.dump(rep,open(f"{HERE}/qc_report.json","w"),ensure_ascii=False,indent=0)
