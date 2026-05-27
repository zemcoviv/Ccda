"""
Static seed data based on:
- ЦБ РФ «Основные показатели развития НПС» 2023
- МВД РФ статистика преступлений 2023
- Positive Technologies «Актуальные киберугрозы 2023»
- Group-IB / F.A.C.C.T. Threat Intelligence 2023
"""
import json
import random
from datetime import datetime, timedelta

random.seed(42)

SCHEMES = [
    ("phone_fraud",       "Телефонное мошенничество",           "social_engineering", 385000, +18.4, 45000),
    ("phishing_gosuslugi","Фишинг под Госуслуги / ФНС / ПФР",  "social_engineering", 89000,  +62.1, 28000),
    ("sbp_theft",         "Кража через СБП / переводы",         "fraud",              67000,  +41.3, 38000),
    ("fake_bank_call",    "Звонок «из банка / МВД / ФСБ»",      "social_engineering", 310000, +12.7, 52000),
    ("investment_fraud",  "Инвестиционное мошенничество",       "fraud",              44000,  +88.5, 320000),
    ("ransomware",        "Программы-вымогатели",               "malware",            2100,   -8.0,  18000000),
    ("data_breach",       "Утечка персональных данных",         "malware",            3800,   +34.0, 9500000),
    ("bec",               "BEC / Компрометация деловой почты",  "social_engineering", 8900,   +21.0, 2800000),
    ("marketplace_scam",  "Мошенничество на маркетплейсах",     "fraud",              156000, +29.3, 12000),
    ("credential_stuff",  "Подбор / утечка учётных данных",     "malware",            18000,  +47.0, 180000),
]

SECTORS = ["Финансы", "Госсектор", "Телеком", "Ритейл", "Здравоохранение",
           "Промышленность", "Образование", "ИТ", "Транспорт", "Энергетика"]

REGIONS = ["Москва", "Санкт-Петербург", "Краснодарский край", "Татарстан",
           "Свердловская обл.", "Новосибирская обл.", "Ростовская обл.",
           "Нижегородская обл.", "Самарская обл.", "Другой регион"]

SEVERITIES = ["critical", "high", "medium", "low"]
SEV_WEIGHTS = [0.08, 0.22, 0.45, 0.25]

STATUSES = ["open", "investigating", "contained", "closed"]
STA_WEIGHTS = [0.05, 0.10, 0.15, 0.70]

