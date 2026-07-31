-- Vérifier les tables créées
SELECT table_name FROM information_schema.tables
WHERE table_schema = 'public' ORDER BY table_name;
-- Vérifier les contraintes FK
SELECT conname, conrelid::regclass, confrelid::regclass
FROM pg_constraint WHERE contype = 'f';
-- Tester une jointure simple
SELECT u.prenom, u.nom, COUNT(t.id) AS nb_trajets
FROM utilisateur u
LEFT JOIN trajet t ON t.id = u.id
GROUP BY u.id, u.prenom, u.nom
ORDER BY nb_trajets DESC;