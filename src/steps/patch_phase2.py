"""Phase2A: apply item translations.tsv to particles.bin (name PAIRS only)
and item.bin (len+name occurrences). In-place same-length, space padded.
Starts from pristine backups in orig/.
"""
import os, pathlib, gzip, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import glyphs_ru as G

GAME = pathlib.Path(os.environ['COGMIND_DIR'])
SRC = pathlib.Path(__file__).resolve().parent.parent
BACKUP = pathlib.Path(os.environ['COGMIND_BACKUP'])
WORK = pathlib.Path(os.environ['COGMIND_WORK'])
LAB = SRC

rows = []
for line in (SRC / 'data' / 'translations_items.tsv').read_text(encoding='utf-8').splitlines():
    en, ru = line.split('\t', 1)
    rows.append((en, ru))
print(f'translations: {len(rows)}')

def enc_fit(en, ru):
    enc = G.encode(ru)
    assert len(enc) <= len(en.encode()), (en, ru)
    return enc + b' ' * (len(en.encode()) - len(enc))

# --- particles.bin: pairs only ---
data = bytearray(gzip.decompress((BACKUP / 'particles.bin').read_bytes()))
n_pairs = 0
problems = []
for en, ru in rows:
    nb = en.encode('ascii')
    pat = len(nb).to_bytes(4, 'little') + nb + len(nb).to_bytes(4, 'little') + nb
    padded = enc_fit(en, ru)
    hits = []
    i = data.find(pat)
    while i >= 0:
        hits.append(i)
        i = data.find(pat, i + 1)
    if not hits:
        problems.append((en, 'no pair'))
        continue
    for h in hits:
        data[h+4:h+4+len(nb)] = padded
        data[h+8+len(nb):h+8+2*len(nb)] = padded
        n_pairs += 1
print(f'particles pairs patched: {n_pairs}, problems: {len(problems)}')
for p in problems[:20]:
    print('  ', p)
gz = gzip.compress(bytes(data), compresslevel=9, mtime=0)
(GAME / 'data' / 'particles.bin').write_bytes(gz)
(WORK / 'particles_ru_full.bin').write_bytes(gz)
assert len(gzip.decompress(gz)) == len(data)
print('particles.bin installed', len(gz))

# --- item.bin: all len+name occurrences ---
idata = bytearray(gzip.decompress((BACKUP / 'item.bin').read_bytes()))
n_it = 0
miss = []
for en, ru in rows:
    nb = en.encode('ascii')
    pat = len(nb).to_bytes(4, 'little') + nb
    padded = enc_fit(en, ru)
    hits = []
    i = idata.find(pat)
    while i >= 0:
        hits.append(i)
        i = idata.find(pat, i + 1)
    if not hits:
        miss.append(en)
        continue
    for h in hits:
        idata[h+4:h+4+len(nb)] = padded
        n_it += 1
print(f'item.bin occurrences patched: {n_it}, names not found: {len(miss)}')
for m in miss[:20]:
    print('  missing:', m)
igz = gzip.compress(bytes(idata), compresslevel=9, mtime=0)
(GAME / 'data' / 'item.bin').write_bytes(igz)
(WORK / 'item_ru_full.bin').write_bytes(igz)
assert len(gzip.decompress(igz)) == len(idata)
print('item.bin installed', len(igz))