KILL_CHAIN_TECHNIQUES = [
    # (technique_id, name, name_ru, stage, tactic, description, url)
    ("T1595", "Active Scanning",                "Активное сканирование",         "reconnaissance",        "Reconnaissance",         "Сканирование IP-диапазонов, сервисов, уязвимостей жертвы",             "https://attack.mitre.org/techniques/T1595"),
    ("T1592", "Gather Victim Host Info",        "Сбор сведений об инфраструктуре","reconnaissance",       "Reconnaissance",         "Сбор информации о хостах, ПО, конфигурации цели",                     "https://attack.mitre.org/techniques/T1592"),
    ("T1589", "Gather Victim Identity Info",    "Сбор персональных данных",       "reconnaissance",       "Reconnaissance",         "OSINT: ФИО, телефоны, email, должности сотрудников",                  "https://attack.mitre.org/techniques/T1589"),
    ("T1591", "Gather Victim Org Info",         "Сбор данных об организации",     "reconnaissance",       "Reconnaissance",         "Структура компании, партнёры, финансовые отчёты",                     "https://attack.mitre.org/techniques/T1591"),
    ("T1598", "Phishing for Information",       "Фишинг для сбора данных",        "reconnaissance",       "Reconnaissance",         "Целевые письма/звонки для получения информации",                      "https://attack.mitre.org/techniques/T1598"),

    ("T1587", "Develop Capabilities",           "Разработка инструментов",        "weaponization",        "Resource Development",   "Создание вредоносного ПО, эксплойтов под цель",                       "https://attack.mitre.org/techniques/T1587"),
    ("T1588", "Obtain Capabilities",            "Приобретение инструментов",      "weaponization",        "Resource Development",   "Покупка/аренда эксплойтов, stealers, RAT на форумах",                 "https://attack.mitre.org/techniques/T1588"),
    ("T1583", "Acquire Infrastructure",         "Аренда инфраструктуры",          "weaponization",        "Resource Development",   "VPS, домены, bulletproof-хостинг, сети проксей",                      "https://attack.mitre.org/techniques/T1583"),
    ("T1584", "Compromise Infrastructure",      "Компрометация чужой инфры",      "weaponization",        "Resource Development",   "Взлом легитимных серверов для размещения C2/фишинга",                  "https://attack.mitre.org/techniques/T1584"),

    ("T1566", "Phishing",                       "Фишинг",                         "delivery",             "Initial Access",         "Email-фишинг, spear-phishing, вложения и ссылки",                     "https://attack.mitre.org/techniques/T1566"),
    ("T1566.002", "Spear Phishing Link",        "Целевой фишинг (ссылка)",        "delivery",             "Initial Access",         "Персонализированные письма с вредоносными URL",                       "https://attack.mitre.org/techniques/T1566/002"),
    ("T1199", "Trusted Relationship",           "Доверенный посредник",           "delivery",             "Initial Access",         "Атака через подрядчика, IT-аутсорсинг, партнёра",                     "https://attack.mitre.org/techniques/T1199"),
    ("T1190", "Exploit Public-Facing App",      "Эксплуатация публичных сервисов","delivery",             "Initial Access",         "RCE в веб-приложениях, VPN, почтовых серверах",                       "https://attack.mitre.org/techniques/T1190"),
    ("T1078", "Valid Accounts",                 "Использование легитимных учёток","delivery",             "Initial Access",         "Купленные/утёкшие логины/пароли, credential stuffing",                 "https://attack.mitre.org/techniques/T1078"),
    ("T1091", "Replication Through Removable Media","USB / съёмные носители",     "delivery",             "Initial Access",         "Заражённые флешки, доставка на изолированные объекты",                "https://attack.mitre.org/techniques/T1091"),

    ("T1059", "Command and Scripting Interpreter","Командный интерпретатор",      "exploitation",         "Execution",              "PowerShell, cmd, bash, VBS, Python для исполнения кода",              "https://attack.mitre.org/techniques/T1059"),
    ("T1203", "Exploitation for Client Execution","Эксплуатация клиентских прил.","exploitation",         "Execution",              "Exploit в браузере, Office, PDF-ридере",                               "https://attack.mitre.org/techniques/T1203"),
    ("T1204", "User Execution",                 "Действие пользователя",          "exploitation",         "Execution",              "Жертва сама запускает вредоносный файл/макрос",                       "https://attack.mitre.org/techniques/T1204"),
    ("T1055", "Process Injection",              "Внедрение в процессы",           "exploitation",         "Defense Evasion",        "Inject shellcode в доверенный процесс (svchost, explorer)",            "https://attack.mitre.org/techniques/T1055"),
    ("T1548", "Abuse Elevation Control Mechanism","Обход UAC / повышение привилегий","exploitation",      "Privilege Escalation",   "UAC bypass, sudo abuse, SUID/GUID злоупотребления",                   "https://attack.mitre.org/techniques/T1548"),

    ("T1547", "Boot or Logon Autostart",        "Автозапуск при загрузке",        "installation",         "Persistence",            "Реестр Run, планировщик задач, службы Windows",                       "https://attack.mitre.org/techniques/T1547"),
    ("T1543", "Create or Modify System Process","Создание/изменение служб",       "installation",         "Persistence",            "Вредоносная служба Windows / launchd / systemd",                      "https://attack.mitre.org/techniques/T1543"),
    ("T1053", "Scheduled Task/Job",             "Планировщик задач",              "installation",         "Persistence",            "Cron, Windows Task Scheduler для закрепления",                        "https://attack.mitre.org/techniques/T1053"),
    ("T1027", "Obfuscated Files or Information","Обфускация файлов",              "installation",         "Defense Evasion",        "Упаковка, шифрование, стеганография payload",                          "https://attack.mitre.org/techniques/T1027"),
    ("T1112", "Modify Registry",                "Изменение реестра",              "installation",         "Defense Evasion",        "Сокрытие через ключи реестра, отключение защит",                      "https://attack.mitre.org/techniques/T1112"),

    ("T1071", "Application Layer Protocol",     "Протокол прикладного уровня",    "command_and_control",  "Command and Control",    "C2 через HTTP/S, DNS, SMTP, мессенджеры",                             "https://attack.mitre.org/techniques/T1071"),
    ("T1095", "Non-Application Layer Protocol", "Сетевые протоколы (non-HTTP)",   "command_and_control",  "Command and Control",    "ICMP, raw TCP/UDP tunneling для скрытого C2",                          "https://attack.mitre.org/techniques/T1095"),
    ("T1572", "Protocol Tunneling",             "Туннелирование трафика",         "command_and_control",  "Command and Control",    "DNS-over-HTTPS, ICMP tunnel, SSH tunnel",                              "https://attack.mitre.org/techniques/T1572"),
    ("T1090", "Proxy",                          "Прокси-серверы",                 "command_and_control",  "Command and Control",    "TOR, VPN, bulletproof proxies для анонимизации C2",                   "https://attack.mitre.org/techniques/T1090"),
    ("T1219", "Remote Access Software",         "Легитимный удалённый доступ",    "command_and_control",  "Command and Control",    "AnyDesk, TeamViewer, RMS для скрытого управления",                    "https://attack.mitre.org/techniques/T1219"),
    ("T1105", "Ingress Tool Transfer",          "Загрузка дополнительных инстр.", "command_and_control",  "Command and Control",    "Скачивание payload, дополнительных модулей с C2",                     "https://attack.mitre.org/techniques/T1105"),

    ("T1486", "Data Encrypted for Impact",      "Шифрование данных (шантаж)",     "actions_on_objectives","Impact",                 "Ransomware: шифрование файлов, требование выкупа",                    "https://attack.mitre.org/techniques/T1486"),
    ("T1041", "Exfiltration Over C2 Channel",   "Эксфильтрация через C2",         "actions_on_objectives","Exfiltration",           "Передача данных жертвы через уже установленный C2",                   "https://attack.mitre.org/techniques/T1041"),
    ("T1657", "Financial Theft",                "Финансовое хищение",             "actions_on_objectives","Impact",                 "Несанкционированные переводы, fraud через интернет-банкинг",          "https://attack.mitre.org/techniques/T1657"),
    ("T1565", "Data Manipulation",             "Манипуляция данными",            "actions_on_objectives","Impact",                 "Изменение финансовых записей, подмена реквизитов",                    "https://attack.mitre.org/techniques/T1565"),
    ("T1498", "Network Denial of Service",      "DDoS-атака",                     "actions_on_objectives","Impact",                 "Volumetric, protocol, application-layer DDoS",                        "https://attack.mitre.org/techniques/T1498"),
    ("T1531", "Account Access Removal",         "Блокировка доступа к учёткам",   "actions_on_objectives","Impact",                 "Смена паролей, удаление учёток администраторов",                      "https://attack.mitre.org/techniques/T1531"),
]

