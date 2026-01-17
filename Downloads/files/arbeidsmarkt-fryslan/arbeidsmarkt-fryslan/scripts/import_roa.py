"""
ROA Arbeidsmarktprognoses Import Script
=======================================
Dit script importeert arbeidsmarktprognoses van ROA/POA naar de database.

Gebruik:
    python import_roa.py --bestand AIS_beroepen_2030.csv

Databron:
    ROA via DataverseNL: https://dataverse.nl/dataset.xhtml?persistentId=doi:10.34894/DVQTOG
"""

import pandas as pd
from sqlalchemy import create_engine
import argparse
import os
from pathlib import Path

# ============================================
# CONFIGURATIE - PAS DEZE WAARDEN AAN
# ============================================

DB_CONFIG = {
    'type': 'sqlite',  # 'postgresql' of 'sqlite'
    'sqlite_path': 'arbeidsmarkt_fryslan.db',
    'host': 'localhost',
    'port': 5432,
    'database': 'arbeidsmarkt_fryslan',
    'user': 'postgres',
    'password': 'jouw_wachtwoord'
}


def get_database_engine():
    """Maak database connectie."""
    if DB_CONFIG['type'] == 'sqlite':
        db_path = Path(__file__).parent.parent / 'data' / DB_CONFIG['sqlite_path']
        return create_engine(f"sqlite:///{db_path}")
    else:
        return create_engine(
            f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
            f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
        )


def standaardiseer_kolomnamen(df):
    """Standaardiseer kolomnamen naar database formaat."""
    kolom_mapping = {
        # Classificatie
        'beroepsklasse': 'beroepsklasse',
        'beroep': 'beroepsklasse',
        'beroepssegment': 'beroepssegment',
        'segment': 'beroepssegment',
        'opleidingstype': 'opleidingstype',
        'opleiding': 'opleidingstype',
        'opleidingsniveau': 'opleidingsniveau',
        'niveau': 'opleidingsniveau',
        
        # Tijdreeks
        'jaar': 'jaar',
        'prognosejaar': 'jaar',
        
        # Cijfers
        'werkgelegenheid': 'werkgelegenheid',
        'werkzame personen': 'werkgelegenheid',
        'werkgelegenheid_min': 'werkgelegenheid_min',
        'werkgelegenheid_max': 'werkgelegenheid_max',
        
        # Percentages
        'uitbreidingsvraag': 'uitbreidingsvraag',
        'uitbreiding': 'uitbreidingsvraag',
        'vervangingsvraag': 'vervangingsvraag',
        'vervanging': 'vervangingsvraag',
        'instroom': 'instroom',
        'arbeidsmarktinstroom': 'instroom',
        
        # ROA indicatoren
        'ita': 'ita',
        'indicator toekomstige arbeidsmarkt': 'ita',
        'itkp': 'itkp',
        'indicator toekomstige knelpunten': 'itkp',
        'itk': 'itkp',
        
        # Regio
        'regio': 'regio',
        'provincie': 'regio',
        
        # Scenario
        'scenario': 'scenario'
    }
    
    df.columns = df.columns.str.lower().str.strip()
    df = df.rename(columns=kolom_mapping)
    return df


def bepaal_opleidingsniveau(opleiding_str):
    """Bepaal opleidingsniveau uit opleidingstype string."""
    if pd.isna(opleiding_str):
        return None
    opleiding_lower = str(opleiding_str).lower()
    
    if 'wo' in opleiding_lower or 'wetenschappelijk' in opleiding_lower:
        return 'WO'
    elif 'hbo' in opleiding_lower or 'hoger beroeps' in opleiding_lower:
        return 'HBO'
    elif 'mbo' in opleiding_lower or 'middelbaar beroeps' in opleiding_lower:
        return 'MBO'
    elif 'vmbo' in opleiding_lower or 'havo' in opleiding_lower or 'vwo' in opleiding_lower:
        return 'VO'
    elif 'bo' in opleiding_lower or 'basisonderwijs' in opleiding_lower:
        return 'BO'
    else:
        return 'Overig'


def genereer_onzekerheidsband(df, kolom='werkgelegenheid', onzekerheid_pct=0.15):
    """
    Genereer min/max waarden voor onzekerheidsband indien niet aanwezig.
    
    De onzekerheidsband groeit met de tijd (verder in de toekomst = meer onzekerheid).
    """
    if 'werkgelegenheid_min' not in df.columns:
        # Bepaal basisjaar
        basis_jaar = df['jaar'].min() if 'jaar' in df.columns else 2024
        
        def bereken_onzekerheid(row):
            if pd.isna(row[kolom]):
                return None, None
            
            waarde = row[kolom]
            jaar = row.get('jaar', basis_jaar)
            
            # Onzekerheid groeit met 2% per jaar
            jaren_verschil = max(0, jaar - basis_jaar)
            factor = onzekerheid_pct + (0.02 * jaren_verschil)
            
            return waarde * (1 - factor), waarde * (1 + factor)
        
        df[['werkgelegenheid_min', 'werkgelegenheid_max']] = df.apply(
            lambda row: pd.Series(bereken_onzekerheid(row)), axis=1
        )
    
    return df


