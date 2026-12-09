"""Phase2B: paint RU glyphs into every TEXT font sheet in cogmind.x.
Homoglyphs copied from each sheet's own Latin cells; crafted letters scaled
from 6x12 designs. Only into blank cells. Starts from pristine orig zip;
preserves probe19's painted 6x12 smallcaps (same result via same builder).
"""
import os, pathlib, zipfile, io, re, shutil, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from PIL import Image
import glyphs_ru as G

GAME = pathlib.Path(os.environ['COGMIND_DIR'])
SRC = pathlib.Path(__file__).resolve().parent.parent
BACKUP = pathlib.Path(os.environ['COGMIND_BACKUP'])
WORK = pathlib.Path(os.environ['COGMIND_WORK'])
LAB = SRC
ORIG_X = BACKUP / 'cogmind.x'
CFG = BACKUP / '_config.xt'

# collect text sheet files from config (active lines, Text column = field 2)
text_files = set()
for line in CFG.read_text(errors='replace').splitlines():
    if line.startswith('//') or not line.strip():
        continue
    parts = line.split()
    if len(parts) < 3:
        continue
    f = parts[1].strip('"')
    if f.startswith('[') or f.startswith('<'):
        continue  # derived multiplier set; base sheet covered by its own line
    if f:
        text_files.add(f + '.png')
print(f'text sheets from config: {len(text_files)}')

zin = zipfile.ZipFile(ORIG_X)
zip_names = set(zin.namelist())
missing = [f for f in sorted(text_files) if f'data/fonts/{f}' not in zip_names]
print('missing in zip:', missing)

# base 6x12 designs for scaling
base_im = Image.open(io.BytesIO(zin.read('data/fonts/cogmind6x12_smallcaps.png'))).convert('RGBA')
base_glyphs = G.build_glyphs(base_im)

HOMOGLYPH_LOWER = {'а': 96, 'е': 100, 'о': 110, 'р': 111, 'с': 98, 'х': 119}

def cell(sheet, idx, gw, gh, cols):
    c, r = idx % cols, idx // cols
    return sheet.crop((c*gw, r*gh, (c+1)*gw, (r+1)*gh))

def is_blank(sheet, idx, gw, gh, cols):
    crop = cell(sheet, idx, gw, gh, cols)
    return all(sum(p[:3]) <= 80 for p in crop.getdata())

def paint_sheet(sheet, gw, gh):
    cols = sheet.size[0] // gw
    rows = sheet.size[1] // gh
    painted, skipped = 0, []
    # uppercase
    for ch, code in zip(G.UPPER, G.UPPER_CODES):
        if not (0 <= code < cols*rows):
            skipped.append((code, 'range')); continue
        if not is_blank(sheet, code, gw, gh, cols):
            skipped.append((code, 'occupied')); continue
        if ch in G.HOMOGLYPH:
            g = cell(sheet, G.HOMOGLYPH[ch], gw, gh, cols).copy()
            if is_blank(Image.new('RGBA', (gw, gh)), 0, gw, gh, 1):
                pass
        else:
            g = base_glyphs[code].resize((gw, gh), Image.NEAREST)
        c, r = code % cols, code // cols
        sheet.paste(g, (c*gw, r*gh))
        painted += 1
    # lowercase
    for ch, code in zip(G.LOWER, G.LOWER_CODES):
        if not (0 <= code < cols*rows):
            skipped.append((code, 'range')); continue
        if not is_blank(sheet, code, gw, gh, cols):
            skipped.append((code, 'occupied')); continue
        if ch in HOMOGLYPH_LOWER:
            src = HOMOGLYPH_LOWER[ch]
            if is_blank(sheet, src, gw, gh, cols):
                g = base_glyphs[code].resize((gw, gh), Image.NEAREST)
            else:
                g = cell(sheet, src, gw, gh, cols).copy()
        else:
            g = base_glyphs[code].resize((gw, gh), Image.NEAREST)
        c, r = code % cols, code // cols
        sheet.paste(g, (c*gw, r*gh))
        painted += 1
    return painted, skipped

repl = {}
for f in sorted(text_files):
    name = f'data/fonts/{f}'
    if name not in zip_names:
        continue
    m = re.search(r'(\d+)x(\d+)', f)
    if not m:
        print('skip (no size in name):', f); continue
    gw, gh = int(m.group(1)), int(m.group(2))
    sheet = Image.open(io.BytesIO(zin.read(name))).convert('RGBA')
    if sheet.size[0] % gw or sheet.size[1] % gh:
        print(f'skip (dims mismatch {f} {sheet.size} vs {gw}x{gh})'); continue
    painted, skipped = paint_sheet(sheet, gw, gh)
    buf = io.BytesIO(); sheet.save(buf, format='PNG')
    repl[name] = buf.getvalue()
    print(f'{f}: painted {painted}/66, skipped {len(skipped)} {skipped[:6]}')

out_x = WORK / 'cogmind_ru_allfonts.x'
with zipfile.ZipFile(out_x, 'w', zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        # preserve original ZipInfo (date_time etc.) for deterministic rebuilds
        zi = zipfile.ZipInfo(filename=item.filename, date_time=item.date_time)
        zi.compress_type = zipfile.ZIP_DEFLATED
        zi.external_attr = item.external_attr
        if item.filename in repl:
            zout.writestr(zi, repl[item.filename])
        elif item.filename.endswith('/'):
            zout.writestr(zi, b'')
        else:
            zout.writestr(zi, zin.read(item.filename))
zin.close()
shutil.copyfile(out_x, GAME / 'cogmind.x')
print(f'installed all-fonts zip ({len(repl)} sheets painted)')