STAGE_TECHNIQUE_MAP = {
    "phone_fraud":        ["T1598", "T1566", "T1204", "T1657"],
    "phishing_gosuslugi": ["T1566", "T1566.002", "T1078", "T1204", "T1657"],
    "sbp_theft":          ["T1598", "T1078", "T1657"],
    "fake_bank_call":     ["T1589", "T1598", "T1204", "T1657"],
    "investment_fraud":   ["T1591", "T1583", "T1566", "T1657"],
    "ransomware":         ["T1566", "T1059", "T1547", "T1486", "T1041", "T1071"],
    "data_breach":        ["T1190", "T1059", "T1055", "T1041", "T1565"],
    "bec":                ["T1598", "T1566.002", "T1565", "T1657"],
    "marketplace_scam":   ["T1598", "T1204", "T1657"],
    "credential_stuff":   ["T1078", "T1595", "T1657"],
}

INCIDENT_TEMPLATES = {
    "phone_fraud":        ["Телефонные мошенники выманили {rub} руб. у жителя {region}",
                           "Пенсионер из {region} потерял {rub} руб., поверив звонку «из МВД»",
                           "Лжеброкеры похитили {rub} руб. через телефонные переговоры"],
    "phishing_gosuslugi": ["Фишинговый сайт под Госуслуги собрал данные {count} пользователей",
                           "Мошенники рассылают письма от имени ФНС — зафиксировано в {region}",
                           "Поддельная страница СНИЛС обнаружена — ущерб {rub} руб."],
    "sbp_theft":          ["Злоумышленники перевели {rub} руб. через СБП без ведома клиента",
                           "Кража через СБП: {region}, потери {rub} руб.",
                           "Мошенники обошли двухфакторную аутентификацию в СБП"],
    "fake_bank_call":     ["Клиент банка из {region} лишился {rub} руб. после звонка «службы безопасности»",
                           "«Сотрудник ФСБ» убедил жертву перевести {rub} руб. мошенникам",
                           "Схема «звонок из банка»: задержан организатор группы в {region}"],
    "investment_fraud":   ["Лжеброкеры похитили {rub} руб. у инвестора из {region}",
                           "Поддельная инвестплатформа собрала {rub} руб. с сотен жертв",
                           "Криптомошенники обманули {count} человек на {rub} руб."],
    "ransomware":         ["Ransomware атака на {sector}: зашифровано {count} серверов",
                           "Вымогатели потребовали {rub} руб. за расшифровку данных {sector}",
                           "Атака LockBit/Cl0p на организацию в {region}: простой {count} дней"],
    "data_breach":        ["Утечка данных {count} клиентов {sector} из {region}",
                           "База данных с {count} записями выложена на теневом форуме",
                           "Инсайдер слил данные {count} пользователей {sector}"],
    "bec":                ["BEC-атака на {sector}: подмена реквизитов, ущерб {rub} руб.",
                           "Компрометация корпоративной почты в {region}: похищено {rub} руб.",
                           "Мошенники от имени CEO перевели {rub} руб. на подставные счета"],
    "marketplace_scam":   ["Мошенники на Avito/Wildberries выманили {rub} руб. у {count} покупателей",
                           "Схема «безопасная сделка»: {count} жертв, ущерб {rub} руб. в {region}",
                           "Поддельный продавец электроники собрал предоплату {rub} руб."],
    "credential_stuff":   ["Credential stuffing атака на {sector}: {count} скомпрометированных аккаунтов",
                           "Автоматический перебор паролей выявлен в {sector}, {region}",
                           "Слив базы паролей: {count} учёток {sector} в открытом доступе"],
}

