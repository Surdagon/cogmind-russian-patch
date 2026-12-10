"""Phase29: machine type names (titlecase + uppercase display tables
@7970736-7971000), Manual Command label, RESULTS verb table
(@7974956-7975416) and shell manual-command response lines
(@8414116-8429084 fragment set). Runs on phase23 exe (after probe40).
RESULTS lore record texts (messages.bin) deferred.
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
    print(f'{label} @{off}')

P = [
    # machine type names, titlecase table
    (7970736, b'Archives', 'Архивы', 'mtArchives'),
    (7970748, b'Architect Terminal', 'Архитект. терминал', 'mtArchitectTerm'),
    (7970768, b'Derelict Terminal', 'Заброш. терминал', 'mtDerelictTerm'),
    (7970788, b'Garrison Access', 'Гарнизон доступ', 'mtGarrison'),
    (7970804, b'Scanalyzer', 'Сканер', 'mtScanalyzer'),
    (7970816, b'Recycling Unit', 'Утилизатор', 'mtRecycling'),
    (7970832, b'Repair Station', 'Ремонт станц.', 'mtRepair'),
    (7970848, b'Fabricator', 'Фабрикатор', 'mtFabricator'),
    (7970860, b'Terminal', 'Терминал', 'mtTerminal'),
    # machine type names, uppercase table
    (7970896, b'ARCHITECT TERMINAL', 'АРХИТЕКТ.ТЕРМИНАЛ', 'mtUArchitect'),
    (7970916, b'DERELICT', 'ЗАБРОШ', 'mtUDerelict'),
    (7970928, b'GARRISON ACCESS', 'ГАРНИЗОН ДОСТУП', 'mtUGarrison'),
    (7970944, b'SCANALYZER', 'СКАНЕР', 'mtUScanalyzer'),
    (7970956, b'RECYCLING UNIT', 'УТИЛИЗАТОР', 'mtURecycling'),
    (7970972, b'REPAIR STATION', 'РЕМОНТ СТАНЦ.', 'mtURepair'),
    (7970988, b'FABRICATOR', 'ФАБРИКАТОР', 'mtUFabricator'),
    (7971000, b'TERMINAL', 'ТЕРМИНАЛ', 'mtUTerminal'),
    # manual command label
    (7971588, b'Manual Command', 'Ручная команда', 'manualCommand'),
    # RESULTS verb table
    (7974956, b'Traps(Locate)', 'Лов.(Поиск)', 'verbTrapsLocate'),
    (7974972, b'Alert(Purge)', 'Алерт(Сброс)', 'verbAlertPurge'),
    (7974988, b'Alert(Check)', 'Алерт(Свер.)', 'verbAlertCheck'),
    (7975004, b'Index(Garrisons)', 'Инд.(Гарнизоны)', 'verbIdxGarrisons'),
    (7975024, b'Index(Scanalyzers)', 'Инд.(Сканеры)', 'verbIdxScanalyzers'),
    (7975044, b'Index(Recycling Units)', 'Инд.(Утилизаторы)', 'verbIdxRecycling'),
    (7975068, b'Index(Repair Stations)', 'Инд.(Ремонт. станции)', 'verbIdxRepair'),
    (7975092, b'Index(Fabricators)', 'Инд.(Фабрикаторы)', 'verbIdxFabricators'),
    (7975112, b'Index(Terminals)', 'Инд.(Терминалы)', 'verbIdxTerminals'),
    (7975132, b'Index(Machines)', 'Инд.(Машины)', 'verbIdxMachines'),
    (7975148, b'Access(Emergency)', 'Доступ(Авария)', 'verbAccessEmergency'),
    (7975168, b'Access(Branch)', 'Доступ(Ветка)', 'verbAccessBranch'),
    (7975184, b'Access(Main)', 'Доступ(Осн.)', 'verbAccessMain'),
    (7975200, b'Open(DSF)', 'Откр(DSF)', 'verbOpenDSF'),
    (7975212, b'Open(Door)', 'Откр(Дв.)', 'verbOpenDoor'),
    (7975224, b'Prototypes', 'Прототипы', 'verbPrototypes'),
    (7975236, b'Analysis(*)', 'Анализ(*)', 'verbAnalysis'),
    (7975248, b'Schematic(*)', 'Схема(*)', 'verbSchematic1'),
    (7975264, b'Schematic(*)', 'Схема(*)', 'verbSchematic2'),
    (7975280, b'Query(*)', 'Спр.(*)', 'verbQuery'),
    (7975292, b'Trojan(Track)', 'Троян(Слежка)', 'verbTrojanTrack'),
    (7975308, b'Trojan(Hardwire)', 'Троян(Хардвайр)', 'verbTrojanHardwire'),
    (7975328, b'Trojan(Vent)', 'Троян(Вент)', 'verbTrojanVent'),
    (7975344, b'Trojan(Operators)', 'Троян(Операторы)', 'verbTrojanOperators'),
    (7975364, b'Trojan(Deepfake)', 'Троян(Дипфейк)', 'verbTrojanDeepfake'),
    (7975384, b'Trojan(Monitor)', 'Троян(Монитор)', 'verbTrojanMonitor'),
    (7975400, b'Trojan(Botnet)', 'Троян(Ботнет)', 'verbTrojanBotnet'),
    (7975416, b'Force(Annihilate)', 'Сила(Уничтож.)', 'verbForceAnnihilate'),
    # shell manual-command response lines
    (8414116, b'Retrieving boring stuff records...', 'Получаю скучные записи...', 'shBoringRecords'),
    (8414288, b'Retrieving superprototype records...', 'Получаю записи суперпрототипов...', 'shSuperRecords'),
    (8418185, b'[ No trap installation records found. ]', '[ Записей об установке ловушек нет. ]', 'shNoTrapRecords'),
    (8426765, b'Existing analysis record match found:', 'Найдено совпадение анализа:', 'shAnalysisMatch'),
    (8428096, b'No threats on record.', 'Угроз в записях нет.', 'shNoThreats'),
    (8428120, b'Added threat record, spice level increased.', 'Запись угрозы добавлена, специи выросли.', 'shThreatAdded'),
    (8428164, b'Purged threat record, alert level lowered.', 'Запись угрозы очищена, тревога снижена.', 'shThreatPurged'),
    (8428388, b'Retrieving dispatch records...', 'Получаю записи отправок...', 'shDispatchRecords'),
    (8428421, b'No active records found.', 'Нет активных записей.', 'shNoActiveRecords'),
    (8428937, b'No active manifests on record.', 'Нет активных манифестов.', 'shNoManifests'),
    (8429084, b' inventory records...', ' записи инвентаря...', 'shInventoryRecords'),
    (8429572, b' patrol records...', ' патруля...', 'shPatrolRecords'),
]
for off, old, ru, lbl in P:
    patch_at(off, old, ru, lbl)

print(f'machine names/verbs patches done: {len(P)}')
EXE.write_bytes(bytes(data))
(WORK / 'COGMIND_probe41.exe').write_bytes(bytes(data))
print('hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12], 'installed')
