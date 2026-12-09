"""Phase4: message-template patches in particles.bin (same-length).
Templates are len+EN fields in the ~2.8M region; patch by exact pattern.
Starts from current game particles (after patch_descs in build chain).
"""
import gzip, os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import glyphs_ru as G
from msg_translations import MSG

GAME = pathlib.Path(os.environ['COGMIND_DIR'])
SRC = pathlib.Path(__file__).resolve().parent.parent
BACKUP = pathlib.Path(os.environ['COGMIND_BACKUP'])
WORK = pathlib.Path(os.environ['COGMIND_WORK'])
LAB = SRC

data = bytearray(gzip.decompress((GAME / 'data' / 'particles.bin').read_bytes()))
print('MSG entries:', len(MSG))

patched = 0
missing = []
overflow = []
for en, ru in MSG.items():
    eb = en.encode('ascii')
    try:
        enc = G.encode(ru)
    except Exception as e:
        missing.append((en, f'encode: {e}'))
        continue
    if len(enc) > len(eb):
        overflow.append((en, ru, len(eb), len(enc)))
        continue
    pat = len(eb).to_bytes(4, 'little') + eb
    padded = enc + b' ' * (len(eb) - len(enc))
    hits = []
    i = data.find(pat)
    while i >= 0:
        hits.append(i)
        i = data.find(pat, i + 1)
    if not hits:
        missing.append((en, 'not found'))
        continue
    for h in hits:
        data[h+4:h+4+len(eb)] = padded
        patched += 1

print(f'fields patched: {patched}')
print(f'missing keys: {len(missing)}')
for m in missing[:30]:
    print(' MISSING', m)
print(f'overflow: {len(overflow)}')
for o in overflow[:20]:
    print(' OVERFLOW', o)

gz = gzip.compress(bytes(data), compresslevel=9, mtime=0)
(GAME / 'data' / 'particles.bin').write_bytes(gz)
(WORK / 'particles_ru_messages.bin').write_bytes(gz)
assert len(gzip.decompress(gz)) == len(data)
print('particles.bin installed', len(gz))
