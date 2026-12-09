"""Phase3A-2: DATA panel literals (8402068+ region) on probe22 exe."""
import os, pathlib, hashlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import glyphs_ru as G

GAME = pathlib.Path(os.environ['COGMIND_DIR'])
SRC = pathlib.Path(__file__).resolve().parent.parent
BACKUP = pathlib.Path(os.environ['COGMIND_BACKUP'])
WORK = pathlib.Path(os.environ['COGMIND_WORK'])
LAB = SRC
BASE = WORK / 'COGMIND_probe22.exe'
EXE = GAME / 'COGMIND.exe'
data = bytearray(BASE.read_bytes())
print('base', hashlib.sha256(bytes(data)).hexdigest().upper()[:12])

P = [
 (8402068, b'Overview', 'ОБЗОР'),
 (8402080, b'Type', 'ТИП'),
 (8402092, b'Inventory', 'ИНВЕНТАРЬ'),
 (8402112, b'Slot', 'СЛОТ'),
 (8402124, b'Mass', 'ВЕС'),
 (8402136, b'Mass', 'ВЕС'),
 (8402144, b'Mass', 'ВЕС'),
 (8402152, b'Battery', 'БАТАРЕЯ'),
 (8402164, b'Field Strength', 'НАПРЯЖ. ПОЛЯ'),
 (8402184, b' FAULTY PROTOTYPE ', ' БРАК. ПРОТОТИП'),
 (8402204, b' PROTOTYPE ', ' ПРОТОТИП '),
 (8402216, b' CONSTRUCT ', ' КОНСТРУКТ '),
 (8402228, b' ALIEN ', ' ЧУЖОЙ '),
 (8402236, b'Standard', 'СТАНДАРТ'),
 (8402248, b'Rating', 'РЕЙТ.'),
 (8402276, b'Integrity', 'ЦЕЛОСТН.'),
 (8402308, b'Coverage', 'ПОКРЫТИЕ'),
 (8402320, b'Coverage', 'ПОКРЫТИЕ'),
 (8402336, b' UNSTABLE ', ' НЕСТАБ. '),
 (8402348, b' DETERIORATING ', ' ИЗНАШИВАЕТСЯ '),
 (8402396, b' COLLECTING ', 'СОБИРАЕТ '),
 (8402412, b' DROP ', ' СБРОС'),
 (8402420, b' OVERLOAD ', ' ПЕРЕГРУЗ '),
 (8402436, b' DISPOSABLE ', ' ОДНОРАЗ. '),
 (8402452, b' THROWABLE ', ' МЕТАТЕЛЬН.'),
 (8402464, b' INTEGRATED ', ' ВСТРОЕН. '),
 (8402480, b' FRAGILE ', ' ХРУПКИЙ '),
 (8402492, b' ACTIVE ', ' АКТИВ. '),
 (8402504, b' INTEGRATING ', ' ИНТЕГРАЦИЯ '),
 (8402520, b' NON-FUNCTIONAL ', ' НЕ РАБОТАЕТ '),
 (8402540, b' MALFUNCTIONING ', ' НЕИСПРАВЕН '),
 (8402560, b' RIGGED ', ' ЗАМИН. '),
 (8402572, b' CORRUPTED ', ' ПОВРЕЖД. '),
 (8402588, b' DISABLED ', ' ОТКЛЮЧ. '),
 (8402600, b' CHARGING ', ' ЗАРЯДКА '),
 (8402612, b' INTEGRATED ', ' ВСТРОЕН. '),
 (8402628, b' FRAGILE ', ' ХРУПКИЙ '),
 (8402640, b' INACTIVE ', ' НЕАКТИВ. '),
 (8402652, b'State', 'СОСТ.'),
 (8402660, b'Active Upkeep', 'АКТ. РАСХОДЫ'),
 (8402680, b'Energy', 'ЭНЕРГ.'),
 (8402696, b'Matter', 'МАТЕР.'),
 (8402712, b'Heat', 'ТЕПЛ'),
 (8402728, b'Power', 'ЭНЕРГ'),
 (8402740, b'Supply', 'ПОДАЧА'),
 (8402760, b'Storage', 'НАКОП.'),
 (8402772, b'Stability', 'СТАБИЛ.'),
 (8402788, b'Propulsion', 'ДВИГАТЕЛЬ'),
 (8402800, b'Time/Move', 'ВРЕМЯ/ХОД'),
 (8402816, b'Drag', 'ТОРМ'),
 (8402824, b' Mod/Extra', ' ДОП.'),
 (8402840, b'Energy', 'ЭНЕРГ.'),
 (8402860, b'Heat', 'ТЕПЛ'),
 (8402880, b'Support', 'ПОДДЕРЖ'),
 (8402896, b' Penalty', ' ШТРАФ'),
 (8402916, b'Special', 'СПЕЦ.'),
 (8402932, b'Burnout', 'ВЫГОР.'),
 (8402944, b'Shot', 'ВЫСТ'),
 (8402956, b'Range', 'ДАЛЬ'),
 (8402968, b'Energy', 'ЭНЕРГ.'),
 (8402988, b'Matter', 'МАТЕР.'),
 (8403004, b'Heat', 'ТЕПЛ'),
 (8403024, b'Recoil', 'ОТДАЧА'),
 (8403036, b'Targeting', 'ПРИЦЕЛИВ.'),
 (8403056, b'Delay', 'ПАУЗА'),
 (8403068, b'Stability', 'СТАБИЛ.'),
 (8403088, b'Waypoints', 'ВЕЙПОИНТЫ'),
 (8403232, b'Explosion', 'ВЗРЫВ'),
 (8403252, b'Radius', 'РАДИУС'),
 (8403284, b'Radius', 'РАДИУС'),
 (8403292, b'Damage', 'УРОН'),
 (8403308, b' Falloff', ' ЗАТУХ.'),
 (8403324, b' Chunks', ' ЧАСТИ'),
 (8403336, b'Type', 'ТИП'),
 (8403356, b'Heat Transfer', 'ТЕПЛООТДАЧА'),
 (8403392, b'Spectrum', 'СПЕКТР'),
 (8403412, b'Disruption', 'СРЫВ СИГН.'),
 (8403432, b'Salvage', 'УТИЛЬ'),
 (8403440, b'Projectile', 'СНАРЯД'),
 (8403480, b'Damage', 'УРОН'),
 (8403488, b'Type', 'ТИП'),
 (8403500, b'Critical', 'КРИТ.'),
 (8403544, b'Penetration', 'ПРОБИТИЕ'),
 (8403572, b'Heat Transfer', 'ТЕПЛООТДАЧА'),
 (8403608, b'Spectrum', 'СПЕКТР'),
 (8403628, b'Disruption', 'СРЫВ СИГН.'),
 (8403648, b'Salvage', 'УТИЛЬ'),
 (8403656, b'Attack', 'АТАКА'),
]
for off, old, ru in P:
    enc = G.encode(ru)
    assert len(enc) <= len(old), (off, old, ru, len(enc))
    assert bytes(data[off:off+len(old)]) == old, (off, old, bytes(data[off:off+len(old)]))
    data[off:off+len(old)] = enc + b' ' * (len(old) - len(enc))
print(f'patched {len(P)} DATA literals')
EXE.write_bytes(bytes(data))
(WORK / 'COGMIND_probe23.exe').write_bytes(bytes(data))
print('hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12], 'installed')
