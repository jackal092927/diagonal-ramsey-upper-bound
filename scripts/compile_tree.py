"""Compile the modules under SOURCE that ROOTS import, in import order.

    python3 -B scripts/compile_tree.py SOURCE OUTPUT ROOT...

Imports that have no file under SOURCE must already be on LEAN_PATH. Each
module is compiled with `lean -o`, and its output is kept in OUTPUT/logs.
JOBS sets the number of parallel compiles.
"""
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from graphlib import TopologicalSorter
from pathlib import Path
import os, re, subprocess, sys, time

src, out, *roots = sys.argv[1:]
src, out = Path(src).resolve(), Path(out).resolve()
logs = out/'logs'; logs.mkdir(parents=True, exist_ok=True)
def path(m): return src/(m.replace('.', '/')+'.lean')
graph, todo = {}, list(roots)
while todo:
    m = todo.pop()
    if m in graph: continue
    deps = re.findall(r'^import ([\w.]+)', path(m).read_text(), re.M)
    graph[m] = {d for d in deps if path(d).exists()}
    todo.extend(graph[m])
order = TopologicalSorter(graph)
order.prepare()
def build(m):
    obj = out/(m.replace('.', '/')+'.olean')
    obj.parent.mkdir(parents=True, exist_ok=True)
    start = time.monotonic()
    with (logs/(m+'.log')).open('w') as f:
        code = subprocess.call(['lean', '-o', str(obj), str(path(m))], cwd=src, stdout=f, stderr=subprocess.STDOUT)
    print(f'{m}: exit {code}, {time.monotonic()-start:.0f} s', flush=True)
    return code
failed = []
with ThreadPoolExecutor(max(1, int(os.environ.get('JOBS', '4')))) as pool:
    running = {}
    while order.is_active():
        for m in order.get_ready():
            running[pool.submit(build, m)] = m
        done, _ = wait(running, return_when=FIRST_COMPLETED)
        for fut in done:
            m = running.pop(fut)
            if fut.result():
                failed.append(m)
            else:
                order.done(m)
        if failed:
            break
if failed:
    for m in failed:
        sys.stderr.write((logs/(m+'.log')).read_text()[-3000:])
    sys.exit(f'Failed: {" ".join(failed)}')
print(f'Compiled {len(graph)} modules from {src}')
