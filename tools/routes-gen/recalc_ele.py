# Herrekent de hoogtemeters (e) van alle Sente-suggesties met dezelfde methode als de app (eleCalc in src/src.html):
# open terreinmodel zoom 12, punt om de 20 m, gemiddelde over 140 m, klim telt vanaf 2 m. Gebruik: python3 tools/routes-gen/recalc_ele.py [regio ...]
import json,math,os,sys,glob,io,urllib.request,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));CACHE=os.environ.get("DEMCACHE","/tmp/dem12");Z=12;N=2**Z*256
os.makedirs(CACHE,exist_ok=True)
def dec(p):
  o=[];v=[0,0,0];i=0
  while i<len(p):
    for k in range(3):
      r=s=0
      while True:
        b=ord(p[i])-63;i+=1;r|=(b&31)<<s;s+=5
        if b<32:break
      v[k]+=~(r>>1) if r&1 else r>>1
    o.append((v[0]/1e5,v[1]/1e5,v[2]))
  return o
def grid(t,step=20):
  P=np.array([q[:2] for q in t],float);r=np.radians(P);h=np.sin(np.diff(r[:,0])/2)**2+np.cos(r[:-1,0])*np.cos(r[1:,0])*np.sin(np.diff(r[:,1])/2)**2
  c=np.r_[0,np.cumsum(12742000*np.arcsin(np.sqrt(h)))];S=np.linspace(0,c[-1],max(2,int(c[-1]/step)+1));return np.interp(S,c,P[:,0]),np.interp(S,c,P[:,1])
def xy(la,lo):
  r=np.radians(la);return (lo+180)/360*N-.5,(1-np.log(np.tan(r)+1/np.cos(r))/math.pi)/2*N-.5
def get(k):
  f=f"{CACHE}/{k[0]}_{k[1]}.png"
  if os.path.exists(f):return
  for a in range(4):
    try:
      d=urllib.request.urlopen(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{k[0]}/{k[1]}.png",timeout=30).read();open(f+".t","wb").write(d);os.replace(f+".t",f);return
    except Exception as e:err=e
  raise err
def tiles(X,Y):
  x=np.floor(X).astype(int);y=np.floor(Y).astype(int);return set((int(a),int(b)) for i in(0,1) for j in(0,1) for a,b in zip((x+i)>>8,(y+j)>>8))
def sample(X,Y,C):
  x=np.floor(X).astype(int);y=np.floor(Y).astype(int);a=X-x;b=Y-y;o=np.zeros(len(X))
  for i,j,w in((0,0,(1-a)*(1-b)),(1,0,a*(1-b)),(0,1,(1-a)*b),(1,1,a*b)):o+=w*np.array([C[p>>8,q>>8][q&255,p&255] for p,q in zip(x+i,y+j)])
  return o
def gain(z,k=7,th=2):
  s=np.convolve(np.pad(z,k//2,mode="edge"),np.ones(k)/k,mode="valid");u=0;r=s[0]
  for v in s:
    if v-r>th:u+=v-r;r=v
    elif r-v>th:r=v
  return int(round(u))
def one(f):
  R=json.load(open(f));G=[xy(*grid(dec(r["p"]) if "p" in r else r["trk"])) for r in R];T=set().union(*[tiles(*g) for g in G]) if G else set()
  with ThreadPoolExecutor(16) as ex:list(ex.map(get,T))
  C={}
  for k in T:
    a=np.asarray(Image.open(f"{CACHE}/{k[0]}_{k[1]}.png").convert("RGB")).astype(np.float64);C[k]=a[:,:,0]*256+a[:,:,1]+a[:,:,2]/256-32768
  q=[]
  for r,g in zip(R,G):
    n=gain(sample(*g,C));q.append(n/max(1,r["e"]));r["e"]=n
  json.dump(R,open(f,"w"),ensure_ascii=False,separators=(",",":"));return os.path.basename(f),len(R),q
if __name__=="__main__":
  a=sys.argv[1:];F=[f"{ROOT}/sug.json"]+sorted(glob.glob(f"{ROOT}/sug/*.json"));F=[f for f in F if not f.endswith("index.json") and (not a or os.path.basename(f)[:-5] in a or (f.endswith("/sug.json") and "ardennen" in a))]
  allq=[]
  for f in F:
    n,k,q=one(f);allq+=q;print(n,k,"mediaan nieuw/oud %.2f"%np.median(q),flush=True)
  print("totaal",len(allq),"routes, mediaan %.3f, 5%%-95%% %.2f-%.2f"%(np.median(allq),*np.percentile(allq,[5,95])))
