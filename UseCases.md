```
classDiagram
	direction LR

	class Utilisateur {
		+uuid id
		+string nom
		+string prenom
		+string email
		+string telephone
		+datetime date_naissance
		+float solde_compte
		+bool consentementRGPD
		+datetime consentement_date
	}

	class Abonnement {
		+uuid id
		+TypeAbonnement type
		+datetime date_debut
		+datetime date_fin
		+float tarif_minute
		+bool actif
	}

	class Vehicule {
		+uuid id
		+TypeVehicule type
		+StatutVehicule statut
		+float latitude
		+float longitude
	}

	class Station {
		+uuid id
		+string nom
		+string adresse
		+float latitude
		+float longitude
		+int capacite_totale
		+int emplacement_disponibles
	}

	class Commune {
		+string nom
		+string codeINSEE
		+string limites_zone
	}

	class Trajet {
		+uuid id
		+datetime debut
		+datetime fin
		+int duree_minutes
		+float distanceKm
		+decimal montant_facture
	}

	class CapteurAir {
		+uuid id
		+double latitude
		+double longitude
	}

	class MesureQualiteAir {
		+uuid id
		+datetime horodatage
		+float pollution_pm
	}
	
	class Batterie {
		+uuid id
		+datetime horodatage
		+int capacitéPct
		+int nb_cycle
		+string description_note
	}
	

	class DonneeMeteo {
		+uuid id
		+datetime horodatage
		+float temperature
		+float vitesse_vent
		+float humidite_relative
		+TypePrecipitation typePrecipitations
		+float latitude
		+float longitude
		+string sourceApi
	}

	class Incident {
		+uuid id
		+datetime horodatage
		+TypeIncident type
		+string description
		+StatutIncident statut
	}
	
	class Role {
		+uuid id
		+TypeRole role
	}

	%% class TypeAbonnement {
	%%	<<enumeration>>
	%%	PAY_AS_YOU_GO
	%%	MENSUEL
	%%	ANNUEL
	%%}

	%% class TypeVehicule {
	%% 	<<enumeration>>
	%% 	VELO_MECANIQUE
	%% 	TROTTINETTE_ELECTRIQUE
	%% }

	%% class TypeRole {
	%% 	<<enumeration>>
	%% 	VISITEUR
	%% 	CLIENT
	%% 	ANALYSTE
	%% 	ADMINISTRATEUR
	%% 	AUTRE
	%% }

	%% class StatutVehicule {
	%% 	<<enumeration>>
	%% 	DISPONIBLE
	%% 	EN_COURS_UTILISATION
	%% 	MAINTENANCE
	%% 	HORS_SERVICE
	%% }

	%% class TypePrecipitation {
	%% 	<<enumeration>>
	%% 	AUCUNE
	%% 	PLUIE
	%% 	NEIGE
	%% 	GRELE
	%% 	VERGLAS
	%% 	AUTRE
	%% }

	%% class TypeIncident {
	%% 	<<enumeration>>
	%% 	VEHICULE_ENDOMMAGE
	%% 	PROBLEME_STATION
	%% 	OBSTACLE_VOIE
	%% 	BUG_APP
	%% 	AUTRE
	%% }

	%% class StatutIncident {
	%% 	<<enumeration>>
	%% 	OUVERT
	%% 	EN_COURS
	%% 	RESOLU
	%% }

	Utilisateur "0..n" --> "0..n" Role : posséde
	Utilisateur "1..n" --> "0..n" Trajet : realise
	Vehicule "1..n" --> "0..n" Trajet : effectue

	Utilisateur "1..n" --> "0..n" Abonnement : souscrit

	Commune "1..n" --> "0..n" Station : contient
	Station "1..n" --> "0..n" CapteurAir : heberge
	Station "1..n" --> "0..n" Vehicule : heberge

    CapteurAir "0..n" --> "1..1" MesureQualiteAir : enregistre

	Trajet "0..1" --> "1..1" Station : departStation
	Trajet "0..1" --> "1..1" Station : arriveeStation

	Utilisateur "0..n" --> "1..1" Incident : declare
    Utilisateur "0..n" --> "1..1" Incident : traite
    Utilisateur "0..n" --> "1..1" Incident : cloture
	Utilisateur "0..n" --> "0..n" Vehicule : utiliseVehicule
	Utilisateur "0..n" --> "0..n" Station : réserveVehicule

	Incident "0..1" --> "1..1" Station : concerne
    Incident "0..1" --> "1..1" Vehicule : concerne

	Commune "1..1" --> "0..n" DonneeMeteo : accède
	Vehicule "0..1" --> "0..n" Batterie: dispose
```

## MLD Modèle

Utilisateurs (usr_id_PK, nom, prenom, email, telephone, date_naissance, solde_compte, consentementRGPD, consentement_date)
Roles (role_id_PK, role)
Utilisateur_Role (usr_id_FK, role_id_FK)  -- PK composite (usr_id_FK, role_id_FK)
Abonnements (abo_id_PK, type, date_debut, date_fin, tarif_minute, actif, usr_id_FK)
Communes (com_id_PK, nom, codeINSEE, limites_zone)
Stations (sta_id_PK, nom, adresse, latitude, longitude, capacite_totale, emplacement_disponibles, com_id_FK)
Batteries (bat_id_PK, horodatage, capacitePct, nb_cycle, description_note)
Vehicules (veh_id_PK, type, statut, latitude, longitude, bat_id_FK)
CapteursAir (cap_id_PK, latitude, longitude, sta_id_FK)
MesuresQualiteAir (mes_id_PK, horodatage, pm25, pm10, no2, co2, indiceATMO, cap_id_FK)
DonneesMeteo (met_id_PK, horodatage, temperature, vitesse_vent, humidite_relative, type_precipitations, latitude, longitude, sourceApi, com_id_FK)
Trajets (trj_id_PK, date_debut, date_fin, duree_min, distance_km, montant_eur, usr_id_FK, veh_id_FK, station_depart_FK, station_arrivee_FK)
Incidents (inc_id_PK, horodatage, type_incident, description, statut, usr_id_FK, veh_id_FK, sta_id_FK)
