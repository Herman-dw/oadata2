"""
SBB Baankans Data Import Script
================================
Dit script importeert baankans data van SBB naar de database.

Gebruik:
    python import_baankans.py --bestand baankans_2024.xlsx

Databron:
    SBB Atlas mbo-arbeidsmarkt: https://sbb-mbo-arbeidsmarkt.databank.nl/
"""

import pandas as pd
from sqlalchemy import create_engine
import argparse
import os
from pathlib import Path

# ============================================
# CONFIGURATIE - PAS DEZE WAARDEN AAN
# ============================================

# Database configuratie
DB_CONFIG = {
    'type': 'sqlite',  # 'postgresql' of 'sqlite'
    'sqlite_path': 'arbeidsmarkt_fryslan.db',
    # PostgreSQL instellingen (alleen nodig als type = 'postgresql')
    'host': 'localhost',
    'port': 5432,
    'database': 'arbeidsmarkt_fryslan',
    'user': 'postgres',
    'password': 'jouw_wachtwoord'  # <-- VERANDER DIT!
}


def get_database_engine():
    """Maak database connectie op basis van configuratie."""
    if DB_CONFIG['type'] == 'sqlite':
        db_path = Path(__file__).parent.parent / 'data' / DB_CONFIG['sqlite_path']
        return create_engine(f"sqlite:///{db_path}")
    else:
        return create_engine(
            f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
            f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
        )


def standaardiseer_kolomnamen(df):
    """
    Standaardiseer kolomnamen naar database formaat.
    SBB bestanden kunnen verschillende kolomnamen hebben.
    """
    # Mapping van mogelijke kolomnamen naar standaard namen
    kolom_mapping = {
        # CREBO code varianten
        'crebo': 'crebo_code',
        'crebo-code': 'crebo_code',
        'crebo code': 'crebo_code',
        'crebonummer': 'crebo_code',
        
        # Kwalificatie naam varianten
        'kwalificatie': 'kwalificatie_naam',
        'opleiding': 'kwalificatie_naam',
        'opleidingsnaam': 'kwalificatie_naam',
        'naam': 'kwalificatie_naam',
        
        # Sectorkamer varianten
        'sector': 'sectorkamer',
        'domein': 'sectorkamer',
        
        # Niveau varianten
        'mbo-niveau': 'niveau',
        'mbo niveau': 'niveau',
        'niv': 'niveau',
        
        # Leerweg varianten
        'leerweg': 'leerweg',
        'bol/bbl': 'leerweg',
        
        # Baankans varianten
        'baankans': 'baankans_categorie',
        'baankans indicator': 'baankans_categorie',
        'arbeidsmarktperspectief': 'baankans_categorie',
        
        # Gediplomeerden varianten
        'gediplomeerden': 'gediplomeerden',
        'aantal gediplomeerden': 'gediplomeerden',
        'diplomeerden': 'gediplomeerden',
        
        # Vacatures varianten
        'vacatures': 'vacatures',
        'aantal vacatures': 'vacatures',
        
        # Jaar varianten
        'jaar': 'peiljaar',
        'peiljaar': 'peiljaar',
        'meetjaar': 'peiljaar'
    }
    
    # Kolomnamen naar lowercase
    df.columns = df.columns.str.lower().str.strip()
    
    # Hernoem kolommen op basis van mapping
    df = df.rename(columns=kolom_mapping)
    
    return df


def bereken_baankans_score(categorie):
    """Zet baankans categorie om naar numerieke score."""
    scores = {
        'goed': 1.00,
        'ruim voldoende': 0.80,
        'voldoende': 0.60,
        'matig': 0.40,
        'slecht': 0.20
    }
    if pd.isna(categorie):
        return None
    return scores.get(str(categorie).lower(), None)


