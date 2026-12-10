"""Cyrillic glyph designs for Cogmind 6x12 smallcaps text sheet.
Body occupies cell rows 3..9 (7 rows), cols 0..4 (col5 padding), white on black.
Homoglyphs are copied from Latin cells instead of hand-drawn.
Lowercase = uppercase body with row index 2 dropped, placed at rows 4..9
(mirrors how Latin lowercase sits in this sheet). Ё/Й get dots above.
"""
from PIL import Image

GW, GH, COLS = 6, 12, 32
BODY_TOP = 3  # first body row in cell for uppercase

# Russian alphabet order (33 letters incl Ё)
UPPER = 'АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ'
LOWER = 'абвгдеёжзийклмнопрстуфхцчшщъыьэюя'
UPPER_CODES = list(range(192, 192 + 33))                     # 192..224
LOWER_CODES = list(range(225, 256)) + [183, 184]              # 225..255,183,184

# Homoglyph letter -> Latin source cell in pristine sheet (A=64 .. Z=89)
HOMOGLYPH = {
    'А': 64, 'В': 65, 'Е': 68, 'К': 74, 'М': 76, 'Н': 71, 'О': 78,
    'Р': 79, 'С': 66, 'Т': 83, 'У': 88, 'Х': 87,
}

# Hand-crafted bodies: exactly 7 rows x 5 cols (no Ё/Й: built specially)
CRAFT = {
'Б': ['..###', '#..##', '####.', '#...#', '#...#', '#...#', '.###.'],
'Г': ['#####', '#....', '#....', '#....', '#....', '#....', '#....'],
'Д': ['..##.', '..##.', '..##.', '#####', '#...#', '#...#', '#####'],
'Ж': ['#.#.#', '#.#.#', '.###.', '..#..', '.###.', '#.#.#', '#.#.#'],
'З': ['.####', '#...#', '..###', '....#', '#...#', '#...#', '.####'],
'И': ['#...#', '#...#', '#..##', '#.#.#', '##..#', '#...#', '#...#'],
'Л': ['#....', '#....', '#.#..', '#.#..', '#..#.', '#..#.', '#...#'],
'П': ['#####', '#...#', '#...#', '#...#', '#...#', '#...#', '#...#'],
'Ф': ['.###.', '#...#', '#.#.#', '.###.', '#.#.#', '#...#', '.###.'],
'Ц': ['#...#', '#...#', '#...#', '#...#', '#...#', '#####', '..#..'],
'Ч': ['#...#', '##..#', '#####', '....#', '....#', '....#', '....#'],
'Ш': ['#.#.#', '#.#.#', '#.#.#', '#.#.#', '#.#.#', '#.#.#', '#####'],
'Щ': ['#.#.#', '#.#.#', '#.#.#', '#.#.#', '#.#.#', '##.##', '#.###'],
'Ъ': ['#####', '....#', '.####', '....#', '....#', '.####', '..###'],
'Ы': ['#...#', '#...#', '###.#', '#...#', '#...#', '###.#', '.##.#'],
'Ь': ['#....', '#....', '#....', '####.', '#...#', '#...#', '#####'],
'Э': ['.####', '#....', '.####', '....#', '....#', '.####', '#....'],
'Ю': ['#...#', '#...#', '#####', '#.#.#', '#####', '#...#', '#...#'],
'Я': ['.####', '#...#', '.####', '..#.#', '.#..#', '.#..#', '#...#'],
}

def cell_crop(im, idx):
    c, r = idx % COLS, idx // COLS
    return im.crop((c * GW, r * GH, (c + 1) * GW, (r + 1) * GH))

def body_from_craft(rows):
    """7x5 strings -> 6x12 cell image (white on black)."""
    im = Image.new('RGBA', (GW, GH), (0, 0, 0, 255))
    px = im.load()
    assert len(rows) == 7 and all(len(r) == 5 for r in rows)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == '#':
                px[x, BODY_TOP + y] = (255, 255, 255, 255)
    return im

def add_dots(cell, rows):
    """rows: cell-row indices where dots (cols1,3) are drawn."""
    px = cell.load()
    for y in rows:
        for x in (1, 3):
            px[x, y] = (255, 255, 255, 255)
    return cell

# Letters whose identity sits in body row 2 (dropped by default for
# lowercase): drop a duplicate stem/wall row instead so the small
# variant stays legible.
DROP_ROW = {'Ч': 4, 'Ю': 5, 'Б': 5, 'З': 4, 'Ь': 1}

def small_variant(upper_cell, drop=2):
    """Uppercase cell -> lowercase cell: drop one body row, sit at rows4..9."""
    out = Image.new('RGBA', (GW, GH), (0, 0, 0, 255))
    src = upper_cell.load()
    dst = out.load()
    body = []
    for y in range(7):
        body.append([src[x, BODY_TOP + y] for x in range(GW)])
    body = body[:drop] + body[drop+1:]  # drop one row -> 6 rows
    for i, row in enumerate(body):
        for x in range(GW):
            dst[x, 4 + i] = row[x]
    return out

def build_glyphs(pristine_sheet):
    """Returns dict code -> 6x12 RGBA cell for all RU letters."""
    out = {}
    upper_cells = {}
    for ch, code in zip(UPPER, UPPER_CODES):
        if ch in HOMOGLYPH:
            cell = cell_crop(pristine_sheet, HOMOGLYPH[ch]).copy()
        elif ch == 'Ё':
            cell = cell_crop(pristine_sheet, HOMOGLYPH['Е']).copy()
            cell = add_dots(cell, rows=(1, 2))
        elif ch == 'Й':
            cell = body_from_craft(CRAFT['И'])
            cell = add_dots(cell, rows=(1, 2))
        else:
            cell = body_from_craft(CRAFT[ch])
        upper_cells[ch] = cell
        out[code] = cell
    for ch, code in zip(LOWER, LOWER_CODES):
        up = ch.upper()
        cell = small_variant(upper_cells[up], DROP_ROW.get(up, 2))
        if up in ('Ё', 'Й'):
            cell = add_dots(cell, rows=(2, 3))
        out[code] = cell
    return out

# --- codec ---
ENC = {}
for ch, code in zip(UPPER, UPPER_CODES):
    ENC[ch] = code
for ch, code in zip(LOWER, LOWER_CODES):
    ENC[ch] = code

def encode(text):
    """Russian text -> bytes (CM-RU1). ASCII printable passes through."""
    bs = bytearray()
    for ch in text:
        if ch in ENC:
            bs.append(ENC[ch])
        elif ord(ch) < 128:
            bs.append(ord(ch))
        else:
            raise ValueError(f'cannot encode {ch!r}')
    return bytes(bs)

def decode(bs):
    rev = {v: k for k, v in ENC.items()}
    return ''.join(rev.get(b, chr(b)) for b in bs)
