# ✅ Fiche de validation du modèle de données — *par use case*

> Dupliquez cette fiche pour chaque use case. Complétez puis cochez chaque item.

---

## 1) Métadonnées
- **Nom du projet :** `...`
- **Use case :** `...`
- **Auteur·ice :** `...`  
- **Version / Date :** `v...` — `JJ/MM/AAAA`

---

## 2) Rappel du use case
> Résumez en 2–4 phrases l’objectif, l’acteur, le déclencheur et le résultat attendu.

- **Acteur principal :** `...`
- **Déclencheur / événement :** `...`
- **Résultat métier attendu :** `...`
- **Flux d’erreurs / exceptions (si utiles) :** `...`

---

## 3) Modèle concerné
> Quelles entités / tables et relations sont impliquées ?

| Entité/Table | Champs clés | Clés | Relations impactées |
|---|---|---|---|
| `...` | `...` | PK: `...`, FK: `...`, Unique: `...` | `...`
| `...` | `...` | `...` | `...`

- [ ] Les cardinalités et sens des relations sont cohérents avec le use case.
- [ ] Les noms d’entités/champs respectent la convention du projet.

---

## 4) Actions du système sur la base (CRUD)
> Listez les opérations prévues et leur intention.

| # | Action | Cible | Détails (filtre / colonnes / effet) |
|---:|---|---|---|
| 1 | CREATE/INSERT | `table` | `...` |
| 2 | READ/SELECT | `table` | `...` |
| 3 | UPDATE | `table` | `...` |
| 4 | DELETE | `table` | `...` |

- [ ] Aucune action non nécessaire.  
- [ ] Chaque action est traçable (clé fonctionnelle/technique identifiée).

---

## 5) Liste des requêtes à écrire ✅
> Cochez au fur et à mesure. Ajoutez une courte description de l’objectif de chaque requête.

- [ ] **Q1 —** `...`  
- [ ] **Q2 —** `...`  
- [ ] **Q3 —** `...`  
- [ ] **Q4 —** `...`

**Option :** collez ici des versions brouillon/minimales pour revue :

```sql
-- Q1 (objectif : ...)
-- SELECT ...

-- Q2 (objectif : ...)
-- INSERT INTO ...
```

---

## 6) Fichier des requêtes
- **Nom du fichier :** `usecase_<nom>.sql`  
- **Emplacement :** `./sql/` ou `...`  
- **Commande d’exécution (si utile) :** `psql/mysql/sqlcmd ...`  
- [ ] Le fichier compile sans erreur sur la base « sandbox ».  
- [ ] Les jeux de tests couvrent le chemin nominal et 1–2 cas limites.

---


### 📝 Astuce
Pour un gros use case, scindez les requêtes en blocs : *préparation (seed)* → *écriture* → *contrôles* → *nettoyage* ; et numérotez les fichiers : `01_seed.sql`, `02_write.sql`, `03_checks.sql`.