def importeer_baankans(bestandspad, peiljaar=None):
    """
    Importeer baankans data uit Excel/CSV bestand.
    
    Parameters:
        bestandspad: Pad naar het databestand
        peiljaar: Optioneel peiljaar (wordt uit bestand gehaald indien mogelijk)
    """
    print(f"\n📊 Baankans data importeren uit: {bestandspad}")
    
    # Controleer of bestand bestaat
    if not os.path.exists(bestandspad):
        print(f"❌ Fout: Bestand niet gevonden: {bestandspad}")
        return
    
    # Lees bestand (Excel of CSV)
    if bestandspad.endswith('.xlsx') or bestandspad.endswith('.xls'):
        df = pd.read_excel(bestandspad)
    else:
        # Probeer verschillende scheidingstekens
        try:
            df = pd.read_csv(bestandspad, sep=';', encoding='utf-8')
        except:
            df = pd.read_csv(bestandspad, sep=',', encoding='utf-8')
    
    print(f"   Gevonden: {len(df)} rijen")
    print(f"   Kolommen: {list(df.columns)}")
    
    # Standaardiseer kolomnamen
    df = standaardiseer_kolomnamen(df)
    print(f"   Gestandaardiseerde kolommen: {list(df.columns)}")
    
    # Voeg peiljaar toe indien niet aanwezig
    if 'peiljaar' not in df.columns:
        if peiljaar:
            df['peiljaar'] = peiljaar
        else:
            df['peiljaar'] = 2024  # Default
            print("   ⚠️  Peiljaar niet gevonden, default 2024 gebruikt")
    
    # Bereken baankans score indien categorie aanwezig
    if 'baankans_categorie' in df.columns and 'baankans_score' not in df.columns:
        df['baankans_score'] = df['baankans_categorie'].apply(bereken_baankans_score)
    
    # Voeg standaard regio toe
    if 'regio' not in df.columns:
        df['regio'] = 'Landelijk'
    
    # Selecteer alleen relevante kolommen
    kolommen = [
        'crebo_code', 'kwalificatie_naam', 'sectorkamer', 'niveau', 
        'leerweg', 'baankans_score', 'baankans_categorie', 
        'gediplomeerden', 'vacatures', 'peiljaar', 'regio'
    ]
    
    # Houd alleen kolommen die bestaan
    beschikbare_kolommen = [k for k in kolommen if k in df.columns]
    df_export = df[beschikbare_kolommen].copy()
    
    # Database connectie
    engine = get_database_engine()
    
    # Schrijf naar database
    try:
        df_export.to_sql('sbb_baankans', engine, if_exists='append', index=False)
        print(f"✅ Succes: {len(df_export)} rijen geïmporteerd naar sbb_baankans")
    except Exception as e:
        print(f"❌ Fout bij importeren: {e}")
        
        # Probeer rij voor rij (voor het vinden van problematische data)
        print("   Probeer alternatieve import methode...")
        df_export.to_sql('sbb_baankans', engine, if_exists='append', index=False,
                        method='multi', chunksize=100)
    
    # Toon samenvatting
    print("\n📈 Samenvatting geïmporteerde data:")
    print(f"   Sectorkamers: {df_export['sectorkamer'].nunique() if 'sectorkamer' in df_export.columns else 'n.v.t.'}")
    print(f"   Niveaus: {sorted(df_export['niveau'].dropna().unique().tolist()) if 'niveau' in df_export.columns else 'n.v.t.'}")
    print(f"   Peiljaar: {df_export['peiljaar'].iloc[0] if 'peiljaar' in df_export.columns else 'n.v.t.'}")
    
    return df_export


def main():
    """Hoofdfunctie voor command-line gebruik."""
    parser = argparse.ArgumentParser(
        description='Importeer SBB Baankans data naar database'
    )
    parser.add_argument(
        '--bestand', '-b',
        type=str,
        required=True,
        help='Pad naar het Excel/CSV bestand met baankans data'
    )
    parser.add_argument(
        '--peiljaar', '-j',
        type=int,
        default=None,
        help='Peiljaar van de data (optioneel)'
    )
    
    args = parser.parse_args()
    importeer_baankans(args.bestand, args.peiljaar)


if __name__ == '__main__':
    main()
