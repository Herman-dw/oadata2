"""
Setup Script - ArbeidsmarktInZicht Fryslân
==========================================
Dit script:
1. Installeert benodigde packages
2. Maakt de database aan
3. Laadt demo data voor testen

Gebruik:
    python setup.py
"""

import subprocess
import sys
import os
from pathlib import Path

def installeer_packages():
    """Installeer benodigde Python packages."""
    print("\n📦 Stap 1: Python packages installeren...")
    
    packages = [
        'pandas',
        'openpyxl',
        'sqlalchemy',
        'plotly',
        'dash'
    ]
    
    for package in packages:
        print(f"   Installeren: {package}...")
        try:
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install', 
                package, '--quiet', '--break-system-packages'
            ])
        except subprocess.CalledProcessError:
            # Probeer zonder --break-system-packages
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install', 
                package, '--quiet'
            ])
    
    print("   ✅ Packages geïnstalleerd")


def maak_database():
    """Maak SQLite database met schema en demo data."""
    print("\n🗄️  Stap 2: Database aanmaken...")
    
    import pandas as pd
    from sqlalchemy import create_engine, text
    
    # Bepaal paden
    project_dir = Path(__file__).parent
    data_dir = project_dir / 'data'
    data_dir.mkdir(exist_ok=True)
    
    db_path = data_dir / 'arbeidsmarkt_fryslan.db'
    engine = create_engine(f'sqlite:///{db_path}')
    
    # Lees en voer SQL schema uit
    schema_path = project_dir / 'sql' / 'schema.sql'
    if schema_path.exists():
        with open(schema_path, 'r') as f:
            # SQLite ondersteunt niet alle PostgreSQL syntax, 
            # dus we maken simpele tabellen
            pass
    
    # Maak tabellen direct
    with engine.connect() as conn:
        # Baankans tabel
        conn.execute(text('''
            CREATE TABLE IF NOT EXISTS sbb_baankans (
                crebo_code TEXT,
                kwalificatie_naam TEXT,
                sectorkamer TEXT,
                niveau INTEGER,
                leerweg TEXT,
                baankans_score REAL,
                baankans_categorie TEXT,
                gediplomeerden INTEGER,
                vacatures INTEGER,
                peiljaar INTEGER,
                regio TEXT DEFAULT 'Landelijk'
            )
        '''))
        
        # Doorstroom tabel
        conn.execute(text('''
            CREATE TABLE IF NOT EXISTS duo_doorstroom (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                schooljaar TEXT,
                vmbo_vestiging_brin TEXT,
                vmbo_profiel TEXT,
                mbo_instelling_brin TEXT,
                mbo_sectorkamer TEXT,
                aantal_leerlingen INTEGER,
                verwantschap TEXT,
                stroom_type TEXT,
                regio_code TEXT
            )
        '''))
        
        # Prognoses tabel
        conn.execute(text('''
            CREATE TABLE IF NOT EXISTS roa_prognoses (
                beroepsklasse TEXT,
                beroepssegment TEXT,
                opleidingstype TEXT,
                opleidingsniveau TEXT,
                jaar INTEGER,
                werkgelegenheid INTEGER,
                werkgelegenheid_min INTEGER,
                werkgelegenheid_max INTEGER,
                uitbreidingsvraag REAL,
                vervangingsvraag REAL,
                instroom REAL,
                ita REAL,
                itkp REAL,
                regio TEXT DEFAULT 'Landelijk',
                scenario TEXT DEFAULT 'basis'
            )
        '''))
        
        conn.commit()
    
    print(f"   ✅ Database aangemaakt: {db_path}")
    return engine


