"""
ArbeidsmarktInZicht Fryslân - Dashboard
=======================================
Interactief dashboard met drie visualisaties:
1. Baankans per MBO-kwalificatie (staafdiagram)
2. Onderwijsdoorstromen (Sankey diagram)
3. Arbeidsmarktprognoses (Fan chart)

Gebruik:
    python dashboard.py

Open daarna: http://localhost:8050 in je browser
"""

from dash import Dash, html, dcc, callback, Output, Input
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from sqlalchemy import create_engine
from pathlib import Path
import os

# ============================================
# CONFIGURATIE
# ============================================

DB_CONFIG = {
    'type': 'sqlite',
    'sqlite_path': 'arbeidsmarkt_fryslan.db'
}

# Kleuren voor stoplicht-systeem
BAANKANS_KLEUREN = {
    'Goed': '#2E7D32',          # Donkergroen
    'Ruim voldoende': '#4CAF50', # Groen
    'Voldoende': '#FFC107',      # Oranje/geel
    'Matig': '#FF9800',          # Oranje
    'Slecht': '#F44336'          # Rood
}

# Sankey kleuren
SANKEY_KLEUREN = [
    '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
    '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf'
]


def get_database_engine():
    """Maak database connectie."""
    db_path = Path(__file__).parent.parent / 'data' / DB_CONFIG['sqlite_path']
    return create_engine(f"sqlite:///{db_path}")


def laad_baankans_data():
    """Laad baankans data uit database of maak demo data."""
    try:
        engine = get_database_engine()
        df = pd.read_sql('SELECT * FROM sbb_baankans', engine)
        if len(df) > 0:
            return df
    except Exception as e:
        print(f"Database niet beschikbaar: {e}")
    
    # Demo data als database leeg is
    return pd.DataFrame({
        'kwalificatie_naam': [
            'Verpleegkundige', 'Verzorgende-IG', 'Elektromonteur',
            'Installatiemonteur', 'Administratief medewerker',
            'Software developer', 'Kok', 'Logistiek medewerker',
            'Medewerker marketing', 'Laborant'
        ],
        'sectorkamer': [
            'Zorg & Welzijn', 'Zorg & Welzijn', 'Techniek',
            'Techniek', 'Economie', 'ICT', 'Horeca',
            'Transport', 'Economie', 'Techniek'
        ],
        'niveau': [4, 3, 3, 3, 3, 4, 3, 2, 4, 4],
        'baankans_categorie': [
            'Goed', 'Goed', 'Goed', 'Ruim voldoende', 'Matig',
            'Goed', 'Voldoende', 'Ruim voldoende', 'Matig', 'Voldoende'
        ],
        'gediplomeerden': [1200, 2500, 800, 600, 1500, 400, 900, 700, 500, 300],
        'peiljaar': [2024] * 10
    })


