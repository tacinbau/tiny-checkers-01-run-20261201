import os,json,urllib.request as u
U=os.environ['MAKEFUN_ENV_URL']
def post(p,b):
 try:
  r=u.urlopen(u.Request(U+p,data=json.dumps(b).encode(),headers={'Content-Type':'application/json'}),timeout=30)
  return json.load(r)
 except Exception as e:
  try:return json.load(e)
  except Exception:return {}
S=[-1]*128;J=[-1]*128
for q in range(32):
 r=q//4;f=q%4*2+(r&1)
 for d in range(4):
  dr=(1,1,-1,-1)[d];df=(-1,1,-1,1)[d]
  a,b=r+dr,f+df
  if 0<=a<8 and 0<=b<8:S[q*4+d]=a*4+b//2
  a,b=r+2*dr,f+2*df
  if 0<=a<8 and 0<=b<8:J[q*4+d]=a*4+b//2
def ds(p):return (0,1,2,3) if p%2==0 else ((0,1) if p==1 else (2,3))
def jm(B,q,p,pa,ca):
 o=[]
 for d in ds(p):
  m=S[q*4+d];t=J[q*4+d]
  if m>=0 and t>=0 and B[m] and (B[m]-1)//2!=(p-1)//2 and not B[t]:
   C=B[:];C[q]=0;C[m]=0;n=p+1 if (p==1 and t>=28) or (p==3 and t<4) else p;C[t]=n
   if n!=p:o.append((pa+(t,),ca+(m,)))
   else:
    s=jm(C,t,n,pa+(t,),ca+(m,));o+=s if s else [(pa+(t,),ca+(m,))]
 return o
def gen(B,s):
 c=[]
 for q,p in enumerate(B):
  if p and (p-1)//2==s:c+=jm(B,q,p,(q,),())
 if c:return c
 m=[]
 for q,p in enumerate(B):
  if p and (p-1)//2==s:
   for d in ds(p):
    t=S[q*4+d]
    if t>=0 and not B[t]:m.append(((q,t),()))
 return m
def ev(B,s):
 v=0;n=0
 for q,p in enumerate(B):
  if p:
   n+=1;r=q//4;f=q%4*2+(r&1);o=(p-1)//2==s
   if p%2:
    a=r if p<3 else 7-r
    x=100+4*a+(3 if 3<=f<=4 else 0)+(6 if (p==1 and r==0) or (p==3 and r==7) else 0)
   else:x=175+(4 if 2<=f<=5 and 2<=r<=5 else 0)
   v+=x if o else -x
 if n<9:v+=v//2
 return v
def ap(B,m):
 C=B[:];p=C[m[0][0]];C[m[0][0]]=0
 for c in m[1]:C[c]=0
 f=m[0][-1];C[f]=p+1 if (p==1 and f>=28) or (p==3 and f<4) else p
 return C
def sc(B,m):
 v=0
 for c in m[1]:v+=100 if B[c]%2 else 175
 f=m[0][-1];p=B[m[0][0]]
 if (p==1 and f>=28) or (p==3 and f<4):v+=50
 return v
class Cap(Exception):pass
N=[0];CAP=45000;T={}
def qs(B,s,a,b,pl):
 N[0]+=1
 if N[0]>CAP:raise Cap
 v=ev(B,s)
 if v>=b:return b
 if v>a:a=v
 ms=gen(B,s)
 if not ms:return -10000+pl
 if not ms[0][1]:return a
 for m in ms:
  v=-qs(ap(B,m),1-s,-b,-a,pl+1)
  if v>=b:return b
  if v>a:a=v
 return a
def sr(B,s,d,a,b,pl):
 N[0]+=1
 if N[0]>CAP:raise Cap
 k=bytes(B)+bytes((s,));e=T.get(k);o=a;bm=None
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>=b:return e[1]
  if e[2]==2 and e[1]<=a:return e[1]
  bm=e[3]
 ms=gen(B,s)
 if not ms:return -10000+pl
 if d<=0:return qs(B,s,a,b,pl)
 ms.sort(key=lambda m:(m!=bm,-sc(B,m)))
 for m in ms:
  v=-sr(ap(B,m),1-s,d-1,-b,-a,pl+1)
  if v>=b:T[k]=(d,v,1,m);return v
  if v>a:a=v;bm=m
 T[k]=(d,a,0 if a>o else 2,bm);return a
def root(B,s):
 best=None;N[0]=0
 if len(T)>200000:T.clear()
 for d in (2,4,6,8):
  try:
   ms=gen(B,s)
   if not ms:return None
   ms.sort(key=lambda m:-sc(B,m))
   a=-10**9;bm=None;bv=-10**9
   for m in ms:
    v=-sr(ap(B,m),1-s,d-1,-10**9,-a,1)
    if v>bv:bv=v;bm=m
    if v>a:a=v
   best=bm
  except Cap:break
 return best
def nm(q):return chr(97+q%4*2+(q//4&1))+str(q//4+1)
def choose(g):
 p=g['position'];B=['.bBwW'.index(c) for c in p[:32]]
 s=0 if p[33]=='b' else 1
 lm=g.get('legal_moves') or []
 if len(lm)==1:return lm[0]
 m=root(B,s)
 if m is None:return lm[0]
 t=''.join(nm(q) for q in m[0])
 return t if t in lm else lm[0]
if __name__=='__main__':
 while 1:
  g=post('/game',{})
  if not g or g.get('status')=='done':break
  while g.get('status')=='your_move':
   g=post('/move',{'game':g['game'],'move':choose(g)})
   if not g:break
