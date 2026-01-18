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
        
        # Doorstroom tabel (uitgebreid voor 4-koloms Sankey)
        conn.execute(text('''
            CREATE TABLE IF NOT EXISTS duo_doorstroom (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                schooljaar TEXT,
                vmbo_vestiging_brin TEXT,
                vmbo_profiel TEXT,
                mbo_instelling_brin TEXT,
                mbo_sectorkamer TEXT,
                mbo_uitstroom TEXT,
                bestemming TEXT,
                aantal_leerlingen INTEGER,
                verwantschap TEXT,
                stroom_type TEXT,
                regio_code TEXT
            )
        '''))
        
        # Prognoses tabel (uitgebreid met 50% interval)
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
                werkgelegenheid_p25 INTEGER,
                werkgelegenheid_p75 INTEGER,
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
    
    # Demo doorstroom data (uitgebreid voor 4-koloms Sankey)
    doorstroom_data = pd.DataFrame({
        'schooljaar': ['2023-2024'] * 24,
        'vmbo_profiel': [
            # Zorg & Welzijn route
            'Zorg & Welzijn', 'Zorg & Welzijn', 'Zorg & Welzijn', 'Zorg & Welzijn',
            'Zorg & Welzijn', 'Zorg & Welzijn',
            # Techniek route
            'Techniek', 'Techniek', 'Techniek', 'Techniek', 'Techniek', 'Techniek',
            # Economie route
            'Economie', 'Economie', 'Economie', 'Economie', 'Economie', 'Economie',
            # Groen route
            'Groen', 'Groen', 'Groen', 'Groen', 'Groen', 'Groen'
        ],
        'mbo_sectorkamer': [
            # Zorg & Welzijn instroom
            'Zorg & Welzijn', 'Zorg & Welzijn', 'Zorg & Welzijn',
            'Economie & Administratie', 'Economie & Administratie', 'Voedsel & Gastvrijheid',
            # Techniek instroom
            'Techniek & Gebouwde Omgeving', 'Techniek & Gebouwde Omgeving', 'Techniek & Gebouwde Omgeving',
            'ICT', 'ICT', 'Economie & Administratie',
            # Economie instroom
            'Economie & Administratie', 'Economie & Administratie', 'Economie & Administratie',
            'Handel & Ondernemerschap', 'Handel & Ondernemerschap', 'ICT',
            # Groen instroom
            'Voedsel & Gastvrijheid', 'Voedsel & Gastvrijheid', 'Voedsel & Gastvrijheid',
            'Techniek & Gebouwde Omgeving', 'Techniek & Gebouwde Omgeving', 'Economie & Administratie'
        ],
        'mbo_uitstroom': [
            # Zorg & Welzijn uitstroom
            'Diploma', 'Diploma', 'Uitval',
            'Diploma', 'Uitval', 'Diploma',
            # Techniek uitstroom
            'Diploma', 'Diploma', 'Uitval',
            'Diploma', 'Uitval', 'Diploma',
            # Economie uitstroom
            'Diploma', 'Diploma', 'Uitval',
            'Diploma', 'Uitval', 'Diploma',
            # Groen uitstroom
            'Diploma', 'Diploma', 'Uitval',
            'Diploma', 'Uitval', 'Diploma'
        ],
        'bestemming': [
            # Zorg & Welzijn bestemming
            'HBO', 'Arbeidsmarkt', 'Uitval',
            'HBO', 'Uitval', 'Arbeidsmarkt',
            # Techniek bestemming
            'HBO', 'Arbeidsmarkt', 'Uitval',
            'HBO', 'Uitval', 'Arbeidsmarkt',
            # Economie bestemming
            'HBO', 'Arbeidsmarkt', 'Uitval',
            'Arbeidsmarkt', 'Uitval', 'HBO',
            # Groen bestemming
            'Arbeidsmarkt', 'Arbeidsmarkt', 'Uitval',
            'HBO', 'Uitval', 'Arbeidsmarkt'
        ],
        'aantal_leerlingen': [
            # Zorg & Welzijn aantallen
            280, 420, 150, 80, 40, 80,
            # Techniek aantallen
            200, 300, 120, 100, 80, 100,
            # Economie aantallen
            180, 260, 100, 140, 60, 80,
            # Groen aantallen
            100, 140, 80, 60, 40, 60
        ],
        'regio_code': ['FR01'] * 24
    })

    doorstroom_data.to_sql('duo_doorstroom', engine, if_exists='append', index=False)
    print(f"   Doorstroom: {len(doorstroom_data)} stromen geladen")
    
    # Demo prognose data (uitgebreid met 50% interval en alle indicatoren)
    jaren = list(range(2024, 2031))
    beroepen_info = [
        ('Zorgpersoneel', 100000, 1.03, 0.85),      # beroep, basis, groei, ita
        ('ICT-specialisten', 50000, 1.05, 0.75),
        ('Technici', 75000, 1.01, 0.95),
        ('Administratief personeel', 60000, 0.98, 1.15),
        ('Onderwijspersoneel', 45000, 1.02, 0.90)
    ]
    opleidingsniveaus = ['MBO', 'HBO', 'WO']
    regios = ['Fryslân', 'Landelijk']

    prognose_data = []
    for beroep, basis, groei, ita_basis in beroepen_info:
        for niveau in opleidingsniveaus:
            # Pas basis aan per niveau
            niveau_factor = 1.0 if niveau == 'MBO' else 0.6 if niveau == 'HBO' else 0.3
            for regio in regios:
                # Pas aan voor regio
                regio_factor = 0.05 if regio == 'Fryslân' else 1.0

                for i, jaar in enumerate(jaren):
                    waarde = basis * niveau_factor * regio_factor * (groei ** i)
                    # Groeiende onzekerheid over tijd
                    onzekerheid_50 = 0.03 + (0.01 * i)  # 50% interval (smaller)
                    onzekerheid_90 = 0.08 + (0.025 * i)  # 90% interval (larger)

                    # ITA en ITKP variëren over tijd
                    ita_waarde = ita_basis + (0.02 * i) * (1 if groei < 1 else -1)
                    itkp_waarde = 1.0 / ita_waarde if ita_waarde > 0 else 1.0

                    # Uitbreidings- en vervangingsvraag
                    uitbreidingsvraag = (groei - 1) * 100
                    vervangingsvraag = 3.5 + (0.2 * i)  # Stijgt door vergrijzing
                    instroom = uitbreidingsvraag + vervangingsvraag - 0.5

                    prognose_data.append({
                        'beroepsklasse': beroep,
                        'opleidingsniveau': niveau,
                        'regio': regio,
                        'jaar': jaar,
                        'werkgelegenheid': int(waarde),
                        # 90% interval
                        'werkgelegenheid_min': int(waarde * (1 - onzekerheid_90)),
                        'werkgelegenheid_max': int(waarde * (1 + onzekerheid_90)),
                        # 50% interval
                        'werkgelegenheid_p25': int(waarde * (1 - onzekerheid_50)),
                        'werkgelegenheid_p75': int(waarde * (1 + onzekerheid_50)),
                        # Indicatoren
                        'ita': round(ita_waarde, 2),
                        'itkp': round(itkp_waarde, 2),
                        'uitbreidingsvraag': round(uitbreidingsvraag, 1),
                        'vervangingsvraag': round(vervangingsvraag, 1),
                        'instroom': round(instroom, 1),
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
