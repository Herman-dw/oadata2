-- ============================================
-- ArbeidsmarktInZicht Fryslân - Database Schema
-- ============================================
-- Dit script maakt alle benodigde tabellen aan voor de drie visualisaties:
-- 1. Baankans per MBO-kwalificatie (SBB data)
-- 2. Onderwijsdoorstromen (DUO data)
-- 3. Arbeidsmarktprognoses (ROA data)

-- ============================================
-- DIMENSIETABELLEN
-- ============================================

-- Sectorkamer dimensie (SBB indeling)
CREATE TABLE IF NOT EXISTS dim_sectorkamer (
    sectorkamer_id SERIAL PRIMARY KEY,
    sectorkamer_naam VARCHAR(100) NOT NULL UNIQUE,
    sectorkamer_code VARCHAR(20),
    omschrijving TEXT
);

-- Regio dimensie
CREATE TABLE IF NOT EXISTS dim_regio (
    regio_code VARCHAR(10) PRIMARY KEY,
    regio_naam VARCHAR(100) NOT NULL,
    regio_type VARCHAR(50),  -- 'arbeidsmarktregio', 'provincie', 'gemeente'
    provincie VARCHAR(50),
    inwoners INTEGER
);

-- Onderwijsinstelling dimensie
CREATE TABLE IF NOT EXISTS dim_instelling (
    brin_code VARCHAR(10) PRIMARY KEY,
    instelling_naam VARCHAR(255) NOT NULL,
    instelling_type VARCHAR(50),  -- 'vmbo', 'mbo', 'hbo'
    regio_code VARCHAR(10) REFERENCES dim_regio(regio_code),
    gemeente VARCHAR(100),
    postcode VARCHAR(10)
);

-- ============================================
-- TABEL 1: SBB BAANKANS
-- ============================================
-- Bron: SBB (Samenwerkingsorganisatie Beroepsonderwijs Bedrijfsleven)
-- URL: https://sbb-mbo-arbeidsmarkt.databank.nl/

CREATE TABLE IF NOT EXISTS sbb_baankans (
    id SERIAL,
    crebo_code VARCHAR(10) NOT NULL,
    kwalificatie_naam VARCHAR(255) NOT NULL,
    sectorkamer VARCHAR(100),
    niveau INTEGER CHECK (niveau BETWEEN 1 AND 4),
    leerweg VARCHAR(10) CHECK (leerweg IN ('BOL', 'BBL')),
    baankans_score DECIMAL(3,2),
    baankans_categorie VARCHAR(20) CHECK (baankans_categorie IN (
        'Goed', 'Ruim voldoende', 'Voldoende', 'Matig', 'Slecht'
    )),
    gediplomeerden INTEGER,
    vacatures INTEGER,
    peiljaar INTEGER NOT NULL,
    regio VARCHAR(50) DEFAULT 'Landelijk',
    datum_import TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (crebo_code, peiljaar, leerweg, regio)
);

-- Index voor snelle queries op sectorkamer en niveau
CREATE INDEX IF NOT EXISTS idx_baankans_sectorkamer ON sbb_baankans(sectorkamer);
CREATE INDEX IF NOT EXISTS idx_baankans_niveau ON sbb_baankans(niveau);
CREATE INDEX IF NOT EXISTS idx_baankans_categorie ON sbb_baankans(baankans_categorie);

-- ============================================
-- TABEL 2: DUO DOORSTROOM
-- ============================================
-- Bron: DUO (Dienst Uitvoering Onderwijs)
-- URL: https://duo.nl/open_onderwijsdata/
-- Uitgebreid voor 4-koloms Sankey: VMBO → MBO-instroom → MBO-uitstroom → Bestemming

