"""Probe19: wide-map RU range via code-cave hook on builder call #5.
Cave placed in loadCharmap error branch (0x42ECC3, taken only on font-load
failure). Cave: original call + builder(idx,192,255,0,6) + builder(idx,183,184,23,5)
+ jmp back. The 183-184 range (lowercase ю/я, cell==code via row5 col23
in the 32-col sheet) was missing from the original 192-255 mapping:
those glyphs were invisible in wide-builder UI text (STATUS tooltips)
and dialog rendering referencing them could crash. A single 183-255
range (73 codes) was tried first and crashed at BS::initialize, so
two calls are used (64 + 2 codes).
Plus movzx HUD patches, RU text sheet, pristine config.
"""
import os, pathlib, zipfile, io, hashlib, shutil, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import pefile
from PIL import Image
import glyphs_ru as G

GAME = pathlib.Path(os.environ['COGMIND_DIR'])
SRC = pathlib.Path(__file__).resolve().parent.parent
BACKUP = pathlib.Path(os.environ['COGMIND_BACKUP'])
WORK = pathlib.Path(os.environ['COGMIND_WORK'])
LAB = SRC
BACKUP_EXE = BACKUP / 'COGMIND.exe'
ORIG_X = BACKUP / 'cogmind.x'
ORIG_CFG = BACKUP / '_config.xt'
ORIG_HASH = '6D24C525C12DE38F3FC21017B023F22EA6D3EC94E3B160D83EF0570327701666'
TEXT_FONT = 'data/fonts/cogmind6x12_smallcaps.png'
HOOK_SITE = 0x424B84
CAVE_VA = 0x42ECC3
BUILDER = 0x425F40

assert hashlib.sha256(BACKUP_EXE.read_bytes()).hexdigest().upper() == ORIG_HASH
pe = pefile.PE(str(BACKUP_EXE))
base = pe.OPTIONAL_HEADER.ImageBase
data = bytearray(BACKUP_EXE.read_bytes())

def va2off(va):
    rva = va - base
    for s in pe.sections:
        if s.VirtualAddress <= rva < s.VirtualAddress + s.Misc_VirtualSize:
            return s.PointerToRawData + (rva - s.VirtualAddress)
    raise ValueError(hex(va))

def patch_bytes(va, old, new, label):
    off = va2off(va)
    assert bytes(data[off:off + len(old)]) == old, (label, hex(va))
    data[off:off + len(old)] = new
    print(f'{label} @{va:#x}: {old.hex(" ")} -> {new.hex(" ")}')

patch_bytes(0x00429853, bytes([0x0F, 0xBE, 0x08]), bytes([0x0F, 0xB6, 0x08]), 'movzx1')
patch_bytes(0x0042988D, bytes([0x0F, 0xBE, 0x45, 0xC7]), bytes([0x0F, 0xB6, 0x45, 0xC7]), 'movzx2')

def rel32(src_next, dst):
    return (dst - src_next).to_bytes(4, 'little', signed=True)

cave = bytearray()
cave += b'\xe8' + rel32(CAVE_VA + len(cave) + 5, BUILDER)          # original call
cave += bytes([0x8B, 0x85, 0xA8, 0xFC, 0xFF, 0xFF])                  # mov eax,[ebp-0x358]
cave += b'\x6a\x06' + b'\x6a\x00'                                   # push 6 (row), push 0 (col)
cave += b'\x68\xff\x00\x00\x00' + b'\x68\xc0\x00\x00\x00'           # push 255, push 192
cave += b'\x50'                                                     # push eax (idx)
cave += bytes([0x8B, 0x8D, 0x5C, 0xFB, 0xFF, 0xFF])                  # mov ecx,[ebp-0x4A4]
cave += b'\xe8' + rel32(CAVE_VA + len(cave) + 5, BUILDER)          # RU call 192-255
cave += bytes([0x8B, 0x85, 0xA8, 0xFC, 0xFF, 0xFF])                  # mov eax,[ebp-0x358]
cave += b'\x6a\x05' + b'\x6a\x17'                                   # push 5 (row), push 23 (col)
cave += b'\x68\xb8\x00\x00\x00' + b'\x68\xb7\x00\x00\x00'           # push 184, push 183
cave += b'\x50'                                                     # push eax (idx)
cave += bytes([0x8B, 0x8D, 0x5C, 0xFB, 0xFF, 0xFF])                  # mov ecx,[ebp-0x4A4]
cave += b'\xe8' + rel32(CAVE_VA + len(cave) + 5, BUILDER)          # RU call 183-184
cave += b'\xe9' + rel32(CAVE_VA + len(cave) + 5, HOOK_SITE + 5)    # jmp back
print(f'cave {len(cave)} bytes at {CAVE_VA:#x}: {cave.hex(" ")}')
coff = va2off(CAVE_VA)
print('cave orig bytes head:', bytes(data[coff:coff+8]).hex(' '))
data[coff:coff + len(cave)] = cave

site_off = va2off(HOOK_SITE)
assert bytes(data[site_off:site_off+5]) == bytes([0xE8, 0xB7, 0x13, 0x00, 0x00])
data[site_off:site_off + 5] = b'\xe9' + rel32(HOOK_SITE + 5, CAVE_VA)
print(f'hooked @{HOOK_SITE:#x} -> {CAVE_VA:#x}')

(GAME / 'COGMIND.exe').write_bytes(bytes(data))
print('exe hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12])

zin = zipfile.ZipFile(ORIG_X)
im = Image.open(io.BytesIO(zin.read(TEXT_FONT))).convert('RGBA')
for code, cell in G.build_glyphs(im).items():
    c, r = code % G.COLS, code // G.COLS
    im.paste(cell, (c * G.GW, r * G.GH))
buf = io.BytesIO(); im.save(buf, format='PNG')
out_x = LAB / 'cogmind_probe19.x'
with zipfile.ZipFile(out_x, 'w', zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        zi = zipfile.ZipInfo(filename=item.filename, date_time=item.date_time)
        zi.compress_type = zipfile.ZIP_DEFLATED
        zi.external_attr = item.external_attr
        if item.filename == TEXT_FONT:
            zout.writestr(zi, buf.getvalue())
        elif item.filename.endswith('/'):
            zout.writestr(zi, b'')
        else:
            zout.writestr(zi, zin.read(item.filename))
zin.close()
shutil.copyfile(out_x, GAME / 'cogmind.x')
shutil.copyfile(ORIG_CFG, GAME / 'data' / 'fonts' / '_config.xt')
print('probe19 installed')
