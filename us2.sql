-- Variables pour simulation (à adapter selon tes UUID réels)
-- Utilisateur test


DELETE FROM trajet WHERE id = '00000021-0000-0000-0000-000000000021'

WITH params AS (
    SELECT
        '00000001-0000-0000-0000-000000000001'::uuid AS utilisateur_id,
        '00000001-0000-0000-0000-000000000001'::uuid AS vehicule_id,
        'aaaaaaa1-1111-1111-1111-aaaaaaaaaaaa'::uuid AS depart_station_id,
        'aaaaaaa2-1111-1111-1111-aaaaaaaaaaaa'::uuid AS arrivee_station_id,
        '00000021-0000-0000-0000-000000000021'::uuid AS trajet_id
), vehicule_disponible AS (
  SELECT id, statut FROM vehicule
  WHERE statut = 'DISPONIBLE'
), trajet_debut AS (
    INSERT INTO trajet (
        id, utilisateur_id, vehicule_id, depart_station_id, date_debut, date_fin,
        duree_minutes, distance_km, montant_facture, arrivee_station_id
    )
    SELECT trajet_id, utilisateur_id, vehicule_id, depart_station_id, NOW(), NULL, NULL, NULL, NULL, NULL
    FROM params
    WHERE EXISTS (SELECT 1 FROM vehicule_disponible)
    RETURNING *
), maj_vehicule_statut AS (
    UPDATE vehicule
    SET statut = 'EN_COURS_UTILISATION'
    WHERE id = (SELECT vehicule_id FROM params)
      AND statut = 'DISPONIBLE'
    RETURNING *
)

-- Affiche le trajet créé et le véhicule mis à jour
SELECT 'trajet' AS type, * FROM trajet_debut
UNION ALL
SELECT 'vehicule' AS type, * FROM maj_vehicule_statut;

-- 4. Simuler la fin du trajet (après 30 minutes, 5 km, 3.5€)
UPDATE trajet
SET date_fin = NOW(),
    duree_minutes = 30,
    distance_km = 5.0,
    montant_facture = 3.50,
    arrivee_station_id = (SELECT arrivee_station_id FROM params)
WHERE id = (SELECT trajet_id FROM params);

-- 5. Mettre à jour le statut du véhicule en disponible et position finale
UPDATE vehicule
SET statut = 'DISPONIBLE',
    latitude = (SELECT latitude FROM station WHERE id = (SELECT arrivee_station_id FROM params)),
    longitude = (SELECT longitude FROM station WHERE id = (SELECT arrivee_station_id FROM params))
WHERE id = (SELECT vehicule_id FROM params);

-- 6. Débiter le compte utilisateur
UPDATE utilisateur
SET solde_compte = solde_compte - 3.50
WHERE id = (SELECT utilisateur_id FROM params);

-- 7. Afficher le récapitulatif du trajet
SELECT t.id, t.date_debut, t.date_fin, t.duree_minutes, t.distance_km, t.montant_facture,
       v.type AS vehicule_type,
       ds.nom AS station_depart_nom,
       asn.nom AS station_arrivee_nom
FROM trajet t
JOIN vehicule v ON t.vehicule_id = v.id
LEFT JOIN station ds ON t.depart_station_id = ds.id
LEFT JOIN station asn ON t.arrivee_station_id = asn.id
WHERE t.id = (SELECT trajet_id FROM params);

