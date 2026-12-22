"""Independent check by exact support breakpoints and bounds for natural logarithms."""
from functools import cache
from pathlib import Path
import re,json,sys
from fractions import Fraction as Q

if not __debug__:
    raise RuntimeError('Use standard Python without -O')
root=Path(__file__).resolve().parent
D=Path(sys.argv[1]) if len(sys.argv)>1 else None
def lean(file,l):
 return [list(map(int,re.findall(r'\d+',s)))[:l] for s in (D/file).read_text().splitlines() if s.strip().startswith('⟨')]
offers=json.load(open(root/'offers.json'))
if D is not None:
    O=lean('Fine/Solo.lean',9);U=lean('Heat/Spans.lean',15)
    assert len(O)==537 and len(U)==159
    up=[list(map(int,re.findall(r'\d+',s.split(':=')[1])))[1:] for f in sorted((D/'upstream').glob('Rows*.lean')) for s in f.read_text().splitlines() if s.startswith('def block')]
    rows=[e for r in up for e in ([r[:9]] if len(r)==10 else [r[:9],r[9:18]]+[r[i:i+15] for i in range(18,len(r),15)])]
    assert len(rows)==1227
    for lab,b in offers.items():
     assert b in {'s':rows,'n':U,'o':O}[lab[0]]
    print('Crossmatched directly to Lean')
S=10**12;R=10**15
curve=json.load(open(root/'curve.json'))
Z=curve['split'];N=3200*Z
assert Z==306 and N==102*9600
X=[0,9600]
for j in range((173875-9600)):X.append(X[-1]+1)
assert curve['raw'][0]==X[-1]
for j in curve['raw'][1:]:
    assert j>X[-1]
    X.append(j)
assert X[-1]*2==N
X+= [N-t for t in X[-2::-1]]
Y=curve['ordinates'];Y+=Y[-2::-1]
assert len(X)==len(Y) and min(Y)>0
# Check entropy tangent using exact logarithm bounds via arctanh after binary range reduction.
def log_range(a,b):
    t=Q(a-b,a+b)
    assert 0<=t<=Q(1,3)
    l=sum(2*t**i/i for i in range(1,57,2))
    return l,l+2*t**57/(1-t**2)
lo,hi=log_range(2,1)
@cache
def lg(x,y):
    n=0
    while x>2*y:y*=2;n+=1
    a,b=log_range(x,y)
    return a+n*lo,b+n*hi
assert Q(Y[0],R)>lg(100,99)[1] and Q(Y[1]*102,R)>lg(100,1)[1]+101*lg(100,99)[1]
# Upper convex support search by monotone break points in price.
h=[]
for j in range(len(X)-1):
    while len(h)>=2:
        a,b=h[-2:]
        if (Y[b]-Y[a])*(X[j]-X[a])>(Y[j]-Y[a])*(X[b]-X[a]):break
        h.pop()
    h.append(j)
@cache
def support(num,m):
    # Need maximal (m*F-ax)/(1-x), num is rational cost per scaled price, m integer.
    assert num>=m*Y[-1] and m>=0
    l,r=0,len(h)-1
    while l<r:
        t=(l+r)//2
        i,j=h[t],h[t+1]
        b0=Y[i]*(X[j]-X[i])+(N-X[i])*(Y[j]-Y[i])
        if m*b0>num*(X[j]-X[i]):l=t+1
        else:r=t
    i=h[l]
    return max(0,Q(m*N*Y[i]-num*X[i],N-X[i]))
@cache
def compute(k,deg):
    d,w,u,p,q,a,b,c,e,*tail=offers[k]
    if tail:
        t=Q(deg-p-100,d-p-100)
        assert 0<=t<=1
        p1,q1,a1,_,c1,_=tail
        p+=(p1-p)*t;q+=(q1-q)*t;a+=(a1-a)*t;c+=(c1-c)*t
    assert 0<p<deg<=S and 0<q<S and (u==0 or q<S-deg)
    return Q(a*R+support(c*R,u),N*(S+w+u)),Q(c*R+support(a*R,S),N*(S+w+u))
least=R;checks=0
def check(j,k,l,r,f):
    global least,checks
    assert 0<=l<r<=S
    for t in (l,r):
        a,b=compute(k,S-t if f else t)
        for z in (j,j+1):
            i=-1-z if f else z
            gap=Y[i]-a*(N-X[i])-b*X[i]
            assert gap>0
            least=min(gap,least);checks+=1
for j,k in enumerate(curve['early'],1):
    d=offers[k][0]
    L=Y[j]+(N-X[j])*(Y[j+1]-Y[j])
    assert L>R*lg(S,S-d)[1]
    check(j,k,d,S,False)
for j,g in enumerate(curve['late'],j+1):
    assert Y[j]*(X[j+1]-X[j])+(N-X[j])*(Y[j+1]-Y[j])>0
    l=0
    for k,f,r in g:
        check(j,k,l,r,f);l=r
    assert l==S
assert j+1==len(X)//2
print('Independent cross-check:',checks,'min gap',float(least/R))
assert 2*Y[j+1]<R*lg(2981864,1000000)[0]

print("Strict base check passed.")