SAMPLE_INDICATORS = [
    ("domain", "gosuslugi-update.ru",         "phishing",          85, "phishing_gosuslugi"),
    ("domain", "sberbank-security.com",       "phishing",          92, "fake_bank_call"),
    ("domain", "nalog-vozvrat.ru",            "phishing",          88, "phishing_gosuslugi"),
    ("domain", "invest-profit24.ru",          "phishing",          78, "investment_fraud"),
    ("domain", "alfabank-lk.ru",              "phishing",          90, "fake_bank_call"),
    ("domain", "vtb-security-check.com",      "phishing",          87, "fake_bank_call"),
    ("domain", "cbr-verification.ru",         "phishing",          95, "fake_bank_call"),
    ("domain", "gosuslugi-id.ru",             "phishing",          91, "phishing_gosuslugi"),
    ("domain", "pfr-cabinet.ru",              "phishing",          83, "phishing_gosuslugi"),
    ("domain", "bitcoin-profit-ru.com",       "phishing",          76, "investment_fraud"),
    ("url",    "http://gosuslugi-update.ru/login","phishing",       90, "phishing_gosuslugi"),
    ("url",    "http://sberbank-security.com/verify","phishing",    93, "fake_bank_call"),
    ("url",    "http://nalog-vozvrat.ru/form", "phishing",          87, "phishing_gosuslugi"),
    ("url",    "http://invest-profit24.ru/reg","phishing",          80, "investment_fraud"),
    ("url",    "http://alfabank-lk.ru/sms",   "phishing",          88, "fake_bank_call"),
    ("ip",     "185.220.101.45",              "c2",                70, "ransomware"),
    ("ip",     "194.165.16.11",               "c2",                65, "ransomware"),
    ("ip",     "45.142.212.100",              "phishing",          80, "phishing_gosuslugi"),
    ("ip",     "91.108.4.200",                "c2",                60, "credential_stuff"),
    ("ip",     "5.188.206.14",                "malware_download",  75, "data_breach"),
    ("ip",     "176.116.96.26",               "c2",                72, "ransomware"),
    ("ip",     "185.234.218.56",              "phishing",          68, "fake_bank_call"),
    ("hash",   "a1b2c3d4e5f6789012345678901234567890abcd",          "malware", 88, "ransomware"),
    ("hash",   "deadbeefcafe0102030405060708090a0b0c0d0e",          "malware", 91, "ransomware"),
    ("hash",   "5f4dcc3b5aa765d61d8327deb882cf991b8fe8e5",          "stealer", 82, "credential_stuff"),
    ("hash",   "e10adc3949ba59abbe56e057f20f883e12345678",          "stealer", 79, "credential_stuff"),
    ("email",  "security@sberbank-security.com",                    "phishing", 95, "fake_bank_call"),
    ("email",  "noreply@gosuslugi-update.ru",                       "phishing", 92, "phishing_gosuslugi"),
    ("email",  "support@nalog-vozvrat.ru",                          "phishing", 89, "phishing_gosuslugi"),
    ("phone",  "+74991234567",                "vishing",           85, "phone_fraud"),
    ("phone",  "+79261234567",                "vishing",           80, "phone_fraud"),
    ("phone",  "+74951234567",                "vishing",           82, "fake_bank_call"),
]


