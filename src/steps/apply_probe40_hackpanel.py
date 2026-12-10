"""Phase28: hacking TARGET/RESULTS panels — titles, access banners,
security level, Targets header, target-names table (@7973xxx),
state badges (DETECTED/OVERLOADED/SCRAMBLED), trace progress and
feedback lines, plus shell manual-command responses (@8416xxx).
Re-adds the probe39 subsets that bisect exonerated (titles, banners,
names); the detection-chance strings (stChance/stDetection) and
'Bypassing authorization...' stay English (hack-flow keys).
Runs on phase27 exe (after probe39).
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

def patch_range(en, ru, label):
    eb = en.encode('ascii')
    enc = G.encode(ru)
    assert len(enc) <= len(eb), (label, ru, len(enc), len(eb))
    hits = []
    i = data.find(eb)
    while i >= 0:
        hits.append(i)
        i = data.find(eb, i + 1)
    assert hits, (label, en)
    for h in hits:
        data[h:h+len(eb)] = enc + b' ' * (len(eb) - len(enc))
    print(f'{label}: {len(hits)} occ')

P = [
    # panel titles (exonerated by bisect)
    (8411952, b'/ T A R G E T /', '/ Ц Е Л Ь /', 'panelTarget'),
    (8418992, b'/ R E S U L T S /', '/ РЕЗУЛЬТАТ /', 'panelResults'),
    # access banners/headers
    (8412224, b' - Unrestricted Access', ' - Свободный доступ', 'unrestricted'),
    (8412248, b' - Restricted Access', ' - Огранич. доступ', 'restricted'),
    (8412436, b'              SECURITY LEVEL ', '              УРОВЕНЬ: ', 'secLevel'),
    (8412496, b'Targets', 'ЦЕЛИ', 'targetsHdr'),
    # state badges + trace/feedback (@8445952-8446328)
    (8445952, b' OVERLOADED ', ' ПЕРЕГРУЖЕН ', 'badgeOverloaded'),
    (8445988, b' SCRAMBLED ', ' ШИФРОВАН. ', 'badgeScrambled'),
    (8446044, b' DETECTED ', ' ЗАМЕЧЕН. ', 'badgeDetected'),
    (8446080, b'Estimated Trace Progress', 'Прогноз трассировки', 'traceProgress'),
    (8446172, b'Feedback: System corruption (+1%)', 'Откат: повреждение (+1%)', 'fbCorruption'),
    (8446240, b'Feedback: ', 'Откат: ', 'fbPrefix'),
    (8446296, b'Additional feedback blocked by ', 'Доп. откат заблокирован: ', 'fbBlockedAdd'),
    (8446328, b'Feedback blocked by ', 'Откат заблокирован: ', 'fbBlocked'),
    # target names table (@7973xxx, exonerated by bisect)
    (7972800, b'Transport Status', 'Статус трансп.', 'tgtTransport'),
    (7972820, b'Patrol Status', 'Стат. патруля', 'tgtPatrol'),
    (7972836, b'Surveillance Status', 'Статус наблюдения', 'tgtSurveillance'),
    (7972856, b'Security Status', 'Статус охраны', 'tgtSecurity'),
    (7972872, b'Maintenance Status', 'Статус ремонта', 'tgtMaintenance'),
    (7972892, b'Dispatch Records', 'Записи отправок', 'tgtDispatch'),
    (7972912, b'Reprogram Traps', 'Перекод ловушек', 'tgtReprogram'),
    (7972928, b'Disarm Traps', 'Обезвредить', 'tgtDisarm'),
    (7972944, b'Locate Traps', 'Ловушки', 'tgtLocate'),
    (7972960, b'Purge Threat', 'Подавление', 'tgtPurge'),
    (7972976, b'Alert Level', 'Тревога', 'tgtAlertLevel'),
    (7972988, b'Garrison Index', 'Гарнизон', 'tgtGarrisonIdx'),
    (7973004, b'Scanalyzer Index', 'Индекс сканера', 'tgtScanalyzer'),
    (7973024, b'Recycling Unit Index', 'Индекс утилизатора', 'tgtRecycling'),
    (7973048, b'Repair Station Index', 'Индекс ремонта', 'tgtRepairIdx'),
    (7973072, b'Fabricator Index', 'Индекс фабрик.', 'tgtFabricator'),
    (7973092, b'Terminal Index', 'Индекс терм.', 'tgtTerminalIdx'),
    (7973108, b'Machine Index', 'Индекс машины', 'tgtMachineIdx'),
    (7973124, b'Local Emergency Access', 'Аварийный доступ', 'tgtLocalEmergency'),
    (7973148, b'Branch Access Points', 'Точки ветв. доступа', 'tgtBranchPoints'),
    (7973172, b'Level Access Points', 'Точки доступа ур.', 'tgtLevelPoints'),
    (7973192, b'Open DSF', 'Открыть', 'tgtOpenDSF'),
    (7973204, b'Open Door', 'Открыть!', 'tgtOpenDoor'),
    (7973216, b'Prototype ID Bank', 'Банк прототипов', 'tgtPrototypeBank'),
    (7973236, b'~Analysis~ "*"', '~Анализ~ "*"', 'tgtAnalysis'),
    (7973252, b'~Schematic~ "*"', '~Схема~ "*"', 'tgtSchematic1'),
    (7973268, b'~Schematic~ "*"', '~Схема~ "*"', 'tgtSchematic2'),
    (7973284, b'~Record~ "*"', '~Запись~ "*"', 'tgtRecord'),
    (7973308, b'Force(Eject)', 'Сила(Выброс)', 'tgtForceEject'),
    (7973324, b'Force(Jam)', 'Сила(Сбой)', 'tgtForceJam'),
    (7973336, b'Trojan(Watchers)', 'Троян(Наблюд.)', 'tgtTrojanWatchers'),
    (7973356, b'Trojan(Intercept)', 'Троян(Перехват)', 'tgtTrojanIntercept'),
    (7973376, b'Trojan(Reprogram)', 'Троян(Перекод.)', 'tgtTrojanReprogram'),
    (7973396, b'Trojan(Redirect)', 'Троян(Редирект)', 'tgtTrojanRedirect'),
    (7973416, b'Trojan(Decoy)', 'Троян(Ложн.)', 'tgtTrojanDecoy'),
    (7973432, b'Trojan(Restock)', 'Троян(Запас)', 'tgtTrojanRestock'),
    (7973448, b'Trojan(Broadcast)', 'Троян(Вещание)', 'tgtTrojanBroadcast'),
    (7973468, b'Couplers', 'Муфты', 'tgtCouplers'),
    # shell manual-command responses (@84159xx-84171xx)
    (8415912, b'Memory inaccessible.', 'Память недоступна.', 'shMemory'),
    (8415968, b'Not this time, boltface!', 'Не в этот раз!', 'shBoltface'),
    (8415996, b'Unknown command.', 'Неизв. команда.', 'shUnknownCmd'),
    (8416016, b'No connection found.', 'Нет соединения.', 'shNoConn'),
    (8416040, b'[ Establishing connection... ]', '[ Устанавливаю соединение... ]', 'shEstablishing1'),
    (8416073, b'[ Loyalty in question, dispatches revoked. ]', '[ Лояльность под сомнением. ]', 'shLoyalty1'),
    (8416121, b'[ Suggest relying on intel support... ]', '[ Опирайтесь на развед. поддержку... ]', 'shSuggest1'),
    (8416165, b'[ Prove dedication to collective cause. ]', '[ Докажите верность коллективу. ]', 'shProve1'),
    (8416209, b'[ Error: Unable to find teleport path. ]', '[ Ошибка: путь телепорта не найден. ]', 'shTeleportPath'),
    (8416253, b'[ Suggest relying on intel support. ]', '[ Опирайтесь на развед. поддержку. ]', 'shSuggest2'),
    (8416317, b'[ Error: Teleport tests failed, analyzing... ]', '[ Ошибка: телепорт не работает, анализ... ]', 'shTeleportErr2'),
    (8416365, b'[ Cause unknown. ]', '[ Неизвестно. ]', 'shCauseUnknown'),
    (8416385, b'[ Suggest disengaging cave seals for backup. ]', '[ Снимите печати пещер для резерва. ]', 'shCaveSeals'),
    (8416433, b'[ Dispatch in progress. ]', '[ Отправка в процессе. ]', 'shDispatch1'),
    (8416465, b'[ Recharging teleporter, ETC: ', '[ Перезарядка телепортера: ', 'shRecharging1'),
    (8416497, b'[ Retrieving roster... ]', '[ Получаю список... ]', 'shRoster'),
    (8416525, b'  [ No squads available. ]', '  [ Нет отрядов. ]', 'shNoSquads'),
    (8416553, b'[ Squads on standby: ]', '[ Отряды в резерве: ]', 'shSquadsStandby'),
    (8416609, b'[ Loyalty in question, dispatches revoked. ]', '[ Лояльность под сомнением. ]', 'shLoyalty2'),
    (8416657, b'[ Suggest relying on intel support... ]', '[ Опирайтесь на развед. поддержку... ]', 'shSuggest3'),
    (8416701, b'[ Prove dedication to collective cause. ]', '[ Докажите верность коллективу. ]', 'shProve2'),
    (8416744, b'[ Invalid squad designation. ]', '[ Неверн. обознач. отряда. ]', 'shInvalidSquad'),
    (8416780, b'[ Recharging teleporter, ETC: ', '[ Перезарядка телепортера: ', 'shRecharging2'),
    (8416812, b'[ Dispatch in progress. ]', '[ Отправка в процессе. ]', 'shDispatch2'),
    (8416940, b'[ Target locked, reinforcements inbound... ]', '[ Цель захвачена, подкрепление идёт... ]', 'shTargetLocked'),
    (8416988, b'[ Establishing connection... ]', '[ Устанавливаю соединение... ]', 'shEstablishing2'),
    (8417021, b'[ Retrieving vulnerable data list... ]', '[ Получаю список уязвимых данных... ]', 'shRetrievingData'),
    (8417061, b'  [ No targets available. ]', '  [ Нет целей. ]', 'shNoTargets'),
    (8417108, b'[ Invalid target. ]', '[ Неверная цель. ]', 'shInvalidTarget'),
    (8417136, b'[ Reprioritizing ', '[ Переприоритет: ', 'shReprioritizing'),
    (8417164, b'[ Targeting ', '[ Цель: ', 'shTargeting'),
    # state badge + shell outcome lines
    (8446380, b' LOCKED ', ' БЛОК. ', 'badgeLocked'),
    (8427564, b'No machines found.', 'Машины не найдены.', 'shNoMachines'),
    (8428312, b'No applicable traps found in local area.', 'Нет подходящих ловушек рядом.', 'shNoTraps'),
    (8433573, b'No applicable machines found.', 'Нет подходящих машин.', 'shNoMachines2'),
]
for off, old, ru, lbl in P:
    patch_at(off, old, ru, lbl)

patch_range('OPEN SYSTEM', 'ОТКРЫТО', 'bannerOpen')
patch_range('UNKNOWN SYSTEM', 'НЕИЗВ. СИСТЕМА', 'bannerUnknown')
patch_range('ARCHIVES', 'АРХИВЫ', 'bannerArchives')
patch_range('Map updated.', 'Карта обнов.', 'mapUpdated')

print(f'hack panel patches done: {len(P)} + banners')
EXE.write_bytes(bytes(data))
(WORK / 'COGMIND_probe40.exe').write_bytes(bytes(data))
print('hash', hashlib.sha256(bytes(data)).hexdigest().upper()[:12], 'installed')
