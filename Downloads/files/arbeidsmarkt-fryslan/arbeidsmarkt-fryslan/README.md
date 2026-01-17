# ArbeidsmarktInZicht Fryslân - Datavisualisaties

Dit project bevat drie datavisualisaties voor het ArbeidsmarktInZicht Fryslân platform:

1. **Baankans per MBO-kwalificatie** - Horizontaal staafdiagram met stoplicht-kleuren
2. **Onderwijsdoorstromen** - Sankey diagram voor stromen vmbo → mbo → hbo/arbeidsmarkt
3. **Arbeidsmarktprognoses** - Fan chart met onzekerheidsbanden tot 2030

## Projectstructuur

```
arbeidsmarkt-fryslan/
├── sql/                    # Database schema en queries
│   └── schema.sql          # PostgreSQL tabellen
├── scripts/                # Python data-import scripts
│   ├── import_baankans.py  # SBB baankans data
│   ├── import_doorstroom.py # DUO doorstroom data
│   └── import_roa.py       # ROA prognose data
├── visualizations/         # Visualisatie code
│   ├── baankans_chart.py   # Staafdiagram baankans
│   ├── sankey_diagram.py   # Sankey doorstroom
│   └── fan_chart.py        # Fan chart prognoses
├── data/                   # Gedownloade databestanden (niet in git)
└── docs/                   # Documentatie
```

## Installatie

### Vereisten

- Python 3.10 of hoger
- PostgreSQL 15 of hoger (optioneel, SQLite werkt ook)

### Python packages installeren

```bash
pip install pandas openpyxl psycopg2-binary sqlalchemy plotly dash
```

### Database opzetten

1. Maak een PostgreSQL database aan:
```sql
CREATE DATABASE arbeidsmarkt_fryslan;
```

2. Voer het schema script uit:
```bash
psql -d arbeidsmarkt_fryslan -f sql/schema.sql
```

## Data ophalen

### 1. SBB Baankans data
- Ga naar: https://sbb-mbo-arbeidsmarkt.databank.nl/
- Download de baankans data als Excel
- Plaats in de `data/` map

### 2. DUO Doorstroom data
- Ga naar: https://duo.nl/open_onderwijsdata/
- Download leerlingenstromen vmbo-mbo
- Plaats in de `data/` map

### 3. ROA Prognoses
- Ga naar: https://dataverse.nl/dataset.xhtml?persistentId=doi:10.34894/DVQTOG
- Download AIS tot 2030 bestanden
- Plaats in de `data/` map

## Visualisaties bekijken

Start de dashboard applicatie:

```bash
python visualizations/dashboard.py
```

Open dan http://localhost:8050 in je browser.

## Databronnen

| Bron | Data | URL |
|------|------|-----|
| SBB | Baankans per MBO-kwalificatie | https://www.s-bb.nl |
| DUO | Onderwijsdoorstromen | https://duo.nl/open_onderwijsdata/ |
| ROA | Arbeidsmarktprognoses | https://dataverse.nl |

## Licentie

Data: Zie licenties van de bronhouders (CBS, SBB, DUO, ROA)
Code: MIT License