def laad_doorstroom_data():
    """Laad doorstroom data uit database of maak demo data."""
    try:
        engine = get_database_engine()
        df = pd.read_sql('SELECT * FROM duo_doorstroom', engine)
        if len(df) > 0:
            return df
    except:
        pass

    # Uitgebreide demo data voor 4-koloms Sankey diagram:
    # VMBO-profiel → MBO-instroom → MBO-uitstroom → Bestemming
    return pd.DataFrame({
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


def laad_prognose_data():
    """Laad prognose data uit database of maak demo data."""
    try:
        engine = get_database_engine()
        df = pd.read_sql('SELECT * FROM roa_prognoses', engine)
        if len(df) > 0:
            return df
    except:
        pass

    # Uitgebreide demo data voor fan chart met 50% en 90% intervallen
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

    data = []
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

                    data.append({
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

    return pd.DataFrame(data)


# ============================================
# VISUALISATIE FUNCTIES
# ============================================

def maak_baankans_grafiek(df, sectorkamer_filter=None, niveau_filter=None,
                          leerweg_filter=None, regio_filter=None):
    """Maak horizontaal staafdiagram met stoplicht-kleuren."""
    df_filtered = df.copy()

    if sectorkamer_filter and sectorkamer_filter != 'Alle':
        df_filtered = df_filtered[df_filtered['sectorkamer'] == sectorkamer_filter]

    if niveau_filter and niveau_filter != 'Alle':
        df_filtered = df_filtered[df_filtered['niveau'] == int(niveau_filter)]

    if leerweg_filter and leerweg_filter != 'Alle':
        df_filtered = df_filtered[df_filtered['leerweg'] == leerweg_filter]

    if regio_filter and regio_filter != 'Alle':
        df_filtered = df_filtered[df_filtered['regio'] == regio_filter]
    
    # Sorteer op baankans categorie
    categorie_volgorde = ['Goed', 'Ruim voldoende', 'Voldoende', 'Matig', 'Slecht']
    df_filtered['sort_order'] = df_filtered['baankans_categorie'].map(
        {cat: i for i, cat in enumerate(categorie_volgorde)}
    )
    df_filtered = df_filtered.sort_values('sort_order')
    
    fig = go.Figure()
    
    # Voeg staven toe per categorie (voor legenda)
    for categorie in categorie_volgorde:
        df_cat = df_filtered[df_filtered['baankans_categorie'] == categorie]
        if len(df_cat) > 0:
            fig.add_trace(go.Bar(
                y=df_cat['kwalificatie_naam'],
                x=df_cat['gediplomeerden'],
                name=categorie,
                orientation='h',
                marker_color=BAANKANS_KLEUREN.get(categorie, '#999999'),
                hovertemplate='<b>%{y}</b><br>' +
                              'Gediplomeerden: %{x:,}<br>' +
                              f'Baankans: {categorie}<extra></extra>'
            ))
    
    fig.update_layout(
        title='Baankans per MBO-kwalificatie',
        xaxis_title='Aantal gediplomeerden',
        yaxis_title='',
        barmode='stack',
        height=max(400, len(df_filtered) * 30),
        showlegend=True,
        legend_title='Baankans',
        yaxis={'categoryorder': 'total ascending'}
    )
    
    return fig


def maak_sankey_diagram(df, schooljaar_filter=None):
    """Maak uitgebreid Sankey diagram voor onderwijsdoorstromen.

    Toont 4 kolommen:
    1. VMBO-profiel
    2. MBO-instroom (sectorkamer)
    3. MBO-uitstroom (diploma/uitval)
    4. Bestemming (HBO/arbeidsmarkt/uitval)
    """
    df_filtered = df.copy()

    if schooljaar_filter and schooljaar_filter != 'Alle':
        df_filtered = df_filtered[df_filtered['schooljaar'] == schooljaar_filter]

    # Check of uitgebreide data beschikbaar is
    heeft_uitgebreide_data = 'mbo_uitstroom' in df_filtered.columns and 'bestemming' in df_filtered.columns

    if heeft_uitgebreide_data:
        # 4-koloms Sankey: VMBO → MBO-instroom → MBO-uitstroom → Bestemming
        # Maak unieke labels per kolom met prefix voor onderscheid
        vmbo_profielen = ['VMBO: ' + p for p in df_filtered['vmbo_profiel'].unique()]
        mbo_sectorkamers = ['MBO: ' + s for s in df_filtered['mbo_sectorkamer'].unique()]
        mbo_uitstroom = ['Uitstroom: ' + u for u in df_filtered['mbo_uitstroom'].unique()]
        bestemmingen = ['Bestemming: ' + b for b in df_filtered['bestemming'].unique()]

        alle_labels = vmbo_profielen + mbo_sectorkamers + mbo_uitstroom + bestemmingen

        # Indexen voor elke kolom
        vmbo_offset = 0
        mbo_offset = len(vmbo_profielen)
        uitstroom_offset = mbo_offset + len(mbo_sectorkamers)
        bestemming_offset = uitstroom_offset + len(mbo_uitstroom)

        # Aggregeer data voor elke link
        # Link 1: VMBO → MBO-instroom
        df_link1 = df_filtered.groupby(['vmbo_profiel', 'mbo_sectorkamer'])['aantal_leerlingen'].sum().reset_index()
        # Link 2: MBO-instroom → MBO-uitstroom
        df_link2 = df_filtered.groupby(['mbo_sectorkamer', 'mbo_uitstroom'])['aantal_leerlingen'].sum().reset_index()
        # Link 3: MBO-uitstroom → Bestemming
        df_link3 = df_filtered.groupby(['mbo_uitstroom', 'bestemming'])['aantal_leerlingen'].sum().reset_index()

        sources = []
        targets = []
        values = []
        link_colors = []

        # Kleuren per stroom type
        kleur_doorstroom = 'rgba(46, 125, 50, 0.4)'   # Groen voor diploma
        kleur_uitval = 'rgba(244, 67, 54, 0.4)'       # Rood voor uitval
        kleur_neutraal = 'rgba(100, 100, 100, 0.3)'  # Grijs

        # Link 1: VMBO → MBO
        for _, row in df_link1.iterrows():
            vmbo_idx = vmbo_offset + vmbo_profielen.index('VMBO: ' + row['vmbo_profiel'])
            mbo_idx = mbo_offset + mbo_sectorkamers.index('MBO: ' + row['mbo_sectorkamer'])
            sources.append(vmbo_idx)
            targets.append(mbo_idx)
            values.append(row['aantal_leerlingen'])
            link_colors.append(kleur_neutraal)

        # Link 2: MBO → Uitstroom
        for _, row in df_link2.iterrows():
            mbo_idx = mbo_offset + mbo_sectorkamers.index('MBO: ' + row['mbo_sectorkamer'])
            uitstroom_idx = uitstroom_offset + mbo_uitstroom.index('Uitstroom: ' + row['mbo_uitstroom'])
            sources.append(mbo_idx)
            targets.append(uitstroom_idx)
            values.append(row['aantal_leerlingen'])
            if 'Uitval' in row['mbo_uitstroom']:
                link_colors.append(kleur_uitval)
            else:
                link_colors.append(kleur_doorstroom)

        # Link 3: Uitstroom → Bestemming
        for _, row in df_link3.iterrows():
            uitstroom_idx = uitstroom_offset + mbo_uitstroom.index('Uitstroom: ' + row['mbo_uitstroom'])
            bestemming_idx = bestemming_offset + bestemmingen.index('Bestemming: ' + row['bestemming'])
            sources.append(uitstroom_idx)
            targets.append(bestemming_idx)
            values.append(row['aantal_leerlingen'])
            if 'Uitval' in row['bestemming']:
                link_colors.append(kleur_uitval)
            elif 'HBO' in row['bestemming']:
                link_colors.append('rgba(33, 150, 243, 0.4)')  # Blauw voor HBO
            else:
                link_colors.append('rgba(255, 193, 7, 0.4)')   # Oranje voor arbeidsmarkt

        # Kleuren voor nodes
        node_colors = (
            ['#1565C0'] * len(vmbo_profielen) +      # Blauw voor VMBO
            ['#7B1FA2'] * len(mbo_sectorkamers) +    # Paars voor MBO-instroom
            ['#2E7D32' if 'Diploma' in u else '#F44336' for u in mbo_uitstroom] +  # Groen/rood
            ['#2196F3' if 'HBO' in b else '#FF9800' if 'Arbeidsmarkt' in b else '#F44336' for b in bestemmingen]
        )

        title = 'Onderwijsdoorstromen: VMBO → MBO-instroom → MBO-uitstroom → Bestemming'

    else:
        # Fallback: 2-koloms Sankey (oude functionaliteit)
        bronnen = df_filtered['vmbo_profiel'].unique().tolist()
        doelen = df_filtered['mbo_sectorkamer'].unique().tolist()

        alle_labels = ['VMBO: ' + b for b in bronnen] + ['MBO: ' + d for d in doelen]

        sources = []
        targets = []
        values = []

        df_agg = df_filtered.groupby(['vmbo_profiel', 'mbo_sectorkamer'])['aantal_leerlingen'].sum().reset_index()
        for _, row in df_agg.iterrows():
            sources.append(bronnen.index(row['vmbo_profiel']))
            targets.append(len(bronnen) + doelen.index(row['mbo_sectorkamer']))
            values.append(row['aantal_leerlingen'])

        link_colors = ['rgba(100, 100, 100, 0.3)'] * len(sources)
        node_colors = (
            [SANKEY_KLEUREN[i % len(SANKEY_KLEUREN)] for i in range(len(bronnen))] +
            [SANKEY_KLEUREN[i % len(SANKEY_KLEUREN)] for i in range(len(doelen))]
        )
        title = 'Onderwijsdoorstromen: VMBO → MBO'

    fig = go.Figure(go.Sankey(
        node=dict(
            pad=20,
            thickness=20,
            line=dict(color='black', width=0.5),
            label=alle_labels,
            color=node_colors
        ),
        link=dict(
            source=sources,
            target=targets,
            value=values,
            color=link_colors
        )
    ))

    fig.update_layout(
        title=title,
        font_size=11,
        height=600
    )

    return fig


def maak_fan_chart(df, beroep_filter=None, niveau_filter=None, regio_filter=None, indicator='werkgelegenheid'):
    """Maak fan chart met 50% en 90% onzekerheidsbanden.

    Parameters:
    - beroep_filter: Filter op beroepsklasse
    - niveau_filter: Filter op opleidingsniveau (MBO/HBO/WO)
    - regio_filter: Filter op regio (Fryslân/Landelijk)
    - indicator: Te tonen indicator (werkgelegenheid/ita/itkp/uitbreidingsvraag/vervangingsvraag)
    """
    df_filtered = df.copy()

    # Pas filters toe
    if beroep_filter and beroep_filter != 'Alle':
        df_filtered = df_filtered[df_filtered['beroepsklasse'] == beroep_filter]
    else:
        # Neem eerste beroep als default
        if len(df_filtered) > 0:
            df_filtered = df_filtered[df_filtered['beroepsklasse'] == df_filtered['beroepsklasse'].iloc[0]]

    if niveau_filter and niveau_filter != 'Alle' and 'opleidingsniveau' in df_filtered.columns:
        df_filtered = df_filtered[df_filtered['opleidingsniveau'] == niveau_filter]
    elif 'opleidingsniveau' in df_filtered.columns:
        # Default naar MBO
        df_filtered = df_filtered[df_filtered['opleidingsniveau'] == 'MBO']

    if regio_filter and regio_filter != 'Alle' and 'regio' in df_filtered.columns:
        df_filtered = df_filtered[df_filtered['regio'] == regio_filter]
    elif 'regio' in df_filtered.columns:
        # Default naar Fryslân
        df_filtered = df_filtered[df_filtered['regio'] == 'Fryslân']

    # Sorteer op jaar
    df_filtered = df_filtered.sort_values('jaar')

    fig = go.Figure()

    if len(df_filtered) == 0:
        fig.add_annotation(text="Geen data beschikbaar voor deze selectie",
                          xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
        fig.update_layout(title='Arbeidsmarktprognose', height=450)
        return fig

    # Bepaal welke kolommen te gebruiken op basis van indicator
    if indicator == 'werkgelegenheid':
        y_col = 'werkgelegenheid'
        y_min_90 = 'werkgelegenheid_min'
        y_max_90 = 'werkgelegenheid_max'
        y_min_50 = 'werkgelegenheid_p25' if 'werkgelegenheid_p25' in df_filtered.columns else None
        y_max_50 = 'werkgelegenheid_p75' if 'werkgelegenheid_p75' in df_filtered.columns else None
        y_titel = 'Werkgelegenheid (personen)'
        hover_format = ':,.0f'
    elif indicator in ['ita', 'itkp']:
        y_col = indicator
        y_min_90 = None
        y_max_90 = None
        y_min_50 = None
        y_max_50 = None
        y_titel = 'ITA' if indicator == 'ita' else 'ITKP'
        hover_format = ':.2f'
    else:  # uitbreidingsvraag, vervangingsvraag, instroom
        y_col = indicator
        y_min_90 = None
        y_max_90 = None
        y_min_50 = None
        y_max_50 = None
        y_titel = indicator.replace('vraag', 'vraag (%)').replace('instroom', 'Instroom (%)')
        hover_format = ':.1f'

    # Check of de kolom bestaat
    if y_col not in df_filtered.columns:
        fig.add_annotation(text=f"Indicator '{indicator}' niet beschikbaar in data",
                          xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
        fig.update_layout(title='Arbeidsmarktprognose', height=450)
        return fig

    # 90% onzekerheidsband (lichte kleur)
    if y_min_90 and y_max_90 and y_min_90 in df_filtered.columns:
        fig.add_trace(go.Scatter(
            x=list(df_filtered['jaar']) + list(df_filtered['jaar'][::-1]),
            y=list(df_filtered[y_max_90]) + list(df_filtered[y_min_90][::-1]),
            fill='toself',
            fillcolor='rgba(31, 119, 180, 0.15)',
            line=dict(color='rgba(255,255,255,0)'),
            name='90% betrouwbaarheidsinterval',
            hoverinfo='skip'
        ))

    # 50% onzekerheidsband (donkerdere kleur)
    if y_min_50 and y_max_50 and y_min_50 in df_filtered.columns:
        fig.add_trace(go.Scatter(
            x=list(df_filtered['jaar']) + list(df_filtered['jaar'][::-1]),
            y=list(df_filtered[y_max_50]) + list(df_filtered[y_min_50][::-1]),
            fill='toself',
            fillcolor='rgba(31, 119, 180, 0.35)',
            line=dict(color='rgba(255,255,255,0)'),
            name='50% betrouwbaarheidsinterval',
            hoverinfo='skip'
        ))

    # Centrale lijn (basisprognose)
    fig.add_trace(go.Scatter(
        x=df_filtered['jaar'],
        y=df_filtered[y_col],
        mode='lines+markers',
        name='Basisprognose',
        line=dict(color='rgb(31, 119, 180)', width=3),
        marker=dict(size=8),
        hovertemplate=f'<b>%{{x}}</b><br>{y_titel}: %{{y{hover_format}}}<extra></extra>'
    ))

    # Voeg referentielijnen toe voor ITA/ITKP
    if indicator == 'ita':
        fig.add_hline(y=1.0, line_dash="dash", line_color="gray",
                     annotation_text="ITA=1.0 (evenwicht)")
    elif indicator == 'itkp':
        fig.add_hline(y=1.0, line_dash="dash", line_color="gray",
                     annotation_text="ITKP=1.0 (evenwicht)")

    beroep_naam = df_filtered['beroepsklasse'].iloc[0] if len(df_filtered) > 0 else 'Onbekend'
    niveau_naam = df_filtered['opleidingsniveau'].iloc[0] if 'opleidingsniveau' in df_filtered.columns and len(df_filtered) > 0 else ''
    regio_naam = df_filtered['regio'].iloc[0] if 'regio' in df_filtered.columns and len(df_filtered) > 0 else ''

    titel_onderdelen = [f'Arbeidsmarktprognose: {beroep_naam}']
    if niveau_naam:
        titel_onderdelen.append(f'({niveau_naam})')
    if regio_naam:
        titel_onderdelen.append(f'- {regio_naam}')

    fig.update_layout(
        title=' '.join(titel_onderdelen),
        xaxis_title='Jaar',
        yaxis_title=y_titel,
        hovermode='x unified',
        height=500,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )

    return fig


# ============================================
# DASHBOARD APP
# ============================================

# Laad data
df_baankans = laad_baankans_data()
df_doorstroom = laad_doorstroom_data()
df_prognoses = laad_prognose_data()

# Maak dropdown opties
sectorkamers = ['Alle'] + sorted(df_baankans['sectorkamer'].dropna().unique().tolist())
niveaus = ['Alle'] + ['1', '2', '3', '4']
leerwegen = ['Alle', 'BOL', 'BBL']
regios_baankans = ['Alle'] + sorted(df_baankans['regio'].dropna().unique().tolist()) if 'regio' in df_baankans.columns else ['Alle', 'Fryslân', 'Landelijk']
beroepen = ['Alle'] + sorted(df_prognoses['beroepsklasse'].dropna().unique().tolist())
opleidingsniveaus = ['Alle', 'MBO', 'HBO', 'WO']
regios_prognose = ['Alle'] + sorted(df_prognoses['regio'].dropna().unique().tolist()) if 'regio' in df_prognoses.columns else ['Alle', 'Fryslân', 'Landelijk']

# Initialiseer app
app = Dash(__name__)

app.layout = html.Div([
    html.H1('ArbeidsmarktInZicht Fryslân', 
            style={'textAlign': 'center', 'color': '#1565C0', 'marginBottom': '30px'}),
    
    html.P('Dashboard met arbeidsmarkt- en onderwijsdata voor de regio Fryslân',
           style={'textAlign': 'center', 'marginBottom': '40px'}),
    
    # Visualisatie 1: Baankans
    html.Div([
        html.H2('1. Baankans per MBO-kwalificatie', style={'color': '#333'}),
        html.Div([
            html.Div([
                html.Label('Sectorkamer:'),
                dcc.Dropdown(
                    id='sectorkamer-dropdown',
                    options=[{'label': s, 'value': s} for s in sectorkamers],
                    value='Alle',
                    style={'width': '200px'}
                ),
            ], style={'marginRight': '20px'}),
            html.Div([
                html.Label('MBO-niveau:'),
                dcc.Dropdown(
                    id='niveau-dropdown',
                    options=[{'label': n, 'value': n} for n in niveaus],
                    value='Alle',
                    style={'width': '100px'}
                ),
            ], style={'marginRight': '20px'}),
            html.Div([
                html.Label('Leerweg:'),
                dcc.Dropdown(
                    id='leerweg-dropdown',
                    options=[{'label': l, 'value': l} for l in leerwegen],
                    value='Alle',
                    style={'width': '100px'}
                ),
            ], style={'marginRight': '20px'}),
            html.Div([
                html.Label('Regio:'),
                dcc.Dropdown(
                    id='regio-baankans-dropdown',
                    options=[{'label': r, 'value': r} for r in regios_baankans],
                    value='Alle',
                    style={'width': '150px'}
                ),
            ]),
        ], style={'display': 'flex', 'alignItems': 'flex-end', 'marginBottom': '20px', 'flexWrap': 'wrap', 'gap': '10px'}),
        dcc.Graph(id='baankans-grafiek')
    ], style={'marginBottom': '50px', 'padding': '20px', 'backgroundColor': '#f9f9f9', 'borderRadius': '10px'}),
    
    # Visualisatie 2: Sankey
    html.Div([
        html.H2('2. Onderwijsdoorstromen (VMBO → MBO → Bestemming)', style={'color': '#333'}),
        html.P('Dit diagram toont de complete leerlingenstromen: van VMBO-profiel via MBO-opleiding naar eindbestemming (HBO of arbeidsmarkt).'),
        html.Div([
            html.Div([
                html.Label('Schooljaar:'),
                dcc.Dropdown(
                    id='schooljaar-dropdown',
                    options=[{'label': s, 'value': s} for s in ['Alle'] + sorted(df_doorstroom['schooljaar'].dropna().unique().tolist()) if 'schooljaar' in df_doorstroom.columns] or [{'label': 'Alle', 'value': 'Alle'}],
                    value='Alle',
                    style={'width': '150px'}
                ),
            ]),
        ], style={'display': 'flex', 'alignItems': 'flex-end', 'marginBottom': '20px'}),
        dcc.Graph(id='sankey-grafiek'),
        html.Div([
            html.Span('Legenda: ', style={'fontWeight': 'bold'}),
            html.Span('■ ', style={'color': '#2E7D32'}), 'Diploma  ',
            html.Span('■ ', style={'color': '#F44336'}), 'Uitval  ',
            html.Span('■ ', style={'color': '#2196F3'}), 'HBO  ',
            html.Span('■ ', style={'color': '#FF9800'}), 'Arbeidsmarkt'
        ], style={'marginTop': '10px', 'fontSize': '12px'})
    ], style={'marginBottom': '50px', 'padding': '20px', 'backgroundColor': '#f9f9f9', 'borderRadius': '10px'}),
    
    # Visualisatie 3: Fan Chart
    html.Div([
        html.H2('3. Arbeidsmarktprognoses tot 2030', style={'color': '#333'}),
        html.P('Fan chart met 50% (donker) en 90% (licht) betrouwbaarheidsintervallen. De onzekerheid neemt toe naarmate de prognose verder in de toekomst ligt.'),
        html.Div([
            html.Div([
                html.Label('Beroepsklasse:'),
                dcc.Dropdown(
                    id='beroep-dropdown',
                    options=[{'label': b, 'value': b} for b in beroepen],
                    value=beroepen[1] if len(beroepen) > 1 else 'Alle',
                    style={'width': '200px'}
                ),
            ], style={'marginRight': '20px'}),
            html.Div([
                html.Label('Opleidingsniveau:'),
                dcc.Dropdown(
                    id='opleidingsniveau-dropdown',
                    options=[{'label': n, 'value': n} for n in opleidingsniveaus],
                    value='MBO',
                    style={'width': '120px'}
                ),
            ], style={'marginRight': '20px'}),
            html.Div([
                html.Label('Regio:'),
                dcc.Dropdown(
                    id='regio-prognose-dropdown',
                    options=[{'label': r, 'value': r} for r in regios_prognose],
                    value='Fryslân',
                    style={'width': '150px'}
                ),
            ], style={'marginRight': '20px'}),
            html.Div([
                html.Label('Indicator:'),
                dcc.Dropdown(
                    id='indicator-dropdown',
                    options=[
                        {'label': 'Werkgelegenheid', 'value': 'werkgelegenheid'},
                        {'label': 'ITA (arbeidsmarktperspectief)', 'value': 'ita'},
                        {'label': 'ITKP (knelpunten personeel)', 'value': 'itkp'},
                        {'label': 'Uitbreidingsvraag (%)', 'value': 'uitbreidingsvraag'},
                        {'label': 'Vervangingsvraag (%)', 'value': 'vervangingsvraag'},
                    ],
                    value='werkgelegenheid',
                    style={'width': '220px'}
                ),
            ]),
        ], style={'display': 'flex', 'alignItems': 'flex-end', 'marginBottom': '20px', 'flexWrap': 'wrap', 'gap': '10px'}),
        dcc.Graph(id='prognose-grafiek'),
        html.Div([
            html.P([
                html.Strong('Toelichting indicatoren: '),
                'ITA < 1.0 = goed arbeidsmarktperspectief (tekort aan personeel), ',
                'ITKP < 1.0 = grote knelpunten voor werkgevers bij werving.'
            ], style={'fontSize': '12px', 'color': '#666'})
        ])
    ], style={'marginBottom': '50px', 'padding': '20px', 'backgroundColor': '#f9f9f9', 'borderRadius': '10px'}),
    
    # Footer
    html.Div([
        html.Hr(),
        html.P([
            'Databronnen: ',
            html.A('SBB', href='https://www.s-bb.nl', target='_blank'), ' | ',
            html.A('DUO', href='https://duo.nl/open_onderwijsdata/', target='_blank'), ' | ',
            html.A('ROA', href='https://dataverse.nl', target='_blank')
        ], style={'textAlign': 'center', 'color': '#666'})
    ])
], style={'maxWidth': '1200px', 'margin': '0 auto', 'padding': '20px'})


# Callbacks voor interactiviteit
@callback(
    Output('baankans-grafiek', 'figure'),
    Input('sectorkamer-dropdown', 'value'),
    Input('niveau-dropdown', 'value'),
    Input('leerweg-dropdown', 'value'),
    Input('regio-baankans-dropdown', 'value')
)
def update_baankans(sectorkamer, niveau, leerweg, regio):
    return maak_baankans_grafiek(df_baankans, sectorkamer, niveau, leerweg, regio)


@callback(
    Output('sankey-grafiek', 'figure'),
    Input('schooljaar-dropdown', 'value')
)
def update_sankey(schooljaar):
    return maak_sankey_diagram(df_doorstroom, schooljaar)


@callback(
    Output('prognose-grafiek', 'figure'),
    Input('beroep-dropdown', 'value'),
    Input('opleidingsniveau-dropdown', 'value'),
    Input('regio-prognose-dropdown', 'value'),
    Input('indicator-dropdown', 'value')
)
def update_prognose(beroep, niveau, regio, indicator):
    return maak_fan_chart(df_prognoses, beroep, niveau, regio, indicator)


if __name__ == '__main__':
    print("\n" + "="*50)
    print("ArbeidsmarktInZicht Fryslân Dashboard")
    print("="*50)
    print("\nOpen je browser en ga naar: http://localhost:8050")
    print("Druk Ctrl+C om te stoppen\n")
    app.run(debug=True, host='0.0.0.0', port=8050)
