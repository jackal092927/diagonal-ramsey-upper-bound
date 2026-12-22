"""Assemble the upstream records that the certificate selects from.

    python3 -IB certificate/assemble.py UPSTREAM

Copies eleven pinned upstream files into certificate/DATA and checks them
against sources.json. Then rebuilds certificate/offers.json, the 1,470 offers
named in offers.txt, and checks it against the digest of the audited file.
Neither DATA nor offers.json is stored in this repository.
"""
from pathlib import Path
import hashlib, json, shutil, sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from verify import sources

OFFERS_SHA256 = '209f3c9a4f7a6a9392da6e211f7fd52e2f5dd28acf3510c7a29e02dea7f77c56'
up = Path(sys.argv[1])
pooled = up/'ramsey-pooled-prices/revision3'
table = up/'swarm-math/diagonal-ramsey-2.9921/RamseyLean/Subthree/Table'
data = HERE/'DATA'
for name in json.loads((HERE/'sources.json').read_text()):
    origin = table/Path(name).name if name.startswith('upstream/') else pooled/name
    (data/name).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(origin, data/name)
lookup = sources(data, {})
labels = (HERE/'offers.txt').read_text().split()
text = '{'+',\n'.join(f'"{k}":'+json.dumps(lookup[k], separators=(',', ':')) for k in labels)+'}\n'
assert hashlib.sha256(text.encode()).hexdigest() == OFFERS_SHA256, 'offers.json differs from the audited file'
(HERE/'offers.json').write_text(text)
print(f'Rebuilt offers.json with {len(labels)} offers. It matches the audited file byte for byte.')
