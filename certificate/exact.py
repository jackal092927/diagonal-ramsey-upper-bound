"""Independently audit the integer hypotheses after uniform expansion for the Lean checker.
Data source for old Subthree.ordinates: wamlat/swarm-math f1ae579423838533405f9c3c84d616667760427a,
diagonal-ramsey-2.9921/RamseyLean/Subthree/Profile.lean.
"""
import json,sys
from pathlib import Path
from functools import cache
from math import factorial
from fractions import Fraction as Q
if not __debug__:raise RuntimeError("Use Python without -O")
P=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../study/certificate')
plan=json.loads((P/'offers.json').read_text())
F=json.loads((P/'curve.json').read_text())
Z=F['split'];N=3200*Z
assert Z==306 and N==102*9600
first=9600;transition=F.get('raw',[568*Z])[0]
S=10**12
R=10**15*Z
unit=R//S
old=[56051534355,64858816460,73683382352,82446810027,91021985419,99377092537,107512665900,115436682958,123157477390,130684772863,138031079531,145206961965,152223936895,159090081809,165814438002,172405471128,178869607351,185213277562,191442446749,197562088038,203576996714,209491755122,215310189455,221036000255,226673526972,232224957705,237660086649,242988693884,248218763833,253356960496,258408950402,263379625766,268273264869,273093651848,277844163069,282527836200,287157309092,291719085040,296216505695,300652600945,305030122141,309351875273,313619309440,317833696137,321996295115,326107693901,330174239286,334189574967,338155578571,342073516029,345944706154,349769153725,353547726358,357281903152,360977069210,364627757146,368235498499,371801129447,375325731233,378809276356,382253811260,385662520595,389032669820,392363123004,395655150220,398909548488,402126554888,405308283626,408453530592,410549928502,412384528304,414136895448,415776266989,417568069001,419388070359,421099084129,422724135484,424450422641,426097632843,427901335330,430019302586,432275602199,434516751007,436772103803,438989628014,441299906961,443472454572,445651556058,447926362414,449997237540,452055753120,454158567936,456251340652,458244319576,460251102449,462207784797,464206733983,466114060769,468004214497,469863785494,471708211061,473571426889,475406866073,477166974317,478916456905,480595101412,482276029406,483936879822,485559791040,487178106569,488767133976,490377869036,491916272636,493407381368,494895603491,496354996790,497808644437,499222756907,500632204882,502052461814,503420135417,504777284914,506119060339,507432881509,508701589699,510019801201,511274918308,512459394257,513626999926,514900398889,516028872639,517198513529,518339733166,519460575300,520549229089,521684257811,522733195896,523791413258,524779796033,525795723641,526725325150,527697418174,528651370447,529499642875,530291613690,531184114614,532020718861,532806291603,533516931711,534323087633,535030102868,535727030960,536403263589,537051483535,537659719439,538225239024,538749043815,539188827061,539679704555,540328519300,540724797426,541408490767,541837625583,542286042403,542703935969,543157085027,543489765437,543882731513,544146304407,544559437347,544828983154,545130752742,545607875555,545803994610,545911826323,546164350449,546405969172,546581666477,546783074959,546954079735,547061168484,547185151072,547329469960,547483066765,547577145205,547663644071,547776769139,547954982670,548038364195,548062716388,548110550243,548112274421,548150665573,548119902961,548068060304,548086240893,547979446000]
assert len(old)==197
oldK=[(j,10100335854 if j in [0,400] else old[min(j,400-j)-4]) for j in [0,400,*range(4,397)]]
rows=0
for name,r in plan.items():
    w,u=r[1:3]
    assert len(r) in (9,15) and w>0 and all(x>=0 for x in r)
    for l in range(3,len(r),6):
        p,q,a,b,c,e=r[l:l+6]
        assert 0<p<S and 0<q<S
        for j,y in oldK:
            assert 400*y<=j*a+(400-j)*b
            assert u*400*y<=S*(j*c+(400-j)*e)
        rows+=1
