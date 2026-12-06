import os,json,urllib.request as ur
R=[i//4 for i in range(32)]
C=[2*(i%4)+(i//4&1) for i in range(32)]
MP={(R[i],C[i]):i for i in range(32)}
DR=((-1,-1),(-1,1),(1,-1),(1,1))
NB=[[MP.get((R[i]+a,C[i]+b),-1) for a,b in DR] for i in range(32)]
JM=[[MP.get((R[i]+2*a,C[i]+2*b),-1) for a,b in DR] for i in range(32)]
FOE={'b':'w','w':'b'}
INF=10**9
BUD=10000
nd=0
TT={}
def ds(p):
 if p.isupper():return (0,1,2,3)
 return (2,3) if p=='b' else (0,1)
def caps(a,i,p,out):
 c=a[i];hit=False
 for d in ds(c):
  m=NB[i][d]
  if m<0 or a[m]=='.' or a[m].lower()==c.lower():continue
  l=JM[i][d]
  if l<0 or a[l]!='.':continue
  hit=True;e=a[m];a[i]='.';a[m]='.';a[l]=c
  if c.islower() and R[l]==(7 if c=='b' else 0):
   a[l]=c.upper();out.append(tuple(p+[l]))
  else:caps(a,l,p+[l],out)
  a[i]=c;a[m]=e;a[l]='.'
 if not hit and len(p)>1:out.append(tuple(p))
def gen(b,s):
 a=list(b);out=[]
 for i in range(32):
  if a[i]!='.' and a[i].lower()==s:caps(a,i,[i],out)
 if out:return out
 for i in range(32):
  c=a[i]
  if c=='.' or c.lower()!=s:continue
  for d in ds(c):
   j=NB[i][d]
   if j>=0 and a[j]=='.':out.append((i,j))
 return out
def ic(m):return abs(R[m[1]]-R[m[0]])==2
def play(b,m):
 a=list(b);c=a[m[0]]
 for x,y in zip(m,m[1:]):
  if abs(R[y]-R[x])==2:a[MP[((R[x]+R[y])//2,(C[x]+C[y])//2)]]='.'
  a[x]='.'
  if c.islower() and R[y]==(7 if c=='b' else 0):c=c.upper()
  a[y]=c
 return ''.join(a)
def evl(b,s):
 v=0
 for i in range(32):
  c=b[i]
  if c=='.':continue
  sg=1 if c.lower()=='b' else -1
  if c.islower():
   adv=R[i] if sg>0 else 7-R[i]
   q=100+7*adv+(12 if adv>=5 else 0)+(14 if adv==0 else 0)
  else:
   q=300+4*(7-abs(3-R[i])-abs(3-C[i]))
  v+=sg*(q+3*sum(1 for d in ds(c) if NB[i][d]>=0 and b[NB[i][d]]=='.'))
 return v if s=='b' else -v
def qs(b,s,al,be,ply):
 global nd
 nd+=1
 if nd>BUD:raise StopIteration
 ms=gen(b,s)
 if not ms:return -INF+ply
 if not ic(ms[0]):return evl(b,s)
 best=-INF
 ms.sort(key=len,reverse=True)
 for m in ms:
  x=-qs(play(b,m),FOE[s],-be,-al,ply+1)
  if x>best:best=x
  if x>al:al=x
  if al>=be:break
 return best
def ab(b,s,nc,left,dep,al,be,ply):
 global nd
 nd+=1
 if nd>BUD:raise StopIteration
 if nc>=40 or left<=0:return 0,None
 if dep==0:return qs(b,s,al,be,ply),None
 key=(b,s,nc,left)
 ent=TT.get(key);tm=None
 if ent:
  td,tv,tm=ent
  if td>=dep:return tv,tm
 ms=gen(b,s)
 if not ms:return -INF+ply,None
 ms.sort(key=lambda m:(m!=tm,not ic(m),-len(m)))
 best=-INF;bm=ms[0]
 for m in ms:
  x=-ab(play(b,m),FOE[s],0 if ic(m) else nc+1,left-1,dep-1,-be,-al,ply+1)[0]
  if x>best:best=x;bm=m
  if x>al:al=x
  if al>=be:break
 TT[key]=(dep,best,bm)
 return best,bm
def choose(b,s,nc,left):
 global nd,TT
 nd=0;TT={}
 ms=gen(b,s)
 if not ms:return None
 best=ms[0]
 for dep in range(1,30):
  try:
   v,m=ab(b,s,nc,left,dep,-INF,INF,0)
   if m is not None:best=m
  except StopIteration:
   break
 return best
NM=[chr(97+C[i])+str(R[i]+1) for i in range(32)]
def note(m):return ''.join(NM[i] for i in m)
def post(path,obj):
 try:
  u=os.environ['MAKEFUN_ENV_URL'].rstrip('/')+path
  q=ur.Request(u,json.dumps(obj).encode(),{'Content-Type':'application/json'})
  return json.loads(ur.urlopen(q,timeout=10).read() or b'{}')
 except Exception:
  return {}
def main():
 if not os.environ.get('MAKEFUN_ENV_URL'):return
 d=post('/game',{})
 while d:
  st=d.get('status')
  if st=='over':
   if d.get('next_game') is None:return
   d=post('/game',{});continue
  if st!='your_move':
   d=post('/game',{});continue
  try:
   b,s,n=d['position'].split();n=int(n)
   left=400-int(d.get('plies',0))
   lm=d.get('legal_moves') or []
   if isinstance(lm,str):lm=lm.split()
   legal={x for x in lm if isinstance(x,str)}
   m=choose(b,s,n,left)
   if m is None or note(m) not in legal:
    m=next((x for x in gen(b,s) if note(x) in legal),None)
   if m:post('/move',{'game':d['game'],'move':note(m)})
   else:post('/resign',{'game':d['game']})
  except Exception:
   post('/resign',{'game':d.get('game')})
  d=post('/game',{})
if __name__=='__main__':main()
