
-- 1. Vérifier que le véhicule est disponible

WITH params AS (
    SELECT
        '00000001-0000-0000-0000-000000000001'::uuid AS utilisateur_id,
        '00000001-0000-0000-0000-000000000001'::uuid AS vehicule_id,
        'aaaaaaa1-1111-1111-1111-aaaaaaaaaaaa'::uuid AS depart_station_id,
        'aaaaaaa2-1111-1111-1111-aaaaaaaaaaaa'::uuid AS arrivee_station_id,
        '00000021-0000-0000-0000-000000000021'::uuid AS trajet_id
), vehicule_dispo AS (
  SELECT id, statut FROM vehicule
  WHERE statut = 'DISPONIBLE'
)
SELECT * FROM vehicule_dispo;
