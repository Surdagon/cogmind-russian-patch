"""Phase13: STATUS screen labels (CInfo cluster @8400704-8401440),
on probe31 exe. Display literals only; uppercase database keys
(PARTS/ROBOTS/LIST) left untouched.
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
    print(f'{label} @{off}: {old[:30]!r} -> {ru[:30]!r}')

P = [
    (8400704, b'/ S T A T U S /', '/ СТАТУС /', 'stTitle'),
    (8400720, b'/ D A T A /', '/ ДАННЫЕ /', 'dataTitle'),
    (8400796, b'Overview', 'ОБЗОР', 'stOverview'),
    (8400812, b'Rating', 'РЕЙТ.', 'stRating'),
    (8400820, b' OK ', ' ОК ', 'stOk'),
    (8400848, b'Mass', 'ВЕС', 'stMass'),
    (8400868, b'Speed', 'СКОР.', 'stSpeed'),
    (8400880, b'Core Exposure', 'ОТКРЫТ. ЯДРА', 'stExposure'),
    (8400900, b'Inventory', 'ИНВЕНТ.', 'stInventory'),
    (8400916, b'Parts Database', 'БАЗА ЧАСТЕЙ', 'stPartsDb'),
    (8400932, b'Schematics', 'СХЕМЫ', 'stSchematics'),
    (8400960, b'Studies', 'ИЗУЧ.', 'stStudies'),
    (8400976, b'Analyses', 'АНАЛИЗЫ', 'stAnalyses'),
    (8401000, b'Energy', 'ЭНЕРГ.', 'stEnergyHead'),
    (8401012, b'Supply', 'ПОДАЧА', 'stSupply'),
    (8401028, b'Upkeep', 'РАСХОД', 'stUpkeep1'),
    (8401060, b'Movement', 'ДВИЖ.', 'stMove1'),
    (8401072, b'Matter', 'МАТЕР.', 'stMatterHead'),
    (8401084, b'Upkeep', 'РАСХОД', 'stUpkeep2'),
    (8401096, b'Heat', 'ЖАР', 'stHeatHead'),
    (8401108, b'Dissipation', 'ОТВОД', 'stDissipation'),
    (8401128, b'Generation', 'ГЕНЕРАЦ.', 'stGeneration'),
    (8401164, b'Movement', 'ДВИЖ.', 'stMove2'),
    (8401180, b'Scanning', 'СКАН', 'stScanningHead'),
    (8401192, b'Visual', 'ЗРЕНИЕ', 'stVisual'),
    (8401204, b'Robots', 'РОБОТЫ', 'stRobots'),
    (8401216, b' Detail', ' ДЕТАЛЬ', 'stDetail'),
    (8401232, b'Terrain', 'МЕСТН.', 'stTerrain'),
    (8401248, b' Density', ' ПЛОТН.', 'stDensity'),
    (8401260, b'Resistances', 'СОПРОТИВ.', 'stResistHead'),
    (8401284, b'None', 'НЕТ', 'stNone1'),
    (8401296, b'MORE (', 'ЕЩЁ (', 'stMore1'),
    (8401304, b'Modifiers', 'МОДИФ.', 'stModifiersHead'),
    (8401320, b'Energy', 'ЭНЕРГ.', 'stEnergyMod'),
    (8401336, b'Kinetic', 'КИНЕТ.', 'stKineticMod'),
    (8401352, b'Melee', 'МИЛИ', 'stMeleeMod'),
    (8401364, b'None', 'НЕТ', 'stNone2'),
    (8401372, b'(transmission)', '(передача)', 'stTransmission'),
    (8401388, b' to disintegration)', ' до распада)', 'stDisintegration'),
    (8401408, b'turn', 'ход', 'stTurn'),
    (8401432, b' damage, ', ' урона, ', 'stDamageFrag'),
    (8401820, b'MORE (', 'ЕЩЁ (', 'dataMore'),
]
for off, old, ru, lbl in P:
    patch_at(off, old, ru, lbl)

print(f'STATUS patches done: {len(P)}')
EXE.write_bytes(bytes(data))
(WORK / 'COGMIND_probe32.exe').write_bytes(bytes(data))
print('hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12], 'installed')
