"""Floating point selector, separate from the two exact verifiers."""
import json,gzip,ctypes,time,sys
from itertools import groupby
from math import exp
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
base=here
sys.path.insert(0,str(here.parent))
from verify import sources

# Each row gives density multiplier, transition offset, late step, round count.
stages = {"first": (8,0,8,22), "mesh": (8,3,4,16), "standard": (16,7,4,20), "final": (0,0,0,23)}
if len(sys.argv)!=6 or sys.argv[3] not in stages:
    sys.exit('Usage: replay.py DATA NEW_DIRECTORY first|mesh|standard|final START_CURVE LIBRARY')
stage = sys.argv[3]
scale, shift, step_late, steps = stages[stage]
S=10**12
Z=16*scale
st=9091*scale+shift
first=32*Z
if stage=="final":
 Z=306
 st=173875
 first=3200*Z//102
 assert first*102==3200*Z
 scale=17
 step_late=3
lookup=sources(Path(sys.argv[1]),{})
dest=Path(sys.argv[2])
dest.mkdir(parents=True,exist_ok=False)
seed=json.loads(gzip.decompress((base/'seed.json.gz').read_bytes()))
lib=ctypes.CDLL(str(Path(sys.argv[5]).resolve()))
lib.step.restype=lib.early.restype=None

# Numeric indices from the checkpoint. Restore the original block 71 as a
# separate option after the first stage. Block 200 indexes approved upgrades.
def plan(i,k):
 if i>=532:return f'o{i-500}'
 if i==71 and k==0:return 'o71extra'
 if i==71:return 's71_0'
 if i==200:return f'n{k-2}'
 return f's{i}_{k}'

points=seed['points']
if stage!="first":
 points.extend([(71,1,d) for d in (lookup['s71_0'][0],S)])
 assert set(plan(i,k) for i,k,_ in points)==set(lookup)
plans={}
for i,k,z in seed['points']:
 plans.setdefault(i,{})[k]=lookup[plan(i,k)]
def deploy(i,k,z):
 d,w,u,p,q,a,b,c,e,*rest=plans[i][k]
 if rest:
  l=p+100
  return (i,k,z,(a+(z-l)*(rest[2]-a)/(d-l))/S,(c+(z-l)*(rest[4]-c)/(d-l))/S,w/S,u/S)
 return (i,k,z,a/S,c/S,w/S,u/S)
par=[deploy(*u) for u in seed["points"]]
nlist=np.array(par,dtype=np.float64)
A,C,W,U=nlist[:,3:].T
IDX=np.array([i for i in range(len(par)-1) if par[i][:2]==par[i+1][:2] and par[i][2]<par[i+1][2]])
left=nlist[IDX,2];right=nlist[IDX+1,2]
D=np.stack([np.r_[left,S-right],np.r_[right,S-left]],axis=1)
order=np.lexsort((-D[:,1],D[:,0]))
defs=[(par[i][0],par[i][1],b,par[i][2],par[i+1][2]) for b in [0,1] for i in IDX]
defs=[defs[i] for i in order]

