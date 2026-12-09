"""Dialogue RU patch: dialogue1..6.bin, same-length in-place.

Storage forms (verified empirically):
- dialogue1..5: EN stored ROT13-obfuscated. TSV idx<629 EN = TSV line.
- dialogue6:    EN stored plain. TSV idx>=629 is rot13(EN) (extraction artifact).
Patcher searches BOTH forms (len+bytes) for every entry and writes the
matching storage encoding:
- plain form  -> CM-RU1(RU) space-padded
- rot13 form  -> ROT13 applied to A-Z/a-z bytes of CM-RU1(RU) (game decodes)
Length prefix unchanged. Entries not in DLG (gibberish IDs) untouched.
"""
import codecs, gzip, os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import glyphs_ru as G
from dialogue_translations import DLG

GAME = pathlib.Path(os.environ['COGMIND_DIR'])
SRC = pathlib.Path(__file__).resolve().parent.parent
BACKUP = pathlib.Path(os.environ['COGMIND_BACKUP'])
WORK = pathlib.Path(os.environ['COGMIND_WORK'])
LAB = SRC
FILES = [f'dialogue{i}.bin' for i in range(1, 7)]

lines = (SRC / 'data' / 'dialogue_unique.tsv').read_text(encoding='utf-8').splitlines()

def rot13(s):
    return codecs.decode(s, 'rot_13')

def en_of(idx):
    return lines[idx] if idx < 629 else rot13(lines[idx])

def norm(ru):
    return (ru.replace('—', '-').replace('–', '-')
              .replace('“', '"').replace('”', '"')
              .replace('‘', "'").replace('’', "'")
              .replace('…', '...'))

def rot13_bytes(bs):
    out = bytearray(bs)
    for i, b in enumerate(out):
        if 65 <= b <= 90:
            out[i] = 65 + (b - 65 + 13) % 26
        elif 97 <= b <= 122:
            out[i] = 97 + (b - 97 + 13) % 26
    return bytes(out)

datas = {fn: bytearray(gzip.decompress((GAME / 'data' / fn).read_bytes())) for fn in FILES}
orig_lens = {fn: len(d) for fn, d in datas.items()}

patched_plain = 0
patched_rot = 0
missing = []
overflow = []
per_file = {fn: 0 for fn in FILES}

for idx in sorted(DLG):
    en = en_of(idx)
    ru = norm(DLG[idx])
    try:
        enc = G.encode(ru)
    except Exception as e:
        missing.append((idx, f'encode: {e}'))
        continue
    if len(enc) > len(en):
        overflow.append((idx, len(en), len(enc), ru))
        continue
    pad = b' ' * (len(en) - len(enc))
    forms = [
        ('plain', en.encode('ascii'), enc + pad),
        ('rot13', rot13(en).encode('ascii'), rot13_bytes(enc) + pad),
    ]
    hits_any = 0
    for form_name, stored_en, stored_ru in forms:
        pat = len(stored_en).to_bytes(4, 'little') + stored_en
        for fn in FILES:
            data = datas[fn]
            i = data.find(pat)
            while i >= 0:
                data[i+4:i+4+len(stored_en)] = stored_ru
                hits_any += 1
                per_file[fn] += 1
                if form_name == 'plain':
                    patched_plain += 1
                else:
                    patched_rot += 1
                i = data.find(pat, i + 1)
    if hits_any == 0:
        missing.append((idx, en[:80]))

print(f'entries: {len(DLG)}')
print(f'patched plain={patched_plain} rot13={patched_rot}')
print('per file:', per_file)
print(f'missing: {len(missing)}')
for m in missing[:40]:
    print(' MISSING', m)
print(f'overflow: {len(overflow)}')
for o in overflow[:20]:
    print(' OVERFLOW', o)

for fn in FILES:
    data = datas[fn]
    assert len(data) == orig_lens[fn], fn
    gz = gzip.compress(bytes(data), compresslevel=9, mtime=0)
    assert len(gzip.decompress(gz)) == len(data)
    (GAME / 'data' / fn).write_bytes(gz)
    (WORK / f'{fn[:-4]}_ru.bin').write_bytes(gz)
    print(fn, 'installed', len(gz))
print('DIALOGUE PATCH DONE')
