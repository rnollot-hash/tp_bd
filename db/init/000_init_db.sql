CREATE EXTENSION IF NOT EXISTS pgcrypto;
-- Table utilisateur

DROP SCHEMA public CASCADE;
CREATE SCHEMA public;

-- Connexion à la base
\c mobigreen_urban;

CREATE TYPE type_abonnement AS ENUM (
    'PAY_AS_YOU_GO',
    'MENSUEL',
    'ANNUEL'
);

CREATE TYPE type_vehicule AS ENUM (
    'VELO_MECANIQUE',
    'TROTTINETTE_ELECTRIQUE'
);

CREATE TYPE type_role AS ENUM (
    'VISITEUR',
    'CLIENT',
    'ANALYSTE',
    'ADMINISTRATEUR',
    'AUTRE'
);

CREATE TYPE statut_vehicule AS ENUM (
    'DISPONIBLE',
    'EN_COURS_UTILISATION',
    'MAINTENANCE',
    'HORS_SERVICE'
);

CREATE TYPE type_precipitation AS ENUM (
    'AUCUNE',
    'PLUIE',
    'NEIGE',
    'GRELE',
    'VERGLAS',
    'AUTRE'
);

CREATE TYPE type_incident AS ENUM (
    'VEHICULE_ENDOMMAGE',
    'PROBLEME_STATION',
    'OBSTACLE_VOIE',
    'BUG_APP',
    'AUTRE'
);

CREATE TYPE statut_incident AS ENUM (
    'OUVERT',
    'EN_COURS',
    'RESOLU'
);


CREATE TABLE utilisateur (
    id UUID PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    prenom VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    email_hash TEXT,
    telephone VARCHAR(20),
    telephone_chiffre BYTEA,
    date_naissance DATE,
    solde_compte NUMERIC(10,2) DEFAULT 0,
    consentementRGPD BOOLEAN NOT NULL,
    consentement_date TIMESTAMPTZ NOT NULL
);

-- Table role
CREATE TABLE role (
    id UUID PRIMARY KEY,
    role type_role NOT NULL
);

-- Table d'association utilisateur_role (n..n)
CREATE TABLE utilisateur_role (
    utilisateur_id UUID NOT NULL REFERENCES utilisateur(id) ON DELETE CASCADE,
    role_id UUID NOT NULL REFERENCES role(id) ON DELETE CASCADE,
    PRIMARY KEY (utilisateur_id, role_id)
);

-- Table abonnement
CREATE TABLE abonnement (
    id UUID PRIMARY KEY,
    utilisateur_id UUID NOT NULL REFERENCES utilisateur(id) ON DELETE CASCADE,
    type type_abonnement NOT NULL,
    date_debut DATE NOT NULL,
    date_fin DATE,
    tarif_minute NUMERIC(6,4),
    actif BOOLEAN NOT NULL DEFAULT TRUE
);

-- Table commune
CREATE TABLE commune (
    id UUID PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    codeINSEE VARCHAR(10) UNIQUE NOT NULL,
    limites_zone JSONB -- PostGIS geometry type for boundaries
);

-- Table station
CREATE TABLE station (
    id UUID PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    adresse TEXT,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    capacite_totale INTEGER NOT NULL,
    emplacement_disponibles INTEGER NOT NULL,
    commune_id UUID NOT NULL REFERENCES commune(id) ON DELETE RESTRICT
);

-- Table batterie
CREATE TABLE batterie (
    id UUID PRIMARY KEY,
    horodatage TIMESTAMPTZ NOT NULL,
    capacitePct INTEGER NOT NULL,
    description_note TEXT
);

-- Table vehicule
CREATE TABLE vehicule (
    id UUID PRIMARY KEY,
    type type_vehicule NOT NULL,
    statut statut_vehicule NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    station_id UUID NULL REFERENCES station(id) ON DELETE SET NULL,
    batterie_id UUID REFERENCES batterie(id) ON DELETE SET NULL
);

-- Table capteur_air
CREATE TABLE capteur_air (
    id UUID PRIMARY KEY,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    station_id UUID REFERENCES station(id) ON DELETE CASCADE
);

-- Table mesure_qualite_air
CREATE TABLE mesure_qualite_air (
    id UUID PRIMARY KEY,
    horodatage TIMESTAMPTZ NOT NULL,
    pm25 NUMERIC(6,3),
    pm10 NUMERIC(6,3),
    no2 NUMERIC(6,3),
    co2 NUMERIC(6,3),
    indiceATMO INTEGER,
    capteur_id UUID NOT NULL REFERENCES capteur_air(id) ON DELETE CASCADE
);

-- Table donnee_meteo
CREATE TABLE donnee_meteo (
    id UUID PRIMARY KEY,
    horodatage TIMESTAMPTZ NOT NULL,
    temperature NUMERIC(5,2),
    vitesse_vent NUMERIC(5,2),
    humidite_relative NUMERIC(5,2),
    typePrecipitations type_precipitation,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    sourceApi VARCHAR(100),
    commune_id UUID NOT NULL REFERENCES commune(id) ON DELETE CASCADE
);

-- Table trajet
CREATE TABLE trajet (
    id UUID PRIMARY KEY,
    utilisateur_id UUID NOT NULL REFERENCES utilisateur(id) ON DELETE CASCADE,
    vehicule_id UUID NOT NULL REFERENCES vehicule(id) ON DELETE CASCADE,
    depart_station_id UUID REFERENCES station(id) ON DELETE SET NULL,
    arrivee_station_id UUID REFERENCES station(id) ON DELETE SET NULL,
    date_debut TIMESTAMPTZ,
    date_fin TIMESTAMPTZ,
    duree_minutes INTEGER,
    distance_km NUMERIC(7,3),
    montant_facture NUMERIC(10,2)
);

-- Table incident
CREATE TABLE incident (
    id UUID PRIMARY KEY,
    utilisateur_id UUID NOT NULL REFERENCES utilisateur(id) ON DELETE CASCADE,
    vehicule_id UUID REFERENCES vehicule(id) ON DELETE SET NULL,
    station_id UUID REFERENCES station(id) ON DELETE SET NULL,
    horodatage TIMESTAMPTZ NOT NULL,
    type type_incident NOT NULL,
    description TEXT,
    statut statut_incident NOT NULL
);

ALTER TABLE utilisateur ALTER COLUMN email TYPE bytea USING email::bytea;

TRUNCATE TABLE trajet, abonnement, vehicule, utilisateur, station, commune, batterie, capteur_air, mesure_qualite_air, incident, donnee_meteo, utilisateur_role, role CASCADE;
