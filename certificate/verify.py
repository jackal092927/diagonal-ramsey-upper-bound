"""Exact descent checks. Requires Python >= 3.10 and the three JSON files.
See README.md for the precise inputs and the optional source audit.
"""
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path
import argparse, hashlib, json, re
ROOT = Path(__file__).resolve().parent
S, R = 10**12, 10**15
def require(ok, detail='invalid certificate'):
    if not ok:
        raise ValueError(detail)

def read(name):
    return json.loads((ROOT / name).read_text('utf8'))

def sources(path, offers):
    # Reads numerical records only. No downloaded code is executed.
    for filename,digest in read('sources.json').items():
        require(hashlib.sha256((path/filename).read_bytes()).hexdigest()==digest,filename)
    lookup = {}
    for j,(i,b,_) in enumerate(json.loads((path/'outer.json').read_text())):
        lookup['o71extra' if j==536 else f'o{i}']=b
    changes = dict(tuple(map(int,s.split())) for s in (path/'reductions.tsv').read_text().splitlines())
    require(len(changes)==159)
    for i,(b,_) in enumerate(json.loads((path/'prices.json').read_text())):
        if i not in changes:continue
        for j in (5,7,11,13):
            b[j] -= changes.get(i,0)
        lookup[f'n{i}']=b
    for j in range(4,200,20):
        for line in (path/'upstream'/f'Rows{j:03d}.lean').read_text('utf8').splitlines():
            if not line.startswith('def block'): continue
            label, body = line.split(':=')
            n,*r = map(int,re.findall(r'[0-9]+',body))
            require(label.strip()==f'def block{n} : Block')
            if '.high' in body:
                require((len(r)-18)%15==0)
                rows=[r[:9],r[9:18]]+[r[z:z+15] for z in range(18,len(r),15)]
            else:
                require('.low' in body and len(r)==10)
                rows=[r[:9]]
            for k,b in enumerate(rows):
                lookup[f's{n}_{k}']=b
    # Independently compare the outer and reduced offers to the Lean ledgers.
    solo=(path/'Fine/Solo.lean').read_text('utf8').split('-- BEGIN')[1].split('-- END')[0]
    outer=[list(map(int,re.findall(r'[0-9]+',line)))[:9] for line in solo.splitlines() if line.strip()]
    require(outer==[lookup[f'o{i}'] for i in range(32,568)]+[lookup['o71extra']])
    spans=(path/'Heat/Spans.lean').read_text('utf8')
    spans=[list(map(int,re.findall(r'[0-9]+',line)))[:15] for line in spans.splitlines() if line.startswith('⟨')]
    require(spans==[lookup[f'n{i}'] for i in changes])
    for label,b in offers.items():require(lookup[label]==b,label)
    print('Input records matched:',len(offers))
    return lookup

def taylor(x):
    require(0<=x<=6,x)
    s=t=Q(1)
    for j in range(1,41):
        t*=x/j
        s+=t
    return s,s+t*x/41/(1-x/42)

