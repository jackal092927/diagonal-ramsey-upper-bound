"""Regenerate the certificate modules of the proof from public inputs.

    python3 -B generate/generate.py UPSTREAM CERTIFICATE OUT

UPSTREAM holds the pinned checkouts made by scripts/fetch.sh. CERTIFICATE holds
curve.json and the offers.json rebuilt by certificate/assemble.py. The script
writes the complete module tree of the proof to OUT and checks every file
against generate/expected.sha256, the digests of the sources compiled and
audited on 20 December 2026.

Fourteen modules adapt files of Grenfell's revision 3. They are produced here
by editing his files at the pinned commit, so this repository stores only the
edits. Heat/Spans.lean is his file, unchanged. The other seven modules are this
project's own and are copied from lean/.

The steps are the ones run for the audited build:
  1. the generator with the descent starting at 1/102 of the mesh,
  2. the cached support ledger (cachepatch.py),
  3. the entropy segment ending at 1/102 with the tangent kept at 1/100,
  4. renaming a conditional helper that clashed with Tuned.diagonal.
"""
from pathlib import Path
import json, re, sys, bisect, shutil, hashlib
from functools import cache
from decimal import Decimal as D

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cachepatch

if not __debug__:
    raise RuntimeError('Run without -O')
up, P, out = map(Path, sys.argv[1:4])
B = 2981864
V = up/'ramsey-pooled-prices/revision3'
TABLE = up/'swarm-math/diagonal-ramsey-2.9921/RamseyLean/Subthree/Table'
if out.exists():
    sys.exit(f'{out} exists. Choose a new directory.')
T = out/'Tuned'; T.mkdir(parents=True); (out/'Heat').mkdir()
shutil.copyfile(V/'Heat/Spans.lean', out/'Heat/Spans.lean')