print('Original validRow and Design.ok pass',len(plan),'offers,',rows,'rows')
Y=F['ordinates']
xs=F.get('raw',list(range(transition,N//2+1,Z)))
assert len(Y)==transition-first+1+len(xs) and xs[0]==transition and xs[-1]==N//2
g={0:Z*Y[0],N:Z*Y[0]}
g.update({i:Z*Y[i-first+1] for i in range(first,transition+1)})
for i,(x,y) in enumerate(zip(xs,xs[1:])):
    a,b=Y[transition-first+1+i:transition-first+3+i]
    for j in range(1,y-x+1):
        num=Z*((y-x-j)*a+j*b)
        assert num%(y-x)==0
        g[x+j]=num//(y-x)
g.update({N-i:y for i,y in list(g.items())})
assert len(g)==N-2*first+3
assert g[0]*8*S==80402686992*R and g[first]==55100530492885*Z
assert 102*g[first] > Z*(4605170187000000 + 101*10050335874000)
assert g[first]-g[0] > first*(g[first+1]-g[first])
hull=[]
for x,y in sorted(g.items()):
    while len(hull)>1:
        (i,a),(j,b)=hull[-2:]
        if (b-a)*(x-j)>(y-b)*(j-i):break
        hull.pop()
    hull.append((x,y))
for (i,a),(j,b) in zip(hull,hull[1:]):
    for x in range(i,j+1):
        if x in g:assert (j-i)*g[x]<=(j-x)*a+(x-i)*b
print('All',len(g),'expanded knots covered by',len(hull),'hull vertices')
den=1220496076800*(8*S)**14
def cap(i,start):
    slope=g[i]+(N-i)*(g[i+1]-g[i])
    top=(slope-1)//unit
    assert top>=0 and top*unit<slope
    L=top if start else 0
    poly=sum((1220496076800//factorial(j))*(8*S)**(14-j)*L**j for j in range(14))
    assert S*den**8<=(S-start)*poly**8
    return L
@cache
def support(u,A,t):
    assert N*g[N]*u*t<=unit*S*N*A
    # h(x) = (N*y(x)*u*t - x*A*R)/(N-x) has derivative with sign
    # (y(x)+(N-x)*y'(x))*u*t - A*R, which decreases on a concave polygon.
    l,r=0,len(hull)-2
    while l<r:
        m=(l+r)//2
        x,a=hull[m];y,b=hull[m+1]
        if u*t*((N-x)*(b-a)+(y-x)*a)>(y-x)*A*R:l=m+1
        else:r=m
    x,a=hull[l]
    z=max(0,-((x*A*R-N*a*u*t)//((N-x)*t*R)))
    for k in range(max(0,l-1),l+2):
        x,a=hull[k]
        assert x*A*R+(N-x)*z*t*R>=N*a*u*t
    return z
@cache
def point(name,d):
    stop,w,u,p,q,a,b,c,e,*rest=plan[name]
    if not rest:rest=[p,q,a,b,c,e]; m,n=1,0
    else:m,n=stop-d,d-p-100
    p2,q2,a2,b2,c2,e2=rest
    t=m+n
    assert m>=0 and n>=0 and t>0 and m*p+n*p2<d*t and (u==0 or m*q+n*q2+d*t<S*t)
    A=m*a+n*a2;C=m*c+n*c2
    B=support(S,A,t);E=support(u,C,t)
    return unit*S*(A+E*t),unit*S*(C+B*t),(S+w+u)*t
def rectangles(i,end,name,l,r,flip):
    global least,corners
    assert 0<=l<r<=S
    for z in [l,r]:
        A,C,H=point(name,S-z if flip else z)
        if flip:A,C=C,A
        for j in range(i,end+1):
            diff=N*g[j]*H-((N-j)*A+j*C)
            assert diff>0
            den=N*H*R
            if diff*least.denominator < least.numerator*den:least=Q(diff,den)
            corners+=1 if j in (i,end) else 2
least=Q(1)
corners=0
for i,name in enumerate(F['early'],first):
    r=plan[name]
    assert len(r)==9 and r[2]==0
    d=r[0]
    cap(i,d)
    rectangles(i,i+1,name,d,S,0)
print('Overlaps.Cert.upper and strict slope pass on all early rows')
starts=F.get('starts',[0]*len(F['late']))
assert len(starts)==len(F['late'])==len(xs)-1
for j,group in enumerate(F['late']):
    l=starts[j]
    for i in range(xs[j],xs[j+1]):cap(i,l)
    for name,flip,r in group:
        rectangles(xs[j],xs[j+1],name,l,r,flip)
        l=r
    assert l==S
print('Lean-type transformed corners:',corners,'min normalized gap:',least,'~',float(least))
print('Distinct supports:',support.cache_info().currsize)