def verify(src=None, full=False):
    plans=read('offers.json')
    if src:sources(src,plans)
    cert=read('curve.json')
    Z=cert['split']
    require(Z==306)
    N=3200*Z
    raw=cert['raw']
    require(raw[0]==173875 and raw[-1]==N//2 and all(type(i)==int for i in raw))
    require(all(i<j for i,j in zip(raw,raw[1:])))
    X=[0,*range(9600,173875),*raw]
    Y=cert['ordinates']
    require(len(X)==len(Y) and all(type(y)==int and 0<y<R for y in Y))
    require(taylor(Q(Y[0],R))[0]>Q(100,99))
    require(taylor(Q(102*Y[1],R))[0]>Q(100**102,99**101))
    require(Y[1]-Y[0] > 9600*(Y[2]-Y[1]))
    require(102*9600 == N and 102*Y[1] > 4605170187000000+101*10050335874000)
    # A support above the upper hull dominates every affine piece.
    knots=list(zip(X,Y))+[(N-x,y) for x,y in reversed(list(zip(X,Y))[:-1])]
    hull=[]
    for x,y in knots:
        while len(hull)>1:
            (i,a),(j,b)=hull[-2:]
            if (b-a)*(x-j)>(y-b)*(j-i):break
            hull.pop()
        hull.append((x,y))
    vertices=knots if full else hull
    @lru_cache(None)
    def support(m,A,h):
        # Support (A, B) / (S*h*R), with A here passed in units 1/(S*h).
        # m/S times F(v) <= (A*R*v + B*(1-v))/(S*h*R).
        require(A*R >= m*h*Y[0])
        v=m*h*N
        z=A*R
        return max(0,max(-((x*z-y*v)//(N-x)) for x,y in vertices[:-1]))
    @lru_cache(None)
    def endpoint(label,d):
        b=plans[label]
        require(len(b) in (9,15) and all(type(x)==int and x>=0 for x in b))
        stop,w,u,p,q,a,_,c,_,*tail=b
        require(w>0 and 0<p<S and 0<q<S)
        if tail:
            p2,q2,a2,_,c2,_=tail
            left,right=stop-d,d-p-100
            h=left+right
            require(u>0 and 0<p2<S and 0<q2<S and min(left,right)>=0 and h>0)
            require(left*p+right*p2<h*d and left*q+right*q2<h*(S-d),(label,d,'fit'))
            A=left*a+right*a2
            C=left*c+right*c2
        else:
            require(u==0 and p<stop<=d,(label,d))
            h,A,C=1,a,c
        B=support(S,A,h)
        E=support(u,C,h)
        return A*R+E,C*R+B,(S+u+w)*h
    checked,smallest=0,Q(1)
    def rectangle(i,label,flip,l,r):
        nonlocal checked,smallest
        require(0<=l<r<=S and flip in (0,1))
        for d in (l,r):
            a,b,t=endpoint(label,S-d if flip else d)
            if flip:a,b=b,a
            for j in (i,i+1):
                gap=Y[j]*N*t-(N-X[j])*a-X[j]*b
                require(gap>0,(i,j,label,d,'nonpositive margin',gap))
                if gap*smallest.denominator < smallest.numerator*R*N*t:
                    smallest=Q(gap,R*N*t)
                checked+=1
    require(len(cert['early'])==(173875-9600) and len(cert['late'])==len(raw)-1)
    # Each slope threshold is strict. Reuse the smallest slope per threshold.
    slopes={}
    for i,label in enumerate(cert['early'],1):
        d=plans[label][0]
        require(X[i+1]-X[i]==1 and len(plans[label])==9)
        L=Y[i]+(N-X[i])*(Y[i+1]-Y[i])
        slopes[d]=min(slopes.get(d,L),L)
        rectangle(i,label,0,d,S)
    for d,L in slopes.items():
        require(taylor(Q(L,R))[0]*(S-d)>S,(d,L,'slope'))
    for i,group in enumerate(cert['late'],(173875-9600)+1):
        width = X[i+1]-X[i]
        require(width*Y[i]+(N-X[i])*(Y[i+1]-Y[i])>0,(i,'full strip slope'))
        l=0
        for label,flip,r in group:
            rectangle(i,label,flip,l,r)
            l=r
        require(l==S)
    exponent=Q(2*Y[-1],R)
    low,high=taylor(exponent)
    print('Knots:',len(knots),'Support test vertices:',len(vertices),'Corners:',checked)
    print('Least normalized gap:',smallest,'~',float(smallest))
    print('Profile center:',Q(Y[-1],R),'Exponent:',exponent,'Base ~',float(high))
    require(high<Q('2.981864'))
    print('Verified the finite descent, conditional on the cited admissibility inputs.')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--sources',type=Path,help='audit the raw offer tables under this directory')
    p.add_argument('--full',action='store_true',help='test all knots, bypassing hull reduction')
    a=p.parse_args()
    verify(a.sources,a.full)
