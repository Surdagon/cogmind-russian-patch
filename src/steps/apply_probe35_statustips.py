"""Phase16: STATUS-screen stat tooltips (exe @8162xxx), on probe34 exe.
These are the STATUS-specific context-help texts not covered by
probe29's DATA-panel tooltip set.
"""
import os, pathlib, hashlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import glyphs_ru as G

GAME = pathlib.Path(os.environ['COGMIND_DIR'])
SRC = pathlib.Path(__file__).resolve().parent.parent
BACKUP = pathlib.Path(os.environ['COGMIND_BACKUP'])
WORK = pathlib.Path(os.environ['COGMIND_WORK'])
LAB = SRC
EXE = GAME / 'COGMIND.exe'
data = bytearray(EXE.read_bytes())
print('base hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12])

def patch_at(off, old, ru, label):
    if isinstance(old, str):
        old = old.encode('ascii')
    enc = G.encode(ru)
    assert len(enc) <= len(old), (label, ru, len(enc), len(old))
    assert bytes(data[off:off+len(old)]) == old, (label, off, bytes(data[off:off+len(old)]))
    data[off:off+len(old)] = enc + b' ' * (len(old) - len(enc))
    print(f'{label} @{off}: {old[:40]!r} -> {ru[:40]!r}')

P = [
    (8162112, b'Robot variants for which currently have a Complex 0b10 record, conferring +5% to hit and +10% damage against it, a -5% to its accuracy when under fire from one.',
     'Варианты роботов с записью в Комплексе 0b10: +5% к попаданию и +10% к урону по ним, -5% к их точности под огнём.', 'tipAnalyses'),
    (8162312, b'Acquired component studies, where each gains a permanent usage bonus depending on the type of part.',
     'Изученные компоненты: каждый даёт постоянный бонус применения по типу части.', 'tipStudies'),
    (8162412, b'The database indexes all currently recognized items.',
     'База данных индексирует все распознанные предметы.', 'tipPartsDb'),
    (8162504, b'Inventory content vs. capacity. Items held in inventory do not count towards total mass, so always carry as many spare parts as possible.',
     'Содержимое инвентаря vs объём. Предметы в инвентаре не идут в общую массу: носите как можно больше запчастей.', 'tipInventory'),
    (8162656, b'Exposure represents the chance that a successful incoming attack will hit the core. Attach more high-coverage parts to reduce this value and protect the core from damage.',
     'Открытость - шанс, что успешная атака попадёт в ядро. Ставьте части с высоким покрытием, чтобы снизить значение и защитить ядро.', 'tipExposure'),
    (8162840, b'Speed is represented as a percentage of "average" speed (100%). In tactical HUD mode, the actual time cost to move one space is shown in parenthesis (thus higher values are slower).',
     'Скорость - в % от "средней" (100%). В тактич. HUD в скобках - реальное время хода на 1 клетку (больше = медленнее).', 'tipSpeed'),
]
for off, old, ru, lbl in P:
    patch_at(off, old, ru, lbl)

print(f'STATUS tooltips patched: {len(P)}')
EXE.write_bytes(bytes(data))
(WORK / 'COGMIND_probe35.exe').write_bytes(bytes(data))
print('hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12], 'installed')
