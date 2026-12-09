"""Phase3A-3: translate remaining particles names (machines/supporter items/
achievements): pairs first, then singles not overlapping pair ranges.
Starts from current game particles.bin (phase2 result). In-place same-length.
"""
import gzip, os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import glyphs_ru as G
import translations as T

GAME = pathlib.Path(os.environ['COGMIND_DIR'])
SRC = pathlib.Path(__file__).resolve().parent.parent
BACKUP = pathlib.Path(os.environ['COGMIND_BACKUP'])
WORK = pathlib.Path(os.environ['COGMIND_WORK'])
LAB = SRC

others = (SRC / 'data' / 'other_names.txt').read_text(encoding='utf-8').splitlines()

def internal(n):
    return ('_' in n or n.startswith('A_') or 'CMap' in n or 'CMachine' in n
            or n.startswith('ACC_') or 'TorUI' in n)

sel = [n for n in others if not internal(n)]
print(f'selected {len(sel)}')

data = bytearray(gzip.decompress((GAME / 'data' / 'particles.bin').read_bytes()))
patched_ranges = []  # (start, end) of name fields already patched

def overlaps(s, e):
    return any(s < e2 and s2 < e for s2, e2 in patched_ranges)

def enc_fit(en, ru):
    eb = en.encode('ascii')
    enc = G.encode(ru)
    assert len(enc) <= len(eb), (en, ru)
    return enc + b' ' * (len(eb) - len(enc))

total = 0
skipped_overflow = []
for en in sel:
    ru, fits, lvl = T.translate(en)
    if not fits:
        skipped_overflow.append(en)
        continue
    nb = en.encode('ascii')
    padded = enc_fit(en, ru)
    pat2 = len(nb).to_bytes(4, 'little') + nb + len(nb).to_bytes(4, 'little') + nb
    hits = []
    i = data.find(pat2)
    while i >= 0:
        hits.append(i)
        i = data.find(pat2, i + 1)
    if hits:
        for h in hits:
            data[h+4:h+4+len(nb)] = padded
            data[h+8+len(nb):h+8+2*len(nb)] = padded
            patched_ranges.append((h+4, h+4+len(nb)))
            patched_ranges.append((h+8+len(nb), h+8+2*len(nb)))
            total += 2
        continue
    # singles
    pat1 = len(nb).to_bytes(4, 'little') + nb
    i = data.find(pat1)
    while i >= 0:
        s, e = i+4, i+4+len(nb)
        if not overlaps(s, e):
            data[s:e] = padded
            patched_ranges.append((s, e))
            total += 1
        i = data.find(pat1, i + 1)

print(f'occurrences patched: {total}, overflow skipped: {len(skipped_overflow)}')
for o in skipped_overflow[:20]:
    print(' SKIPPED', o)
gz = gzip.compress(bytes(data), compresslevel=9, mtime=0)
(GAME / 'data' / 'particles.bin').write_bytes(gz)
(WORK / 'particles_ru_phase3.bin').write_bytes(gz)
assert len(gzip.decompress(gz)) == len(data)
print('particles.bin installed', len(gz))