def run():
 # Refine the grid near several binding support lines.
 zgrid=set(range(568*Z,1600*Z+1,step_late*scale))
 for ll,rr in [(953,956),(1104,1109),(1143,1147),(1088,1090),(982,986),(1021,1023),(1011,1013),(1045,1047)]:
  zgrid.update(range(ll*Z,rr*Z,scale))
 if stage in ("first","final"):
  zgrid.update(range(st,569*Z))
 else:
  zgrid.update(range((st//scale)*scale,569*Z,scale))
  zgrid.update(range(st,(st//scale+1)*scale))
 raw=np.array(sorted(j for j in zgrid if j>=st))
 late=raw/Z
 pos=np.r_[np.arange(first,st)/Z,late]
 m=len(late)
 coords=np.ascontiguousarray(late/3200)

 cert=json.loads(Path(sys.argv[4]).read_text())
 H=np.interp(np.r_[0,pos],np.r_[0,np.arange(32*cert["split"],cert["raw"][0])/cert["split"],np.array(cert["raw"])/cert["split"]],np.array(cert['ordinates'])/1.e15)
 X=np.r_[0,pos/3200]
 Xf=np.r_[X,1-X[-2::-1]]
 def get(H):
  F=np.r_[H,H[-2::-1]]
  pts=[]
  for i in range(len(F)):
   while len(pts)>1:
    j,k=pts[-2:]
    if (F[k]-F[j])*(Xf[i]-Xf[j])>(F[i]-F[j])*(Xf[k]-Xf[j]):break
    pts.pop()
   pts.append(i)
  I=np.array(pts)
  h=F[I];x=Xf[I]
  T=h[:-1]+(1-x[:-1])*np.diff(h)/np.diff(x)
  def query(P,m):
   a=I[np.minimum(len(T)-1,np.searchsorted(-T,-P/np.maximum(m,1e-300)))]
   return np.maximum((m*F[a]-P*Xf[a])/(1-Xf[a]),0)
  return query
 li=np.array([i for i in range(len(A)) if U[i]==0 and nlist[i,2]<S])
 levels=-np.log1p(-nlist[li,2]/S)
 for step in range(steps):
  start=time.time()
  fn=get(H)
  B=fn(A,1);E=fn(C,U);a=(A+E)/(1+W+U);b=(C+B)/(1+W+U)
  v=np.r_[a[IDX],b[IDX+1]];v2=np.r_[a[IDX+1],b[IDX]]
  d=np.ascontiguousarray(np.column_stack([D,v,np.r_[b[IDX],a[IDX+1]]-v,v2,np.r_[b[IDX+1],a[IDX]]-v2])[order])
  out=np.zeros(m);sub=np.ascontiguousarray(H[-m:]).copy()
  save=(step==steps-1)
  choices=np.full((m-1 if save else 1,512,2),-1,dtype=np.int64)
  lib.step(len(d),0,m,*[ctypes.c_void_p(i.ctypes.data) for i in (d,sub,out,choices)],0,1,ctypes.c_void_p(coords.ctypes.data))
  sub[:]+=out[:]
  lib.step(len(d),0,m-1,*[ctypes.c_void_p(i.ctypes.data) for i in (d,sub,out,choices)],int(save),0,ctypes.c_void_p(coords.ctypes.data))
  P=H.copy()
  P[-m:]=sub[:]+np.maximum(np.r_[-2,out[:-1]],np.r_[out[:-1],-2])+1e-11
  T=np.zeros(1600*Z+1)
  if stage=="final":
   # Use the same entropy tangent at 1/100 but only up to x=1/102.
   P[1]=((4605170187000000+101*10050335874000)//102+3)/10**15
  T[first]=P[1]
  T[st]=P[-m]
  pick=np.zeros((st-first),dtype=np.int32)
  v=np.ascontiguousarray(a[li]);w=np.ascontiguousarray(b[li])
  lib.early(*[ctypes.c_void_p(i.ctypes.data) for i in (v,w,levels)],3200*Z,first,st,len(li),ctypes.c_void_p(T.ctypes.data),ctypes.c_void_p(pick.ctypes.data))
  ch=li[pick]
  P[1:2+(st-first)]=T[first:st+1]
  print(st,step,exp(2*P[-1]),np.max(P-H),np.min(P-H),P[-m],round(time.time()-start,3),flush=True)
  H=P.copy()
 return H,ch,choices,raw

H,ch,gr,raw=run()
ys=list(map(round,H*10**15))
early=[plan(*par[ix][:2]) for ix in ch]
out=[];props={}
for line in gr:
 l=0;row=[]
 for n,R in line:
  if n<0:break
  i,k,b,z,t=defs[n];L,R=(S-t,int(R)) if b else (z,int(R))
  assert L<=l<R
  pp=plan(i,k)
  row.append((pp,b,R))
  l=R
  props[pp]=plans[i][k]
 assert l==S
 out.append(row)
for ix in ch:
 i,k=par[ix][:2];props[plan(i,k)]=plans[i][k]

# Consecutive uses of one oriented offer can be joined. The exact
# verifiers test both ends of every merged interval again.
out=[[list(v)[-1] for _,v in groupby(row,key=lambda e:e[:2])] for row in out]
def write(name,obj):
    (dest/name).write_text(json.dumps(obj,separators=(',',':')).replace('],[','],\n[')+'\n')
write('curve.json',dict(split=Z,ordinates=ys,early=early,raw=list(map(int,raw)),late=out))
(dest/'offers.json').write_text(json.dumps(dict(sorted(props.items())),separators=(',',':')).replace('],"','],\n"')+'\n')
print('Candidate written to',dest)
