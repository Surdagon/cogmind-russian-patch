"""Phase20b: bot action verb fragments.
Exe cluster @8270376-8272136 (rummage/sift/search/deconstruct/tweak/build
fragments assembled into LOG lines after bot names) + particles action
records @5.17M ('lays' x38, 'builds a' x154 len-fields).
Runs after restore_keys.py (verb fields are display singles, not keys).
Object-name fields in those records are left untouched.
"""
import gzip, os, pathlib, hashlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import glyphs_ru as G

GAME = pathlib.Path(os.environ['COGMIND_DIR'])
SRC = pathlib.Path(__file__).resolve().parent.parent
BACKUP = pathlib.Path(os.environ['COGMIND_BACKUP'])
WORK = pathlib.Path(os.environ['COGMIND_WORK'])
LAB = SRC
EXE = GAME / 'COGMIND.exe'
data = bytearray(EXE.read_bytes())
print('base exe hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12])

def patch_at(off, old, ru, label):
    if isinstance(old, str):
        old = old.encode('ascii')
    enc = G.encode(ru)
    assert len(enc) <= len(old), (label, ru, len(enc), len(old))
    assert bytes(data[off:off+len(old)]) == old, (label, off, bytes(data[off:off+len(old)]))
    data[off:off+len(old)] = enc + b' ' * (len(old) - len(enc))
    print(f'{label} @{off}')

P = [
    (8270376, b'rummages through the', 'роется в', 'vbRummages'),
    (8270400, b'sifts through the', 'просеивает', 'vbSifts'),
    (8270420, b'searches inside the', 'ищет внутри', 'vbSearches'),
    (8270440, b'scatters some of the', 'разбрасывает часть', 'vbScatters'),
    (8270464, b'uncovers a bit of', 'находит часть', 'vbUncovers'),
    (8270484, b'toys with the', 'играется с', 'vbToys'),
    (8270500, b'plays with the', 'играет с', 'vbPlays'),
    (8270516, b'fiddles with the', 'возится с', 'vbFiddles'),
    (8270536, b'pokes at the', 'тычет в', 'vbPokes'),
    (8270552, b'examines a few pieces of the', 'осматривает часть', 'vbExamines'),
    (8272112, b'deconstructs', 'разбирает', 'vbDeconstructs'),
    (8272128, b'tweaks', 'крутит', 'vbTweaks'),
    (8272136, b'builds', 'строит', 'vbBuilds'),
]
for off, old, ru, lbl in P:
    patch_at(off, old, ru, lbl)
print(f'bot verbs exe patches: {len(P)}')

pdata = bytearray(gzip.decompress((GAME / 'data' / 'particles.bin').read_bytes()))
for en, ru in [(b'lays', 'льёт'), (b'builds a', 'строит')]:
    pat = len(en).to_bytes(4, 'little') + en
    enc = G.encode(ru)
    assert len(enc) <= len(en), (en, ru)
    padded = enc + b' ' * (len(en) - len(enc))
    n = 0
    i = pdata.find(pat)
    while i >= 0:
        pdata[i+4:i+4+len(en)] = padded
        n += 1
        i = pdata.find(pat, i + 1)
    print(f'particles verb {en!r} -> {ru!r}: {n} occ')

EXE.write_bytes(bytes(data))
(WORK / 'COGMIND_probe37.exe').write_bytes(bytes(data))
gz = gzip.compress(bytes(pdata), compresslevel=9, mtime=0)
(GAME / 'data' / 'particles.bin').write_bytes(gz)
(WORK / 'particles_ru_probe37.bin').write_bytes(gz)
assert len(gzip.decompress(gz)) == len(pdata)
print('exe hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12])
print('particles hash', hashlib.sha256(gz).hexdigest().upper()[:12])