def importeer_roa(bestandspad, scenario='basis', regio='Landelijk'):
    """
    Importeer ROA prognose data uit CSV/Excel bestand.
    
    Parameters:
        bestandspad: Pad naar het databestand
        scenario: 'basis', 'hoog', of 'laag'
        regio: Regionaam (default: 'Landelijk')
    """
    print(f"\n📊 ROA prognose data importeren uit: {bestandspad}")
    
    if not os.path.exists(bestandspad):
        print(f"❌ Fout: Bestand niet gevonden: {bestandspad}")
        return
    
    # Lees bestand
    if bestandspad.endswith('.xlsx') or bestandspad.endswith('.xls'):
        df = pd.read_excel(bestandspad)
    elif bestandspad.endswith('.dta'):
        # Stata formaat (ROA levert soms in dit formaat)
        df = pd.read_stata(bestandspad)
    else:
        try:
            df = pd.read_csv(bestandspad, sep=';', encoding='utf-8')
        except:
            df = pd.read_csv(bestandspad, sep=',', encoding='utf-8')
    
    print(f"   Gevonden: {len(df)} rijen")
    
    # Standaardiseer kolomnamen
    df = standaardiseer_kolomnamen(df)
    print(f"   Kolommen: {list(df.columns)}")
    
    # Bepaal opleidingsniveau indien niet aanwezig
    if 'opleidingsniveau' not in df.columns and 'opleidingstype' in df.columns:
        df['opleidingsniveau'] = df['opleidingstype'].apply(bepaal_opleidingsniveau)
    
    # Genereer onzekerheidsband indien niet aanwezig
    if 'werkgelegenheid' in df.columns:
        df = genereer_onzekerheidsband(df)
    
    # Voeg standaard waarden toe
    if 'regio' not in df.columns:
        df['regio'] = regio
    
    if 'scenario' not in df.columns:
        df['scenario'] = scenario
    
    # Selecteer kolommen
    kolommen = [
        'beroepsklasse', 'beroepssegment', 'opleidingstype', 'opleidingsniveau',
        'jaar', 'werkgelegenheid', 'werkgelegenheid_min', 'werkgelegenheid_max',
        'uitbreidingsvraag', 'vervangingsvraag', 'instroom', 'ita', 'itkp',
        'regio', 'scenario'
    ]
    
    beschikbare_kolommen = [k for k in kolommen if k in df.columns]
    df_export = df[beschikbare_kolommen].copy()
    
    # Converteer percentages indien nodig (soms als geheel getal)
    for pct_kolom in ['uitbreidingsvraag', 'vervangingsvraag', 'instroom']:
        if pct_kolom in df_export.columns:
            # Als waarden > 10 zijn, zijn het waarschijnlijk hele getallen
            if df_export[pct_kolom].max() > 10:
                df_export[pct_kolom] = df_export[pct_kolom] / 100
    
    # Database connectie
    engine = get_database_engine()
    
    try:
        df_export.to_sql('roa_prognoses', engine, if_exists='append', index=False)
        print(f"✅ Succes: {len(df_export)} rijen geïmporteerd naar roa_prognoses")
    except Exception as e:
        print(f"❌ Fout bij importeren: {e}")
    
    # Samenvatting
    print("\n📈 Samenvatting:")
    if 'beroepsklasse' in df_export.columns:
        print(f"   Beroepsklassen: {df_export['beroepsklasse'].nunique()}")
    if 'opleidingstype' in df_export.columns:
        print(f"   Opleidingstypes: {df_export['opleidingstype'].nunique()}")
    if 'jaar' in df_export.columns:
        print(f"   Jaren: {df_export['jaar'].min()} - {df_export['jaar'].max()}")
    if 'ita' in df_export.columns:
        ita_goed = (df_export['ita'] < 1.00).sum()
        print(f"   Opleidingen met goed perspectief (ITA < 1): {ita_goed}")
    
    return df_export


def main():
    parser = argparse.ArgumentParser(
        description='Importeer ROA arbeidsmarktprognoses naar database'
    )
    parser.add_argument(
        '--bestand', '-b',
        type=str,
        required=True,
        help='Pad naar het data bestand'
    )
    parser.add_argument(
        '--scenario', '-s',
        type=str,
        default='basis',
        choices=['basis', 'hoog', 'laag'],
        help='Prognosescenario'
    )
    parser.add_argument(
        '--regio', '-r',
        type=str,
        default='Landelijk',
        help='Regionaam'
    )
    
    args = parser.parse_args()
    importeer_roa(args.bestand, args.scenario, args.regio)


if __name__ == '__main__':
    main()