def _rub(avg):
    lo, hi = avg * 0.1, avg * 4.0
    return round(random.lognormvariate(0, 0.8) * avg * 0.5 + lo)


def _count():
    return random.randint(50, 500000)


async def seed_static(db):
    scheme_ids = {}
    for name, name_ru, cat, total, yoy, avg_loss in SCHEMES:
        await db.execute(
            "INSERT OR IGNORE INTO schemes(name,name_ru,category,total_count,yoy_change_pct,avg_loss_rub)"
            " VALUES(?,?,?,?,?,?)",
            (name, name_ru, cat, total, yoy, avg_loss)
        )
        async with db.execute("SELECT id FROM schemes WHERE name=?", (name,)) as cur:
            row = await cur.fetchone()
            scheme_ids[name] = row[0]

    # Monthly data 2023-01 → 2024-12
    for name, _, _, total, _, _ in SCHEMES:
        sid = scheme_ids[name]
        months = []
        for y in [2023, 2024]:
            for m in range(1, 13):
                months.append(f"{y}-{m:02d}")
        base = total / 24
        for ym in months:
            noise = random.uniform(0.6, 1.6)
            cnt = max(1, int(base * noise))
            loss = cnt * random.uniform(0.5, 2.0) * \
                   dict(zip([s[0] for s in SCHEMES], [s[5] for s in SCHEMES]))[name]
            await db.execute(
                "INSERT OR IGNORE INTO scheme_monthly(scheme_id,year_month,count,loss_rub) VALUES(?,?,?,?)",
                (sid, ym, cnt, round(loss))
            )

    # Incidents (~600)
    incident_ids = []
    for name, _, _, total, _, avg_loss in SCHEMES:
        sid = scheme_ids[name]
        templates = INCIDENT_TEMPLATES[name]
        n = max(20, min(120, total // 3000))
        for _ in range(n):
            sev = random.choices(SEVERITIES, SEV_WEIGHTS)[0]
            status = random.choices(STATUSES, STA_WEIGHTS)[0]
            sector = random.choice(SECTORS)
            region = random.choice(REGIONS)
            days_ago = random.randint(0, 730)
            detected = (datetime.utcnow() - timedelta(days=days_ago)).strftime("%Y-%m-%dT%H:%M:%S")
            closed = None
            if status == "closed":
                closed = (datetime.fromisoformat(detected) + timedelta(days=random.randint(1, 30))).strftime("%Y-%m-%dT%H:%M:%S")
            loss = _rub(avg_loss) if sev in ("critical", "high") else _rub(avg_loss * 0.1)
            tpl = random.choice(templates)
            title = tpl.format(rub=f"{loss:,}", count=_count(), sector=sector, region=region)
            await db.execute(
                "INSERT INTO incidents(title,scheme_id,severity,status,victim_sector,region,loss_rub,"
                "detected_at,closed_at,source,ioc_count) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                (title, sid, sev, status, sector, region, loss, detected, closed, "seed_data",
                 random.randint(0, 8))
            )
            async with db.execute("SELECT last_insert_rowid()") as cur:
                row = await cur.fetchone()
                incident_ids.append((row[0], name))

    # Kill chain techniques
    tech_incident_counts = {t[0]: 0 for t in KILL_CHAIN_TECHNIQUES}
    for _, scheme_name in incident_ids:
        for tid in STAGE_TECHNIQUE_MAP.get(scheme_name, []):
            tech_incident_counts[tid] = tech_incident_counts.get(tid, 0) + 1

    for tid, name, name_ru, stage, tactic, desc, url in KILL_CHAIN_TECHNIQUES:
        inc_count = tech_incident_counts.get(tid, 0)
        det_rate = round(random.uniform(0.25, 0.85), 2)
        await db.execute(
            "INSERT OR IGNORE INTO kill_chain_techniques"
            "(technique_id,name,name_ru,kill_chain_stage,tactic,description,url,incident_count,detection_rate)"
            " VALUES(?,?,?,?,?,?,?,?,?)",
            (tid, name, name_ru, stage, tactic, desc, url, inc_count, det_rate)
        )

    # Sample indicators
    first_incident_id = incident_ids[0][0] if incident_ids else None
    for itype, value, threat, conf, scheme in SAMPLE_INDICATORS:
        days_ago = random.randint(1, 365)
        first = (datetime.utcnow() - timedelta(days=days_ago)).strftime("%Y-%m-%dT%H:%M:%S")
        last = (datetime.utcnow() - timedelta(days=random.randint(0, days_ago))).strftime("%Y-%m-%dT%H:%M:%S")
        await db.execute(
            "INSERT OR IGNORE INTO indicators(type,value,threat_type,confidence,source,first_seen,last_seen,is_active)"
            " VALUES(?,?,?,?,?,?,?,1)",
            (itype, value, threat, conf, "seed_data", first, last)
        )

    # Register seed connector
    await db.execute(
        "INSERT OR REPLACE INTO sources_status(connector_id,name_ru,phase,enabled,last_success,records_added)"
        " VALUES('seed_data','Статические данные (seed)',1,1,?,?)",
        (datetime.utcnow().isoformat(), len(incident_ids))
    )

    await db.commit()