def laad_demo_data(engine):
    """Laad demo data voor testen."""
    print("\n📊 Stap 3: Demo data laden...")
    
    import pandas as pd
    
    # Demo baankans data
    baankans_data = pd.DataFrame({
        'crebo_code': ['25480', '25491', '25295', '25296', '25171', '25187', '25183', '25162', '25126', '25233'],
        'kwalificatie_naam': [
            'Verpleegkundige', 'Verzorgende-IG', 'Eerste monteur elektrotechnische installaties',
            'Installatiemonteur', 'Financieel administratief medewerker', 'Software developer',
            'Kok', 'Logistiek medewerker', 'Commercieel medewerker', 'Laborant'
        ],
        'sectorkamer': [
            'Zorg & Welzijn', 'Zorg & Welzijn', 'Techniek & Gebouwde Omgeving',
            'Techniek & Gebouwde Omgeving', 'Economie & Administratie', 'ICT',
            'Voedsel, Groen & Gastvrijheid', 'Mobiliteit & Transport', 
            'Handel & Ondernemerschap', 'Techniek & Gebouwde Omgeving'
        ],
        'niveau': [4, 3, 3, 3, 3, 4, 3, 2, 4, 4],
        'leerweg': ['BOL', 'BOL', 'BBL', 'BBL', 'BOL', 'BOL', 'BBL', 'BOL', 'BOL', 'BOL'],
        'baankans_score': [1.0, 1.0, 1.0, 0.8, 0.4, 1.0, 0.6, 0.8, 0.4, 0.6],
        'baankans_categorie': [
            'Goed', 'Goed', 'Goed', 'Ruim voldoende', 'Matig',
            'Goed', 'Voldoende', 'Ruim voldoende', 'Matig', 'Voldoende'
        ],
        'gediplomeerden': [1200, 2500, 800, 600, 1500, 400, 900, 700, 500, 300],
        'vacatures': [3500, 5000, 2000, 1200, 600, 1500, 800, 1000, 400, 350],
        'peiljaar': [2024] * 10,
        'regio': ['Fryslân'] * 10
    })
    
    baankans_data.to_sql('sbb_baankans', engine, if_exists='append', index=False)
    print(f"   Baankans: {len(baankans_data)} opleidingen geladen")
    
    # Demo doorstroom data
    doorstroom_data = pd.DataFrame({
        'schooljaar': ['2023-2024'] * 12,
        'vmbo_profiel': [
            'Zorg & Welzijn', 'Zorg & Welzijn', 'Zorg & Welzijn',
            'Techniek', 'Techniek', 'Techniek', 'Techniek',
            'Economie', 'Economie', 'Economie',
            'Groen', 'Groen'
        ],
        'mbo_sectorkamer': [
            'Zorg & Welzijn', 'Economie & Administratie', 'Voedsel, Groen & Gastvrijheid',
            'Techniek & Gebouwde Omgeving', 'ICT', 'Economie & Administratie', 'Mobiliteit & Transport',
            'Economie & Administratie', 'Handel & Ondernemerschap', 'ICT',
            'Voedsel, Groen & Gastvrijheid', 'Techniek & Gebouwde Omgeving'
        ],
        'aantal_leerlingen': [850, 120, 80, 620, 180, 100, 150, 540, 260, 120, 320, 80],
        'regio_code': ['FR01'] * 12
    })
    
    doorstroom_data.to_sql('duo_doorstroom', engine, if_exists='append', index=False)
    print(f"   Doorstroom: {len(doorstroom_data)} stromen geladen")
    
    # Demo prognose data
    jaren = list(range(2024, 2031))
    beroepen_info = [
        ('Zorgpersoneel', 100000, 1.03),
        ('ICT-specialisten', 50000, 1.05),
        ('Technici', 75000, 1.01),
        ('Administratief personeel', 60000, 0.98),
        ('Onderwijspersoneel', 45000, 1.02)
    ]
    
    prognose_data = []
    for beroep, basis, groei in beroepen_info:
        for i, jaar in enumerate(jaren):
            waarde = basis * (groei ** i)
            onzekerheid = 0.05 + (0.02 * i)
            prognose_data.append({
                'beroepsklasse': beroep,
                'jaar': jaar,
                'werkgelegenheid': int(waarde),
                'werkgelegenheid_min': int(waarde * (1 - onzekerheid)),
                'werkgelegenheid_max': int(waarde * (1 + onzekerheid)),
                'ita': round(1.0 / groei, 2) if groei > 1 else round(groei, 2),
                'regio': 'Fryslân',
                'scenario': 'basis'
            })
    
    pd.DataFrame(prognose_data).to_sql('roa_prognoses', engine, if_exists='append', index=False)
    print(f"   Prognoses: {len(prognose_data)} datapunten geladen")
    
    print("   ✅ Demo data geladen")


def toon_instructies():
    """Toon vervolgstappen."""
    print("\n" + "="*60)
    print("✅ Setup voltooid!")
    print("="*60)
    print("""
VOLGENDE STAPPEN:

1. Start het dashboard:
   cd arbeidsmarkt-fryslan
   python visualizations/dashboard.py

2. Open je browser:
   http://localhost:8050

3. Echte data importeren (optioneel):
   - Download data van SBB, DUO, ROA
   - Plaats bestanden in de 'data' map
   - Voer import scripts uit:
     python scripts/import_baankans.py --bestand data/baankans.xlsx
     python scripts/import_doorstroom.py --bestand data/doorstroom.csv
     python scripts/import_roa.py --bestand data/prognoses.csv

DATABRONNEN:
- SBB Baankans: https://sbb-mbo-arbeidsmarkt.databank.nl/
- DUO Open Data: https://duo.nl/open_onderwijsdata/
- ROA Prognoses: https://dataverse.nl/dataset.xhtml?persistentId=doi:10.34894/DVQTOG
""")


def main():
    print("\n" + "="*60)
    print("ArbeidsmarktInZicht Fryslân - Setup")
    print("="*60)
    
    try:
        installeer_packages()
        engine = maak_database()
        laad_demo_data(engine)
        toon_instructies()
    except Exception as e:
        print(f"\n❌ Fout tijdens setup: {e}")
        print("   Probeer handmatig: pip install pandas plotly dash sqlalchemy")
        raise


if __name__ == '__main__':
    main()
