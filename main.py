import json,os,sys,urllib.request
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
F="abcdefgh"
# neighbour table: dirs 0,1 up (black fwd), 2,3 down
NB=[];LD=[]
for i in range(32):
 r=i//4;f=(i%4)*2+(r&1);n=[]
 for df,dr in ((-1,1),(1,1),(-1,-1),(1,-1)):
  g,h=f+df,r+dr
  n.append(h*4+(g-(h&1))//2 if 0<=g<8 and 0<=h<8 else -1)
 NB.append(tuple(n))
LD=[tuple(NB[j][d] if j>=0 else -1 for d,j in enumerate(NB[i])) for i in range(32)]
def sq(s):return (int(s[1])-1)*4+((ord(s[0])-97)-((int(s[1])-1)&1))//2
def nm(i):
 r=i//4;return F[(i%4)*2+(r&1)]+str(r+1)
def mid(a,c):
 ar,ac=a//4,c//4;af=(a%4)*2+(ar&1);cf=(c%4)*2+(ac&1)
 r=(ar+ac)//2;f=(af+cf)//2;return r*4+(f-(r&1))//2
def cap(b,i,pc,path,taken,out):
 mv=False
 for d in ((0,1) if pc==1 else (2,3) if pc==-1 else (0,1,2,3)):
  j=NB[i][d]
  if j<0:continue
  q=b[j]
  if q and q*pc<0:
   k=LD[i][d]
   if k>=0 and not b[k]:
    r=k//4
    if (pc==1 and r==7) or (pc==-1 and r==0):
     out.append((path+(k,),taken+(j,)));mv=True;continue
    b[j]=0;b[i]=0;b[k]=pc
    cap(b,k,pc,path+(k,),taken+(j,),out)
    b[j]=q;b[i]=pc;b[k]=0;mv=True
 if not mv and taken:out.append((path,taken))
def gen(b,s):
 caps=[];qui=[]
 for i,p in enumerate(b):
  if p*s>0:
   ds=(0,1) if p==1 else (2,3) if p==-1 else (0,1,2,3)
   c=[]
   cap(b,i,p,(i,),(),c)
   if c:
    for path,taken in c:caps.append((len(taken),path,taken))
   else:
    for d in ds:
     j=NB[i][d]
     if j>=0 and not b[j]:qui.append((0,(i,j),()))
 return caps or qui
def apply(b,path,taken):
 c=b[:];pc=c[path[0]];c[path[0]]=0
 for j in taken:c[j]=0
 e=path[-1];r=e//4
 if pc==1 and r==7:pc=2
 if pc==-1 and r==0:pc=-2
 c[e]=pc;return c
def evl(b,s):
 t=0
 for i,p in enumerate(b):
  if p:
   r=i//4;f=(i%4)*2+(r&1);a=abs(p)
   if a==1:
    v=100+((r if p>0 else 7-r))*7+(6-abs(2*f-7))
    if (p>0 and r==0) or (p<0 and r==7):v+=8
   else:v=170+(6-abs(2*f-7))+(6-abs(2*r-7))
   t+=v if p>0 else -v
 return t*s
TT={};N=0;BUD=10000
def srch(b,s,d,nc,a,be):
 global N;N+=1
 if nc>=40:return 0
 key=(tuple(b),s,nc)
 e=TT.get(key)
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>=be:return e[1]
  if e[2]==2 and e[1]<=a:return e[1]
 mv=gen(b,s)
 if not mv:return -100000
 if d<=0 and not mv[0][0]:return evl(b,s)
 best=-10**9;bm=None;fl=2;tm=e[3] if e else None
 for _,path,taken in sorted(mv,key=lambda m:(m[1]!=tm,-m[0])):
  v=-srch(apply(b,path,taken),-s,d-1 if d>0 else 0,0 if taken else nc+1,-be,-a)
  if v>best:best=v;bm=path
  if v>a:a=v;fl=0
  if a>=be:fl=1;break
 TT[key]=(d,best,fl,bm)
 return best
def post(p,body):
 q=urllib.request.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(q) as r:return json.load(r)
 except urllib.error.HTTPError as e:sys.exit(f"{p}: HTTP {e.code}")
def choose(g):
 global N
 pos=g["position"];b=[0]*32
 mp={"b":1,"B":2,"w":-1,"W":-2,".":0}
 for i,ch in enumerate(pos.split()[0]):b[i]=mp[ch]
 s=1 if g["colour"]=="black" else -1
 nc=int(pos.split()[2])
 legal=g["legal_moves"]
 if len(legal)==1:return legal[0]
 moves=[]
 for m in legal:
  path=tuple(sq(m[i:i+2]) for i in range(0,len(m),2))
  taken=tuple(mid(a,c) for a,c in zip(path,path[1:]) if abs(c//4-a//4)==2)
  moves.append((len(taken),path,taken))
 best=None;N=0;prev={}
 for d in range(1,9):
  bb=None;bv=-10**9;sc={}
  for _,path,taken in sorted(moves,key=lambda m:(-prev.get(m[1],0),-m[0])):
   v=-srch(apply(b,path,taken),-s,d-1,0 if taken else nc+1,-10**9,-bv)
   sc[path]=v
   if v>bv:bv=v;bb=path
  if bb is not None:best=bb;prev=sc
  if N>BUD:break
 return "".join(nm(i) for i in best)
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g)})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
