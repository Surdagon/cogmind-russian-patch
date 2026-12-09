"""Phase6: entity DATA panel + SCAN literals on probe24 exe (same-length).
Entity DATA cluster (8401448+), damage-type names, alignment names,
size names, entity status names, class display-name tables (79506xx-79532xx,
offset-scoped), SCAN tags and Base Hit labels.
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
    print(f'{label} @{off}: {old!r} -> {ru!r}')

# --- entity DATA panel cluster ---
for off, old, ru, lbl in [
    (8401448, b'Overview', 'ОБЗОР', 'dOverview'),
    (8401460, b'Class', 'КЛАСС', 'dClass'),
    (8401468, b'Size', 'РАЗМ', 'dSize'),
    (8401476, b'Rating', 'РЕЙТ.', 'dRating'),
    (8401492, b'ID', 'ИД', 'dID'),
    (8401508, b'Running', 'БЕЖИТ', 'dRunning'),
    (8401516, b'Weaving', 'УВОРОТ', 'dWeaving'),
    (8401524, b'Immobile', 'НЕПОДВ.', 'dImmobile'),
    (8401544, b'Movement', 'ДВИЖЕНИЕ', 'dMovement'),
    (8401556, b'Core Integrity', 'ЦЕЛОСТН. ЯДРА', 'dCoreInt'),
    (8401604, b'Core Temp', 'ТЕМП.ЯДРА', 'dCoreTemp'),
    (8401616, b'Core Exposure', 'ВЫСТАВ. ЯДРА', 'dCoreExp'),
    (8401640, b'Salvage Potential', 'ЦЕННОСТЬ ЛОМА', 'dSalvage'),
    (8401660, b'Armament', 'ВООРУЖ.', 'dArmament'),
    (8401672, b'None', 'НЕТ.', 'dNone'),
    (8401700, b'Inventory (', 'ИНВЕНТАРЬ (', 'dInv'),
    (8401712, b'Empty', 'ПУСТО', 'dEmpty'),
    (8401736, b'Depleted', 'ПУСТО.', 'dDepleted'),
    (8401752, b'Components', 'КОМПОНЕНТЫ', 'dComponents'),
    (8401780, b'Resistances', 'СОПРОТИВЛ.', 'dResist'),
    (8401804, b'IMMUNE', 'ИММУН.', 'dImmune'),
    (8401828, b'Fabrication', 'ФАБРИКАЦИЯ', 'dFab'),
    (8401900, b'ANALYSIS', 'АНАЛИЗ', 'dAnalysis'),
    (8401912, b'TRAITS', 'ЧЕРТЫ', 'dTraits'),
    (8401920, b'NAME', 'ИМЯ', 'dName'),
    (8401976, b'No Image Data', 'НЕТ КАРТИНКИ', 'dNoImg'),
    (8401992, b'No Analysis Data', 'НЕТ АНАЛИЗА', 'dNoAnalysis'),
]:
    patch_at(off, old, ru, lbl)

# --- damage type names table ---
for off, old, ru, lbl in [
    (7956592, b'Phasic', 'ФАЗН.', 'dtPhasic'),
    (7956600, b'Entropic', 'ЭНТРОП.', 'dtEntropic'),
    (7956612, b'Piercing', 'ПРОБИВ.', 'dtPiercing'),
    (7956624, b'Slashing', 'РЕЖУЩИЙ', 'dtSlashing'),
    (7956636, b'Impact', 'УДАРН.', 'dtImpact'),
    (7956644, b'Electromagnetic', 'ЭЛЕКТРОМАГН.', 'dtEM'),
    (7956660, b'Explosive', 'ВЗРЫВНОЙ', 'dtExplosive'),
    (7956672, b'Thermal', 'ТЕПЛОВ.', 'dtThermal'),
    (7956680, b'Kinetic', 'КИНЕТ.', 'dtKinetic'),
]:
    patch_at(off, old, ru, lbl)

# --- alignment display names + SCAN tags ---
patch_at(7948624, b' FRIENDLY ', ' СОЮЗНЫЙ ', 'alFriendly')
patch_at(7948636, b' NEUTRAL ', ' НЕЙТРАЛ ', 'alNeutral')
patch_at(7948648, b' HOSTILE ', ' ВРАЖДЕБ ', 'alHostile')
patch_at(8395616, b'(HOSTILE)', '(ВРАЖД.)', 'scanHostile')
patch_at(8395628, b'(FRIENDLY)', '(СОЮЗНЫЙ)', 'scanFriendly')
patch_at(8395568, b'Emergency Access', 'АВАРИЙНЫЙ ДОСТУП', 'scanEmerg')
patch_at(8395588, b'Phase Wall', 'ФАЗ. СТЕНА', 'scanPhase')
patch_at(8395600, b'Broken ', 'СЛОМАН ', 'scanBroken1')
patch_at(8395608, b'Broken ', 'СЛОМАН ', 'scanBroken2')
patch_at(8395484, b'Base Hit ', 'БАЗ.ШАНС ', 'baseHit1')
patch_at(8395548, b'Base Hit ', 'БАЗ.ШАНС ', 'baseHit2')

# --- size names ---
for off, old, ru, lbl in [
    (7953604, b'Huge', 'ОГР.', 'szHuge'),
    (7953612, b'Large', 'КРУП.', 'szLarge'),
    (7953620, b'Medium', 'СРЕДН.', 'szMedium'),
    (7953628, b'Small', 'МАЛ.', 'szSmall'),
    (7953636, b'Tiny', 'МИНИ', 'szTiny'),
]:
    patch_at(off, old, ru, lbl)

# --- entity status names ---
for off, old, ru, lbl in [
    (7953276, b' BROKEN ', ' СЛОМАН ', 'stBroken'),
    (7953412, b' UNPOWERED ', 'БЕЗ ПИТАНИЯ', 'stUnpowered'),
    (7953496, b' UNCONNECTED ', ' НЕ СОЕДИНЁН ', 'stUnconn'),
    (7953512, b' ASSIMILATING ', 'АССИМИЛЯЦИЯ', 'stAssim'),
    (7953528, b' DISABLED ', ' ОТКЛЮЧЁН', 'stDis1'),
    (7953540, b' DISABLED ', ' ОТКЛЮЧЁН', 'stDis2'),
    (7953552, b' DORMANT ', ' СПЯЩИЙ ', 'stDormant'),
    (7953564, b' REBOOTING ', ' ЗАГРУЗКА', 'stReboot'),
    (7953576, b' ERROR ', ' СБОЙ ', 'stError'),
]:
    patch_at(off, old, ru, lbl)

# --- class display-name tables (offset-scoped to 7950600..7953270) ---
CLASS = {
'Tunneler': 'ТУННЕЛЁР', 'Builder': 'СТРОИТ.', 'Worker': 'РАБОТН',
'Turret': 'ТУРЕЛЬ', 'Drone': 'ДРОН', 'Operator': 'ОПЕРАТОР',
'Mechanic': 'МЕХАНИК', 'Minesweeper': 'МИНЁР', 'Carrier': 'КУРЬЕР',
'Recycler': 'РЕЦИКЛЕР', 'Hauler': 'ТЯГАЧ', 'Architect': 'АРХИТЕКТ.',
'Warlord': 'ВОЖДЬ', 'Old Warlord': 'СТАР. ВОЖДЬ',
'Data Miner': 'МАЙНЕР', 'Imprinter': 'ИМПРИНТЕР',
'Player': 'ИГРОК', 'Anomaly': 'АНОМАЛ.', 'Abomination': 'АБОМИНАЦИЯ',
'Revision': 'РЕВИЗИЯ', 'Unchained': 'НЕСДЕРЖ.',
'Borebot': 'БУРОБОТ', 'Hydra': 'ГИДРА', 'Dragon': 'ДРАКОН',
'Troll': 'ТРОЛЬ', 'Knight': 'РЫЦАРЬ', 'Commander': 'КОМАНДИР',
'Sapper': 'САПЁР', 'Infiltrator': 'ДИВЕРСАНТ', 'Mutant': 'МУТАНТ',
'Fireman': 'ОГНЕБОТ', 'Marauder': 'МАРОДЁР', 'Wizard': 'МАГ',
'Guerrilla': 'ПАРТИЗАН', 'Martyr': 'МУЧЕН.', 'Bouncer': 'ГРОМИЛА',
'Butcher': 'МЯСНИК', 'Savage': 'ДИКАРЬ', 'Thug': 'ГРОМ',
'Wasp': 'ОСА', 'Surgeon': 'ХИРУРГ', 'Golem': 'ГОЛЕМ',
'Assembled': 'СОБРАННЫЙ', 'Assembler': 'СБОРЩИК',
'Master Thief': 'МАСТЕР-ВОР', 'Thief': 'ВОР', 'Parasite': 'ПАРАЗИТ',
'Furnace': 'ПЕЧЬ', 'Demented': 'БЕЗУМНЫЙ', 'Tinkerer': 'МАСТЕР',
'Samaritan': 'САМАРИТ.', 'Packrat': 'ХЛАМНИК', 'Decomposer': 'РАЗЛАГАТ.',
'Z-Heavy': 'Z-ТЯЖ.', 'Z-Light': 'Z-ЛЕГК.', 'Z-Courier': 'Z-КУРЬЕР',
'Z-Technician': 'Z-ТЕХНИК', 'Zionite': 'ЗИОНИТ', 'Botcube': 'БОТКУБ',
'Scraphulk': 'ГИГАНТ', 'Scrapoid': 'ЛОМОИД', 'Elite': 'ЭЛИТА',
'Scrapper': 'РАЗБОРЩ.', 'Scientist': 'УЧЁНЫЙ', 'Guru': 'ГУРУ',
'Ranger': 'РЕЙДЖ', 'Explorer': 'ИСКАТЕЛЬ', 'Federalist': 'ФЕДЕРАЛИСТ',
'Bolteater': 'БОЛТОЕД', 'Subdweller': 'ПОДЖИТЕЛЬ', 'Cobbler': 'САПОЖН.',
'Artisan': 'РЕМЕСЛ.', 'Protovariant P': 'ПРОТОВАРИАНТ P',
'Protovariant H': 'ПРОТОВАРИАНТ H', 'Protovariant X': 'ПРОТОВАРИАНТ X',
'Protovariant D': 'ПРОТОВАРИАНТ D', 'Protovariant Y': 'ПРОТОВАРИАНТ Y',
'Protovariant L': 'ПРОТОВАРИАНТ L', 'Protovariant G': 'ПРОТОВАРИАНТ G',
'V-Series': 'V-СЕРИЯ', 'Fortress': 'КРЕПОСТЬ', 'Alpha 7': 'АЛЬФА-7',
'Superbehemoth': 'СУПЕРБЕГЕМОТ', 'Executioner': 'ПАЛАЧ',
'Striker': 'УДАРНИК', 'Investigator': 'СЛЕДОВАТЕЛЬ',
'Combat Programmer': 'БОЕ. ПРОГРАММИСТ', 'Tracker': 'ТРЕКЕР',
'Overlord': 'ГОСПОДИН', 'Immortal': 'ВЕЧНЫЙ', 'Decapitator': 'КАЗНИТЕЛЬ',
'Hotshot': 'КРУТЫШ', 'CL-0N3 Special': 'CL-0N3 ОСОБЫЙ',
'Lightning': 'МОЛНИЯ', 'Enhanced Q-Series': 'УСИЛЕННАЯ Q-СЕРИЯ',
'Enhanced Programmer': 'УСИЛ. ПРОГРАММИСТ', 'Enhanced Hunter': 'УСИЛ. ОХОТНИК',
'Enhanced Demolisher': 'УСИЛ. РАЗРУШИТЕЛЬ', 'Enhanced Sentry': 'УСИЛ. СТРАЖ',
'Enhanced Grunt': 'УСИЛ. БОЕЦ', 'M Shell/Def': 'M ОБОРОНА',
'M Shell/Atk': 'M АТАКА', 'M Guard': 'M СТРАЖ', 'S7 Guard': 'S7 СТРАЖ',
'Quarantine Guard': 'СТРАЖ КАРАНТИНА', 'Cetus Guard': 'СТРАЖ ЦЕТУС',
'Armor Guard': 'БРОНЕ-СТРАЖ', 'Compactor': 'КОМПАКТОР',
'Behemoth': 'БЕГЕМОТ', 'Q-Series': 'Q-СЕРИЯ', 'Heavy': 'ТЯЖ.',
'Programmer': 'ПРОГРАММ.', 'Hunter': 'ОХОТН.', 'Specialist': 'СПЕЦИАЛИСТ',
'Demolisher': 'РАЗРУШ.', 'Sentry': 'СТРАЖ', 'Researcher': 'ИССЛЕД.',
'Protector': 'ЗАЩИТНИК', 'Duelist': 'ДУЭЛЯНТ', 'Brawler': 'ДРАЧУН',
'Grunt': 'БОЕЦ', 'Saboteur': 'САБОТЁР', 'Cutter': 'РЕЗАК',
'Swarmer': 'РОЕВИК', 'Watcher': 'СМОТРИТ',
}
LO, HI = 7950600, 7953270
patched_class = 0
for en, ru in CLASS.items():
    eb = en.encode('ascii')
    enc = G.encode(ru)
    assert len(enc) <= len(eb), (en, ru, len(enc), len(eb))
    pat = b'\x00' + eb + b'\x00'
    hits = []
    i = data.find(pat, LO)
    while i >= 0 and i < HI:
        hits.append(i + 1)
        i = data.find(pat, i + 1)
    assert hits, ('class not found in range', en)
    for h in hits:
        data[h:h+len(eb)] = enc + b' ' * (len(eb) - len(enc))
        patched_class += 1
    print(f'class {en!r} -> {ru!r}: {len(hits)} occ')
print(f'class occurrences patched: {patched_class}')

EXE.write_bytes(bytes(data))
(WORK / 'COGMIND_probe25.exe').write_bytes(bytes(data))
print('hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12], 'installed')
