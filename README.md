# ArbeidsmarktInZicht Fryslân - Datavisualisaties

Dit project bevat drie datavisualisaties voor het ArbeidsmarktInZicht Fryslân platform:

1. **Baankans per MBO-kwalificatie** - Horizontaal staafdiagram met stoplicht-kleuren
2. **Onderwijsdoorstromen** - Sankey diagram voor stromen vmbo → mbo → hbo/arbeidsmarkt
3. **Arbeidsmarktprognoses** - Fan chart met onzekerheidsbanden tot 2030

## Snel starten

```bash
# Setup uitvoeren (installeert packages, maakt database, laadt demo data)
python setup.py

# Dashboard starten
python visualizations/dashboard.py

# Open browser: http://localhost:8050
```

## Projectstructuur

```
oadata2/
├── sql/                    # Database schema
│   └── schema.sql          # PostgreSQL/SQLite tabellen
├── scripts/                # Python data-import scripts
│   ├── import_baankans.py  # SBB baankans data
│   ├── import_doorstroom.py # DUO doorstroom data
│   └── import_roa.py       # ROA prognose data
├── visualizations/         # Dashboard applicatie
│   └── dashboard.py        # Dash applicatie met alle visualisaties
├── data/                   # Database en databestanden (niet in git)
├── setup.py                # Automatische setup script
├── requirements.txt        # Python dependencies
└── README.md               # Deze documentatie
```

## Visualisaties

### 1. Baankans per MBO-kwalificatie

Horizontaal staafdiagram met stoplicht-kleursysteem:
- **Groen**: Baankans "goed" of "ruim voldoende"
- **Oranje**: Baankans "voldoende" of "matig"
- **Rood**: Baankans "slecht"

**Filters:**
- Sectorkamer (bijv. Zorg & Welzijn, Techniek)
- MBO-niveau (1, 2, 3, 4)
- Leerweg (BOL, BBL)
- Regio (Fryslân / Landelijk)

### 2. Onderwijsdoorstromen (Sankey diagram)

4-koloms Sankey diagram dat de complete leerlingenstromen toont:
1. **VMBO-profiel** - Herkomst van leerlingen
2. **MBO-instroom** - Sectorkamer waar leerlingen instromen
3. **MBO-uitstroom** - Diploma of uitval
4. **Bestemming** - HBO, arbeidsmarkt of uitval

**Kleurcodering:**
- Groen: Diploma / doorstroom
- Rood: Uitval
- Blauw: HBO
- Oranje: Arbeidsmarkt

**Filters:**
- Schooljaar

### 3. Arbeidsmarktprognoses (Fan chart)

Fan chart met dubbele onzekerheidsbanden:
- **Donkere band**: 50% betrouwbaarheidsinterval
- **Lichte band**: 90% betrouwbaarheidsinterval
- **Centrale lijn**: Basisprognose

De onzekerheid neemt toe naarmate de prognose verder in de toekomst ligt.

**Filters:**
- Beroepsklasse
- Opleidingsniveau (MBO, HBO, WO)
- Regio (Fryslân / Landelijk)
- Indicator:
  - Werkgelegenheid
  - ITA (Indicator Toekomstige Arbeidsmarkt)
  - ITKP (Indicator Toekomstige Knelpunten Personeel)
  - Uitbreidingsvraag (%)
  - Vervangingsvraag (%)

**Interpretatie indicatoren:**
- ITA < 1.0 = goed arbeidsmarktperspectief (tekort aan personeel)
- ITKP < 1.0 = grote knelpunten voor werkgevers bij werving

## Installatie

### Vereisten

- Python 3.10 of hoger
- PostgreSQL 15 of hoger (optioneel, SQLite werkt ook)

### Automatische setup

```bash
python setup.py
```

Dit script:
1. Installeert alle benodigde Python packages
2. Maakt de SQLite database aan
3. Laadt demo data voor testen

### Handmatige installatie

```bash
pip install pandas openpyxl sqlalchemy plotly dash
```

## Echte data importeren

### 1. SBB Baankans data

```bash
# Download data van: https://sbb-mbo-arbeidsmarkt.databank.nl/
python scripts/import_baankans.py --bestand data/baankans.xlsx
```

### 2. DUO Doorstroom data

```bash
# Download data van: https://duo.nl/open_onderwijsdata/
python scripts/import_doorstroom.py --bestand data/doorstroom.csv --regio FR
```

### 3. ROA Prognoses

```bash
# Download data van: https://dataverse.nl/dataset.xhtml?persistentId=doi:10.34894/DVQTOG
python scripts/import_roa.py --bestand data/AIS_beroepen_2030.csv --regio Fryslân
```

## Databronnen

| Bron | Data | URL |
|------|------|-----|
| SBB | Baankans per MBO-kwalificatie | https://www.s-bb.nl |
| DUO | Onderwijsdoorstromen | https://duo.nl/open_onderwijsdata/ |
| ROA | Arbeidsmarktprognoses | https://dataverse.nl |

## Licentie

Data: Zie licenties van de bronhouders (CBS, SBB, DUO, ROA)
Code: MIT License
