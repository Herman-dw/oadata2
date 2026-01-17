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
    
    # Demo data voor Sankey
    return pd.DataFrame({
        'vmbo_profiel': [
            'Zorg & Welzijn', 'Zorg & Welzijn', 'Zorg & Welzijn',
            'Techniek', 'Techniek', 'Techniek',
            'Economie', 'Economie',
            'Groen', 'Groen'
        ],
        'mbo_sectorkamer': [
            'Zorg & Welzijn', 'Economie', 'Horeca',
            'Techniek', 'ICT', 'Economie',
            'Economie', 'Handel',
            'Groen', 'Horeca'
        ],
        'aantal_leerlingen': [850, 120, 80, 620, 180, 100, 540, 260, 320, 80]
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
    
    # Demo data voor fan chart
    jaren = list(range(2024, 2031))
    beroepen = ['Zorgpersoneel', 'ICT-specialisten', 'Technici']
    
    data = []
    for beroep in beroepen:
        basis = 100000 if beroep == 'Zorgpersoneel' else 50000 if beroep == 'ICT-specialisten' else 75000
        groei = 1.03 if beroep == 'Zorgpersoneel' else 1.05 if beroep == 'ICT-specialisten' else 1.01
        
        for i, jaar in enumerate(jaren):
            waarde = basis * (groei ** i)
            onzekerheid = 0.05 + (0.02 * i)  # Groeiende onzekerheid
            data.append({
                'beroepsklasse': beroep,
                'jaar': jaar,
                'werkgelegenheid': int(waarde),
                'werkgelegenheid_min': int(waarde * (1 - onzekerheid)),
                'werkgelegenheid_max': int(waarde * (1 + onzekerheid))
            })
    
    return pd.DataFrame(data)


# ============================================
# VISUALISATIE FUNCTIES
# ============================================

def maak_baankans_grafiek(df, sectorkamer_filter=None, niveau_filter=None):
    """Maak horizontaal staafdiagram met stoplicht-kleuren."""
    df_filtered = df.copy()
    
    if sectorkamer_filter and sectorkamer_filter != 'Alle':
        df_filtered = df_filtered[df_filtered['sectorkamer'] == sectorkamer_filter]
    
    if niveau_filter and niveau_filter != 'Alle':
        df_filtered = df_filtered[df_filtered['niveau'] == int(niveau_filter)]
    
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


def maak_sankey_diagram(df):
    """Maak Sankey diagram voor onderwijsdoorstromen."""
    # Bereid data voor
    bronnen = df['vmbo_profiel'].unique().tolist()
    doelen = df['mbo_sectorkamer'].unique().tolist()
    
    # Maak node labels
    alle_labels = bronnen + doelen
    
    # Maak links
    source_indices = [bronnen.index(row['vmbo_profiel']) for _, row in df.iterrows()]
    target_indices = [len(bronnen) + doelen.index(row['mbo_sectorkamer']) for _, row in df.iterrows()]
    values = df['aantal_leerlingen'].tolist()
    
    # Kleuren voor nodes
    node_colors = (
        [SANKEY_KLEUREN[i % len(SANKEY_KLEUREN)] for i in range(len(bronnen))] +
        [SANKEY_KLEUREN[i % len(SANKEY_KLEUREN)] for i in range(len(doelen))]
    )
    
    fig = go.Figure(go.Sankey(
        node=dict(
            pad=15,
            thickness=20,
            line=dict(color='black', width=0.5),
            label=alle_labels,
            color=node_colors
        ),
        link=dict(
            source=source_indices,
            target=target_indices,
            value=values,
            color='rgba(100, 100, 100, 0.3)'
        )
    ))
    
    fig.update_layout(
        title='Onderwijsdoorstromen: VMBO → MBO',
        font_size=12,
        height=500
    )
    
    return fig


def maak_fan_chart(df, beroep_filter=None):
    """Maak fan chart met onzekerheidsband."""
    if beroep_filter and beroep_filter != 'Alle':
        df_filtered = df[df['beroepsklasse'] == beroep_filter]
    else:
        # Neem eerste beroep als default
        df_filtered = df[df['beroepsklasse'] == df['beroepsklasse'].iloc[0]]
    
    fig = go.Figure()
    
    # Onzekerheidsband (90% interval)
    fig.add_trace(go.Scatter(
        x=list(df_filtered['jaar']) + list(df_filtered['jaar'][::-1]),
        y=list(df_filtered['werkgelegenheid_max']) + list(df_filtered['werkgelegenheid_min'][::-1]),
        fill='toself',
        fillcolor='rgba(31, 119, 180, 0.2)',
        line=dict(color='rgba(255,255,255,0)'),
        name='90% onzekerheidsinterval',
        hoverinfo='skip'
    ))
    
    # Centrale lijn
    fig.add_trace(go.Scatter(
        x=df_filtered['jaar'],
        y=df_filtered['werkgelegenheid'],
        mode='lines+markers',
        name='Basisprognose',
        line=dict(color='rgb(31, 119, 180)', width=3),
        marker=dict(size=8),
        hovertemplate='<b>%{x}</b><br>Werkgelegenheid: %{y:,.0f}<extra></extra>'
    ))
    
    beroep_naam = df_filtered['beroepsklasse'].iloc[0] if len(df_filtered) > 0 else 'Onbekend'
    
    fig.update_layout(
        title=f'Arbeidsmarktprognose: {beroep_naam}',
        xaxis_title='Jaar',
        yaxis_title='Werkgelegenheid (personen)',
        hovermode='x unified',
        height=450,
        showlegend=True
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
beroepen = ['Alle'] + sorted(df_prognoses['beroepsklasse'].dropna().unique().tolist())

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
            html.Label('Sectorkamer:'),
            dcc.Dropdown(
                id='sectorkamer-dropdown',
                options=[{'label': s, 'value': s} for s in sectorkamers],
                value='Alle',
                style={'width': '200px', 'marginRight': '20px'}
            ),
            html.Label('MBO-niveau:'),
            dcc.Dropdown(
                id='niveau-dropdown',
                options=[{'label': n, 'value': n} for n in niveaus],
                value='Alle',
                style={'width': '100px'}
            ),
        ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '20px'}),
        dcc.Graph(id='baankans-grafiek')
    ], style={'marginBottom': '50px', 'padding': '20px', 'backgroundColor': '#f9f9f9', 'borderRadius': '10px'}),
    
    # Visualisatie 2: Sankey
    html.Div([
        html.H2('2. Onderwijsdoorstromen (VMBO → MBO)', style={'color': '#333'}),
        html.P('Dit diagram toont hoe leerlingen vanuit VMBO-profielen doorstromen naar MBO-sectorkamers.'),
        dcc.Graph(id='sankey-grafiek', figure=maak_sankey_diagram(df_doorstroom))
    ], style={'marginBottom': '50px', 'padding': '20px', 'backgroundColor': '#f9f9f9', 'borderRadius': '10px'}),
    
    # Visualisatie 3: Fan Chart
    html.Div([
        html.H2('3. Arbeidsmarktprognoses tot 2030', style={'color': '#333'}),
        html.Div([
            html.Label('Selecteer beroepsklasse:'),
            dcc.Dropdown(
                id='beroep-dropdown',
                options=[{'label': b, 'value': b} for b in beroepen],
                value=beroepen[1] if len(beroepen) > 1 else 'Alle',
                style={'width': '250px'}
            ),
        ], style={'marginBottom': '20px'}),
        dcc.Graph(id='prognose-grafiek')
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
    Input('niveau-dropdown', 'value')
)
def update_baankans(sectorkamer, niveau):
    return maak_baankans_grafiek(df_baankans, sectorkamer, niveau)


@callback(
    Output('prognose-grafiek', 'figure'),
    Input('beroep-dropdown', 'value')
)
def update_prognose(beroep):
    return maak_fan_chart(df_prognoses, beroep)


if __name__ == '__main__':
    print("\n" + "="*50)
    print("ArbeidsmarktInZicht Fryslân Dashboard")
    print("="*50)
    print("\nOpen je browser en ga naar: http://localhost:8050")
    print("Druk Ctrl+C om te stoppen\n")
    app.run(debug=True, host='0.0.0.0', port=8050)