# Step 1. Profile, strips and offers from the certificate.
plan = json.loads((P/'offers.json').read_text())
F = json.loads((P/'curve.json').read_text())
Z = F['split']; N = 3200*Z; first = N//102; transition = F.get('raw', [568*Z])[0]
S = 10**12; R = 10**15*Z; unit = R//S
Y = F['ordinates']
xs = F.get('raw', list(range(transition, N//2+1, Z)))
assert len(Y) == transition-first+1+len(xs) and len(xs) == len(F['late'])+1 and xs[0] == transition and xs[-1] == N//2
g = {0: Z*Y[0], N: Z*Y[0]}
g.update({i: Z*Y[i-first+1] for i in range(first, transition+1)})
for i, (x, y) in enumerate(zip(xs, xs[1:])):
    a, b = Y[transition-first+1+i:transition-first+3+i]
    for j in range(1, y-x+1):
        num = Z*((y-x-j)*a+j*b)
        assert num % (y-x) == 0
        g[x+j] = num//(y-x)
g.update({N-i: y for i, y in list(g.items())})
hull = []
for x, y in sorted(g.items()):
    while len(hull) > 1:
        (i, a), (j, b) = hull[-2:]
        if (b-a)*(x-j) > (y-b)*(j-i): break
        hull.pop()
    hull.append((x, y))
def numbers(xs): return ' '.join(map(str, xs))
def read(f): return (V/'Heat'/(f+'.lean')).read_text()
def write(f, s): (T/(f+'.lean')).write_text(s)
def repl(f):
    s = read(f).replace('Heat', 'Tuned').replace('import Tuned.Spans', 'import Heat.Spans').replace('import Fine.Solo', 'import Tuned.Offers').replace('FineSolo.extendedOffers', 'Tuned.extendedOffers').replace('newSpans', 'Heat.Proof.newSpans')
    if f == 'Profile':
        s = s[:s.index('def ordinates')]+'PLACEHOLDER\n'+s[s.index('def height '):]
    if f == 'Cert':
        s = s[:s.index('def coarse')]+'PLACEHOLDER\n'+s[s.index('def brackets'):]
    if f == 'Book': s = s[:s.index('def part0')]+'PLACEHOLDER\n'+s[s.index('theorem ordered'):]
    rep = {3200: N, 3201: N+1, 32: first, 33: first+1, 3137: N+1-2*first, 3168: N-first, 3199: N-1, 1600: N//2, 1599: N//2-1, 1568: N//2-first, 8000000000000: R, 80402686992: g[0], 448012275000: g[first], 456776065768: g[first+1], 4370984000000: g[N//2], '0.546373': D(Y[-1])/10**15, '1.092746': D(2*Y[-1])/10**15, '2.982453': D(B)/1000000, 1982453: B-10**6, 3982453: B+10**6}
    if f in ('Cert', 'Sound', 'Close'): rep[8] = unit
    rep = {str(k): str(v) for k, v in rep.items()}
    s = re.sub(r'\b(?:'+'|'.join(map(re.escape, rep))+r')\b', lambda m: rep[m[0]], s)
    return s
def array(xs): return f'(("'+numbers(xs)+'".splitOn " ").map fun x => x.toNat?.getD 0).toArray'
s = f'''def ordinates : Array ℕ := {array(g.get(j,0) for j in range(N//2+1))}
def rawValue (i : ℕ) : ℕ :=
  if i={first} then {g[first]} else if i={first+1} then {g[first+1]} else
  if i={N//2} then {g[N//2]} else ordinates[i]?.getD 0
def value (j : ℕ) := rawValue (min j ({N}-j))'''
write('Profile', repl('Profile').replace('PLACEHOLDER', s).replace('The profile in §58, with knots read in trillionths.', f'Modified from Grenfell v3, mesh {N}, denominator {R}.'))
for f in ['Descent', 'Initial', 'Cover', 'Records', 'Induction', 'Diagonal', 'Fill', 'Close']: write(f, repl(f))
src = (V/'Fine/Solo.lean').read_text().split('-- BEGIN')[1].split('-- END')[0]
items = [l.strip()[1:].split('⟩⟩⟩,')[0]+'⟩⟩⟩' for l in src.splitlines() if l.strip()]
assert len(items) == 537 and all(len(re.findall(r'\d+', i)) == 9 for i in items)
write('Offers', '''import Subthree.Listed
namespace Tuned
open Subthree.Grid
set_option maxRecDepth 50000
set_option maxHeartbeats 30000000
def extendedOffers : List Outer := [
''' + ',\n'.join(items)+']\nend Tuned\n')
raw = [list(map(int, re.findall(r'\d+', s.split(':=')[1])))[1:] for f in sorted(TABLE.glob('Rows*.lean')) for s in f.read_text().splitlines() if s.startswith('def block')]
rows = [e for r in raw for e in ([r[:9]] if len(r) == 10 else [r[:9], r[9:18]]+[r[i:i+15] for i in range(18, len(r), 15)])]
assert len(rows) == 1227
rows += [list(map(int, re.findall(r'\d+', s))) for s in items]
rows += [list(map(int, re.findall(r'\d+', s)))[:15] for s in read('Spans').splitlines() if s.strip().startswith('⟨')]
assert len(rows) == 1923
idx = {k: rows.index(v) for k, v in plan.items()}
table = {}
@cache
def support(u, A, t):
    assert N*g[N]*u*t <= R*N*A
    l, r = 0, len(hull)-2
    while l < r:
        m = (l+r)//2
        x, a = hull[m]; y, b = hull[m+1]
        if u*t*((N-x)*(b-a)+(y-x)*a) > (y-x)*A*R: l = m+1
        else: r = m
    x, a = hull[l]
    return max(0, -((x*A*R-N*a*u*t)//((N-x)*t*R)))
@cache
def point(name, d):
    stop, w, u, p, q, a, b, c, e, *rest = plan[name]
    if not rest: rest = [p, q, a, b, c, e]; m, n = 1, 0
    else: m, n = stop-d, d-p-100
    A = m*a+n*rest[2]; C = m*c+n*rest[4]; t = m+n
    B_ = support(S, A, t); E = support(u, C, t)
    ia = table.setdefault((S, A, B_, t), len(table)); ic = table.setdefault((u, C, E, t), len(table))
    return m, n, B_, E, ia, ic
groups = []
def group(i, j, d, pieces):
    cap = (g[i]+(N-i)*(g[i+1]-g[i])-1)//unit if d else 0
    parts = []; l = d
    for name, f, r in pieces:
        parts.append(numbers([idx[name], int(f), r, *point(name, S-l if f else l), *point(name, S-r if f else r)]))
        l = r
    assert l == S
    rest = numbers([d, cap])+','+','.join(parts)
    if groups and groups[-1][2] == rest and groups[-1][1] == i: groups[-1][1] = j
    else: groups.append([i, j, rest])
for i, name in enumerate(F['early'], first): group(i, i+1, plan[name][0], [(name, 0, S)])
for j, (d, pieces) in enumerate(zip(F.get('starts', [0]*(len(xs)-1)), F['late'])):
    group(xs[j], xs[j+1], d, pieces)
print('mid', Y[-1], 'mesh', N, 'groups', len(groups), 'supports', len(table), 'knots', len(hull), flush=True)
knots = [x for x, y in hull]
L = [knots[min(len(knots)-2, bisect.bisect_right(knots, j)-1)] for j in range(N+1)]
U = [knots[min(len(knots)-1, bisect.bisect_right(knots, j))] for j in range(N+1)]
geo = f'''def coarse : List ℕ := ("{numbers(knots)}".splitOn " ").map fun x => x.toNat?.getD 0
def ceiling (j : ℕ) := heightN j
def knots := coarse.map fun j => (j,ceiling j)
def lefts : Array ℕ := {array(L)}
def rights : Array ℕ := {array(U)}
def left (j : ℕ) := lefts[j]?.getD 0
def right (j : ℕ) := rights[j]?.getD 0'''
# Step 2. Each distinct support is checked once, through a ledger.
cert, sound = cachepatch.patch(repl('Cert').replace('PLACEHOLDER', geo), repl('Sound'), list(table))
write('Cert', cert); write('Sound', sound)
b = repl('Book').replace('idx,flip,d,l,m,b,e,n,k,c,f', 'idx,flip,d,l,m,b,e,ia,ic,n,k,c,f,ja,jc').replace('⟨l,m,b,e⟩,⟨n,k,c,f⟩', '⟨l,m,b,e,ia,ic⟩,⟨n,k,c,f,ja,jc⟩').replace('⟨0,0,0,0⟩', '⟨0,0,0,0,0,0⟩')
batches = []; current = ''
for i, j, rest in groups:
    t = f'{i} {j} '+rest
    if len(current)+len(t) > 58000 and current: batches.append(current); current = ''
    current += ('|' if current else '')+t
if current: batches.append(current)
lines = [f'def part{i} := parseBatch "{t}"' for i, t in enumerate(batches)]
lines.append('def book := ['+','.join('part'+str(i) for i in range(len(batches)))+'].flatten')
write('Book', b.replace('PLACEHOLDER', '\n'.join(lines)))

# Step 3. The descent starts at 1/102. The entropy tangent stays at 1/100.
c = F
assert c['split'] == 306 and c['raw'][0] == 173875 and c['ordinates'][1] == 55100530492885
p = T/'Profile.lean'
a, b = p.read_text().split('lemma log100_tight')
a, n = re.subn(r'\b100\b', '102', a)
assert n == 6 and 'F 9600-F 0' in a
assert b.count('x ≤ 1/100') == 1 and b.count('100*x') == 3
b = b.replace('x ≤ 1/100', 'x ≤ 1/102').replace('100*x', '102*x')
u = '(1/100)*log 100 + (99/100)*log (100/99)'
assert b.count(u) == 1
p.write_text(a+'lemma log100_tight'+b.replace(u, '(1/102)*log 100 + (101/102)*log (100/99)'))
p = T/'Induction.lean'
new, n = re.subn(r'\b100\b', '102', p.read_text())
assert n == 3
p.write_text(new)

# Step 4. Free the name Tuned.diagonal for the final theorem in Complete.lean.
for f, old, new in [('Diagonal', 'theorem diagonal (cover : Criterion)', 'theorem diagonal_of_criterion (cover : Criterion)'),
                    ('Close', ':= diagonal h', ':= diagonal_of_criterion h')]:
    p = T/(f+'.lean'); s = p.read_text()
    assert s.count(old) == 1
    p.write_text(s.replace(old, new))

# This project's own modules.
for f in sorted((HERE.parent/'lean').glob('*.lean')):
    shutil.copyfile(f, out/f.name)

expected = dict(reversed(line.split()) for line in (HERE/'expected.sha256').read_text().splitlines())
found = {str(f.relative_to(out)): hashlib.sha256(f.read_bytes()).hexdigest() for f in out.rglob('*.lean')}
assert found.keys() == expected.keys(), sorted(found.keys() ^ expected.keys())
bad = [f for f in expected if found[f] != expected[f]]
if bad:
    sys.exit('Digest mismatch: '+' '.join(bad))
print(f'All {len(found)} modules match the audited sources byte for byte.')