CREATE TABLE IF NOT EXISTS duo_doorstroom (
    id SERIAL PRIMARY KEY,
    schooljaar VARCHAR(9) NOT NULL,  -- bijv. '2023-2024'

    -- Herkomst (vmbo)
    vmbo_vestiging_brin VARCHAR(10),
    vmbo_vestiging_naam VARCHAR(255),
    vmbo_profiel VARCHAR(50),  -- bijv. 'Zorg & Welzijn', 'PIE'
    vmbo_leerweg VARCHAR(20),  -- 'basis', 'kader', 'gemengd', 'theoretisch'

    -- MBO instroom (sectorkamer)
    mbo_instelling_brin VARCHAR(10),
    mbo_instelling_naam VARCHAR(255),
    mbo_sectorkamer VARCHAR(100),
    mbo_niveau INTEGER CHECK (mbo_niveau BETWEEN 1 AND 4),
    mbo_leerweg VARCHAR(10),  -- 'BOL', 'BBL'

    -- MBO uitstroom
    mbo_uitstroom VARCHAR(20),  -- 'Diploma', 'Uitval', 'Switch'

    -- Eindbestemming
    bestemming VARCHAR(50),  -- 'HBO', 'Arbeidsmarkt', 'Uitval', 'WO', 'Overig'

    -- Stroomgegevens
    aantal_leerlingen INTEGER NOT NULL,
    verwantschap VARCHAR(20),  -- 'Verwant', 'Niet-verwant', 'Onbekend'
    stroom_type VARCHAR(20),   -- 'Doorstroom', 'Switch', 'Uitval'

    -- Locatie
    regio_code VARCHAR(10),
    gemeente VARCHAR(100),

    -- Metadata
    datum_import TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexen voor Sankey diagram queries
CREATE INDEX IF NOT EXISTS idx_doorstroom_schooljaar ON duo_doorstroom(schooljaar);
CREATE INDEX IF NOT EXISTS idx_doorstroom_vmbo_profiel ON duo_doorstroom(vmbo_profiel);
CREATE INDEX IF NOT EXISTS idx_doorstroom_mbo_sector ON duo_doorstroom(mbo_sectorkamer);
CREATE INDEX IF NOT EXISTS idx_doorstroom_regio ON duo_doorstroom(regio_code);

-- ============================================
-- TABEL 3: ROA PROGNOSES
-- ============================================
-- Bron: ROA (Researchcentrum voor Onderwijs en Arbeidsmarkt)
-- URL: https://dataverse.nl/dataset.xhtml?persistentId=doi:10.34894/DVQTOG

CREATE TABLE IF NOT EXISTS roa_prognoses (
    id SERIAL,

    -- Classificatie
    beroepsklasse VARCHAR(100),
    beroepssegment VARCHAR(100),
    opleidingstype VARCHAR(100),
    opleidingsniveau VARCHAR(20),  -- 'MBO', 'HBO', 'WO'

    -- Tijdreeks
    jaar INTEGER NOT NULL CHECK (jaar BETWEEN 2020 AND 2040),

    -- Absolute cijfers
    werkgelegenheid INTEGER,
    werkgelegenheid_min INTEGER,  -- ondergrens 90% interval
    werkgelegenheid_max INTEGER,  -- bovengrens 90% interval
    werkgelegenheid_p25 INTEGER,  -- ondergrens 50% interval (25e percentiel)
    werkgelegenheid_p75 INTEGER,  -- bovengrens 50% interval (75e percentiel)

    -- Percentages/indicatoren
    uitbreidingsvraag DECIMAL(5,2),  -- groei werkgelegenheid %
    vervangingsvraag DECIMAL(5,2),   -- vervanging door pensioen %
    instroom DECIMAL(5,2),           -- arbeidsmarktinstroom %

    -- ROA indicatoren
    ita DECIMAL(4,2),   -- Indicator Toekomstige Arbeidsmarkt (<1 = goed)
    itkp DECIMAL(4,2),  -- Indicator Toekomstige Knelpunten Personeel (<1 = knelpunt)

    -- Regio
    regio VARCHAR(50) DEFAULT 'Landelijk',

    -- Metadata
    scenario VARCHAR(20) DEFAULT 'basis',  -- 'basis', 'hoog', 'laag'
    datum_import TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (beroepsklasse, opleidingstype, jaar, regio, scenario)
);

-- Indexen voor Fan Chart queries
CREATE INDEX IF NOT EXISTS idx_prognoses_jaar ON roa_prognoses(jaar);
CREATE INDEX IF NOT EXISTS idx_prognoses_beroep ON roa_prognoses(beroepsklasse);
CREATE INDEX IF NOT EXISTS idx_prognoses_opleiding ON roa_prognoses(opleidingstype);
CREATE INDEX IF NOT EXISTS idx_prognoses_regio ON roa_prognoses(regio);

-- ============================================
-- VIEWS VOOR VISUALISATIES
-- ============================================

-- View: Baankans overzicht voor staafdiagram
CREATE OR REPLACE VIEW v_baankans_overzicht AS
SELECT 
    sectorkamer,
    niveau,
    leerweg,
    baankans_categorie,
    COUNT(*) as aantal_opleidingen,
    AVG(baankans_score) as gem_baankans,
    SUM(gediplomeerden) as totaal_gediplomeerden,
    SUM(vacatures) as totaal_vacatures,
    peiljaar
FROM sbb_baankans
GROUP BY sectorkamer, niveau, leerweg, baankans_categorie, peiljaar;

-- View: Doorstroom aggregatie voor Sankey
CREATE OR REPLACE VIEW v_doorstroom_sankey AS
SELECT 
    vmbo_profiel as bron,
    mbo_sectorkamer as doel,
    SUM(aantal_leerlingen) as waarde,
    schooljaar,
    regio_code
FROM duo_doorstroom
WHERE vmbo_profiel IS NOT NULL 
  AND mbo_sectorkamer IS NOT NULL
GROUP BY vmbo_profiel, mbo_sectorkamer, schooljaar, regio_code;

-- View: Prognose tijdreeks voor Fan Chart
CREATE OR REPLACE VIEW v_prognose_tijdreeks AS
SELECT 
    beroepsklasse,
    opleidingstype,
    jaar,
    werkgelegenheid,
    werkgelegenheid_min,
    werkgelegenheid_max,
    ita,
    itkp,
    regio
FROM roa_prognoses
WHERE scenario = 'basis'
ORDER BY beroepsklasse, opleidingstype, jaar;

-- ============================================
-- SAMPLE DATA (voor testen)
-- ============================================

-- Sectorkamers invoegen
INSERT INTO dim_sectorkamer (sectorkamer_naam, sectorkamer_code) VALUES
('Zorg & Welzijn', 'ZW'),
('Techniek & Gebouwde Omgeving', 'TGO'),
('Economie & Administratie', 'EA'),
('ICT', 'ICT'),
('Handel & Ondernemerschap', 'HO'),
('Voedsel, Groen & Gastvrijheid', 'VGG'),
('Mobiliteit & Transport', 'MT'),
('Media & Vormgeving', 'MV')
ON CONFLICT (sectorkamer_naam) DO NOTHING;

-- Fryslân regio invoegen
INSERT INTO dim_regio (regio_code, regio_naam, regio_type, provincie) VALUES
('FR01', 'Fryslân', 'arbeidsmarktregio', 'Fryslân'),
('NL', 'Nederland', 'landelijk', NULL)
ON CONFLICT (regio_code) DO NOTHING;

-- ============================================
-- GRANT STATEMENTS (indien nodig)
-- ============================================
-- GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly_user;
-- GRANT ALL ON ALL TABLES IN SCHEMA public TO app_user;
