import os,json,time,urllib.request
D=((-1,-1),(-1,1),(1,-1),(1,1));O={'b':'w','w':'b'}
def sq(r,c):return r*4+c//2 if 0<=r<8 and 0<=c<8 and (r+c)%2==0 else -1
N=[[sq(i//4+d[0],2*(i%4)+(i//4&1)+d[1]) for d in D] for i in range(32)]
M=30000;B=10000;T={};nodes=0
def gen(b,s):
 a=list(b);out=[]
 def rec(i,p):
  c=a[i];ds=range(4) if c.isupper() else ((2,3) if c=='b' else (0,1));hit=0
  for z in ds:
   j=N[i][z]
   if j<0 or a[j]=='.' or a[j].lower()==c.lower():continue
   k=N[j][z]
   if k<0 or a[k]!='.':continue
   hit=1;e=a[j];a[i]=a[j]='.';a[k]=c
   if c.islower() and k//4==(7 if c=='b' else 0):a[k]=c.upper();out.append(tuple(p+[k]))
   else:rec(k,p+[k])
   a[i]=c;a[j]=e;a[k]='.'
  if not hit and len(p)>1:out.append(tuple(p))
 for i,c in enumerate(a):
  if c.lower()==s:rec(i,[i])
 if out:return out
 for i,c in enumerate(a):
  if c.lower()==s:
   ds=range(4) if c.isupper() else ((2,3) if s=='b' else (0,1))
   for z in ds:
    j=N[i][z]
    if j>=0 and a[j]=='.':out.append((i,j))
 return out
def play(b,m):
 a=list(b);c=a[m[0]]
 for x,y in zip(m,m[1:]):
  if abs(y//4-x//4)==2:a[[j for j in N[x] if j>=0 and j in N[y]][0]]='.'
  a[x]='.'
  if c.islower() and y//4==(7 if c=='b' else 0):c=c.upper()
  a[y]=c
 return ''.join(a)
def ev(b,s):
 v=0
 for i,c in enumerate(b):
  if c=='.':continue
  r=i//4;x=2*(i%4)+(r&1);z=1 if c.lower()=='b' else -1
  if c.islower():
   adv=r if z==1 else 7-r;q=100+adv*6+max(0,adv-4)*10+(10 if adv==0 else 0)
  else:q=300+(7-abs(3-r)-abs(3-x))*3
  ds=range(4) if c.isupper() else ((2,3) if z==1 else (0,1))
  v+=z*(q+2*sum(N[i][k]>=0 and b[N[i][k]]=='.' for k in ds))
 return v if s=='b' else -v
def qs(b,s,l,a,z,p):
 global nodes
 nodes+=1
 if nodes>B:raise StopIteration
 if l<=0:return 0
 ms=gen(b,s)
 if not ms:return -M+p
 if abs(ms[0][1]//4-ms[0][0]//4)<2:return ev(b,s)
 ms.sort(key=len,reverse=True);v=-M
 for m in ms:
  x=-qs(play(b,m),O[s],l-1,-z,-a,p+1)
  if x>v:v=x
  if x>a:a=x
  if a>=z:break
 return v
def ab(b,s,n,l,d,a,z,p):
 global nodes
 nodes+=1
 if nodes>B:raise StopIteration
 if n>=40 or l<=0:return 0,None
 if d==0:return qs(b,s,l,a,z,p),None
 k=(b,s,n,l);t=T.get(k);oa=a;oz=z;tm=None
 if t:
  td,v,f,tm=t
  if td>=d:
   if f==0:return v,tm
   if f>0:a=max(a,v)
   else:z=min(z,v)
   if a>=z:return v,tm
 ms=gen(b,s)
 if not ms:return -M+p,None
 ms.sort(key=lambda m:(m!=tm,-abs(m[1]//4-m[0]//4)))
 v=-M;bm=ms[0]
 for m in ms:
  cap=abs(m[1]//4-m[0]//4)==2;x=-ab(play(b,m),O[s],0 if cap else n+1,l-1,d-1,-z,-a,p+1)[0]
  if x>v:v=x;bm=m
  if x>a:a=x
  if a>=z:break
 T[k]=(d,v,(v>=oz)-(v<=oa),bm)
 return v,bm
def choose(b,s,n,l):
 global nodes,T
 nodes=0;T={};ms=gen(b,s)
 if not ms:return None
 best=ms[0]
 for d in range(1,30):
  try:
   v,m=ab(b,s,n,l,d,-M,M,0)
   if m:best=m
  except StopIteration:break
 return best
NAMES=[chr(97+2*(i%4)+(i//4&1))+str(i//4+1) for i in range(32)]
def note(m):return ''.join(NAMES[i] for i in m)
def game():return post('/game',{})
def post(path,obj):
 try:
  u=os.environ['MAKEFUN_ENV_URL'].rstrip('/')+path
  q=urllib.request.Request(u,json.dumps(obj).encode(),{'Content-Type':'application/json'})
  return json.loads(urllib.request.urlopen(q,timeout=10).read() or b'{}')
 except Exception:return {}
def main():
 if not os.environ.get('MAKEFUN_ENV_URL'):return
 d=post('/game',{})
 while d:
  if d.get('status')=='over':
   if d.get('next_game') is None:return
   d=post('/game',{});continue
  if d.get('status')!='your_move':time.sleep(0.01);d=post('/game',{});continue
  try:
   b,s,n=d['position'].split();n=int(n);l=400-int(d.get('plies',0))
   if len(b)!=32 or s not in O:raise ValueError
   lm=d.get('legal_moves') or []
   if isinstance(lm,str):lm=lm.split()
   lm={x for x in lm if isinstance(x,str)}
   m=choose(b,s,n,l)
   if not m or note(m) not in lm:m=next((x for x in gen(b,s) if note(x) in lm),None)
   if m:post('/move',{'game':d['game'],'move':note(m)})
   else:post('/resign',{'game':d['game']})
  except Exception:post('/resign',{'game':d['game']})
  d=post('/game',{})
if __name__=='__main__':main()
