"""
DUO Onderwijsdoorstromen Import Script
======================================
Dit script importeert doorstroomdata van DUO naar de database.

Gebruik:
    python import_doorstroom.py --bestand leerlingenstromen.csv --regio FR

Databron:
    DUO Open Onderwijsdata: https://duo.nl/open_onderwijsdata/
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

# Fryslân gemeenten voor filtering
FRYSLAN_GEMEENTEN = [
    'Leeuwarden', 'Súdwest-Fryslân', 'Smallingerland', 'Heerenveen',
    'Noardeast-Fryslân', 'Weststellingwerf', 'Opsterland', 'Dantumadiel',
    'Achtkarspelen', 'Tytsjerksteradiel', 'De Fryske Marren', 'Waadhoeke',
    'Harlingen', 'Vlieland', 'Terschelling', 'Ameland', 'Schiermonnikoog',
    'Ooststellingwerf'
]

# VMBO profiel mapping
VMBO_PROFIEL_MAPPING = {
    'zorg en welzijn': 'Zorg & Welzijn',
    'z&w': 'Zorg & Welzijn',
    'economie': 'Economie',
    'techniek': 'Techniek',
    'landbouw': 'Groen',
    'groen': 'Groen',
    'pie': 'PIE',
    'produceren, installeren en energie': 'PIE',
    'bwi': 'BWI',
    'bouwen, wonen en interieur': 'BWI',
    'mobiliteit en transport': 'Mobiliteit',
    'm&t': 'Mobiliteit',
    'dienstverlening en producten': 'D&P',
    'd&p': 'D&P',
    'media, vormgeving en ict': 'Media & ICT',
    'horeca, bakkerij en recreatie': 'Horeca',
    'hbr': 'Horeca'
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
        # Schooljaar
        'schooljaar': 'schooljaar',
        'jaar': 'schooljaar',
        
        # VMBO velden
        'vmbo brin': 'vmbo_vestiging_brin',
        'vmbo vestiging': 'vmbo_vestiging_naam',
        'vmbo school': 'vmbo_vestiging_naam',
        'vmbo profiel': 'vmbo_profiel',
        'profiel': 'vmbo_profiel',
        'vmbo leerweg': 'vmbo_leerweg',
        'leerweg vo': 'vmbo_leerweg',
        
        # MBO velden
        'mbo brin': 'mbo_instelling_brin',
        'mbo instelling': 'mbo_instelling_naam',
        'mbo school': 'mbo_instelling_naam',
        'mbo sector': 'mbo_sectorkamer',
        'sectorkamer': 'mbo_sectorkamer',
        'domein': 'mbo_sectorkamer',
        'mbo niveau': 'mbo_niveau',
        'niveau': 'mbo_niveau',
        'mbo leerweg': 'mbo_leerweg',
        'leerweg mbo': 'mbo_leerweg',
        'bol/bbl': 'mbo_leerweg',
        
        # MBO uitstroom (nieuw voor 4-koloms Sankey)
        'mbo uitstroom': 'mbo_uitstroom',
        'uitstroom': 'mbo_uitstroom',
        'diploma/uitval': 'mbo_uitstroom',

        # Bestemming (nieuw voor 4-koloms Sankey)
        'bestemming': 'bestemming',
        'eindbestemming': 'bestemming',
        'vervolg': 'bestemming',
        'hbo/arbeidsmarkt': 'bestemming',

        # Stroomgegevens
        'aantal': 'aantal_leerlingen',
        'aantal leerlingen': 'aantal_leerlingen',
        'leerlingen': 'aantal_leerlingen',
        'verwantschap': 'verwantschap',
        'verwant': 'verwantschap',
        'type': 'stroom_type',
        'stroom': 'stroom_type',
        'doorstroom': 'stroom_type',

        # Locatie
        'regio': 'regio_code',
        'arbeidsmarktregio': 'regio_code',
        'gemeente': 'gemeente'
    }
    
    df.columns = df.columns.str.lower().str.strip()
    df = df.rename(columns=kolom_mapping)
    return df


def standardiseer_vmbo_profiel(profiel):
    """Standaardiseer VMBO profiel namen."""
    if pd.isna(profiel):
        return None
    profiel_lower = str(profiel).lower().strip()
    return VMBO_PROFIEL_MAPPING.get(profiel_lower, profiel.title())


def filter_fryslan(df, gemeente_kolom='gemeente', regio_kolom='regio_code'):
    """Filter data voor alleen Fryslân."""
    mask = pd.Series([False] * len(df))
    
    # Filter op gemeente
    if gemeente_kolom in df.columns:
        mask |= df[gemeente_kolom].isin(FRYSLAN_GEMEENTEN)
    
    # Filter op regio code
    if regio_kolom in df.columns:
        mask |= df[regio_kolom].str.contains('FR', case=False, na=False)
        mask |= df[regio_kolom].str.contains('Frys', case=False, na=False)
    
    return df[mask]


def importeer_doorstroom(bestandspad, filter_regio=None, schooljaar=None):
    """
    Importeer doorstroom data uit CSV/Excel bestand.
    
    Parameters:
        bestandspad: Pad naar het databestand
        filter_regio: 'FR' voor Fryslân filtering, None voor alles
        schooljaar: Optioneel schooljaar filter (bijv. '2023-2024')
    """
    print(f"\n📊 Doorstroom data importeren uit: {bestandspad}")
    
    if not os.path.exists(bestandspad):
        print(f"❌ Fout: Bestand niet gevonden: {bestandspad}")
        return
    
    # Lees bestand
    if bestandspad.endswith('.xlsx') or bestandspad.endswith('.xls'):
        df = pd.read_excel(bestandspad)
    else:
        try:
            df = pd.read_csv(bestandspad, sep=';', encoding='utf-8')
        except:
            df = pd.read_csv(bestandspad, sep=',', encoding='utf-8')
    
    print(f"   Gevonden: {len(df)} rijen")
    
    # Standaardiseer kolomnamen
    df = standaardiseer_kolomnamen(df)
    print(f"   Kolommen: {list(df.columns)}")
    
    # Filter op regio indien gewenst
    if filter_regio and filter_regio.upper() == 'FR':
        df_gefilterd = filter_fryslan(df)
        if len(df_gefilterd) > 0:
            df = df_gefilterd
            print(f"   Na Fryslân filter: {len(df)} rijen")
        else:
            print("   ⚠️  Geen Fryslân data gevonden, alle data behouden")
    
    # Filter op schooljaar indien gewenst
    if schooljaar and 'schooljaar' in df.columns:
        df = df[df['schooljaar'] == schooljaar]
        print(f"   Na schooljaar filter: {len(df)} rijen")
    
    # Standaardiseer VMBO profielen
    if 'vmbo_profiel' in df.columns:
        df['vmbo_profiel'] = df['vmbo_profiel'].apply(standardiseer_vmbo_profiel)
    
    # Voeg regio toe indien niet aanwezig
    if 'regio_code' not in df.columns:
        df['regio_code'] = 'FR' if filter_regio == 'FR' else 'NL'
    
    # Selecteer kolommen (inclusief nieuwe velden voor 4-koloms Sankey)
    kolommen = [
        'schooljaar', 'vmbo_vestiging_brin', 'vmbo_vestiging_naam',
        'vmbo_profiel', 'vmbo_leerweg', 'mbo_instelling_brin',
        'mbo_instelling_naam', 'mbo_sectorkamer', 'mbo_niveau',
        'mbo_leerweg', 'mbo_uitstroom', 'bestemming',
        'aantal_leerlingen', 'verwantschap',
        'stroom_type', 'regio_code', 'gemeente'
    ]
    
    beschikbare_kolommen = [k for k in kolommen if k in df.columns]
    df_export = df[beschikbare_kolommen].copy()
    
    # Database connectie
    engine = get_database_engine()
    
    try:
        df_export.to_sql('duo_doorstroom', engine, if_exists='append', index=False)
        print(f"✅ Succes: {len(df_export)} rijen geïmporteerd naar duo_doorstroom")
    except Exception as e:
        print(f"❌ Fout bij importeren: {e}")
    
    # Samenvatting
    print("\n📈 Samenvatting:")
    if 'vmbo_profiel' in df_export.columns:
        print(f"   VMBO profielen: {df_export['vmbo_profiel'].nunique()}")
    if 'mbo_sectorkamer' in df_export.columns:
        print(f"   MBO sectorkamers: {df_export['mbo_sectorkamer'].nunique()}")
    if 'schooljaar' in df_export.columns:
        print(f"   Schooljaren: {df_export['schooljaar'].unique().tolist()}")
    print(f"   Totaal leerlingen: {df_export['aantal_leerlingen'].sum() if 'aantal_leerlingen' in df_export.columns else 'n.v.t.'}")
    
    return df_export


def main():
    parser = argparse.ArgumentParser(
        description='Importeer DUO doorstroom data naar database'
    )
    parser.add_argument(
        '--bestand', '-b',
        type=str,
        required=True,
        help='Pad naar het CSV/Excel bestand'
    )
    parser.add_argument(
        '--regio', '-r',
        type=str,
        default=None,
        help='Regio filter (bijv. FR voor Fryslân)'
    )
    parser.add_argument(
        '--schooljaar', '-s',
        type=str,
        default=None,
        help='Schooljaar filter (bijv. 2023-2024)'
    )
    
    args = parser.parse_args()
    importeer_doorstroom(args.bestand, args.regio, args.schooljaar)


if __name__ == '__main__':
    main()
