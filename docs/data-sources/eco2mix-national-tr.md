# Source — éCO2mix national temps réel

## Identité et usage

- **Diffuseur :** Open Data Réseaux Énergies (ODRÉ)
- **Producteur et éditeur déclaré :** RTE
- **Dataset :** `eco2mix-national-tr`
- **Page officielle :** <https://odre.opendatasoft.com/explore/dataset/eco2mix-national-tr/api/>
- **Endpoint :** <https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/eco2mix-national-tr/records>
- **Licence déclarée :** Licence Ouverte v2.0 (Etalab)
- **Attribution utilisée :** « RTE — données éCO2mix diffusées par ODRÉ »

La source indique un rafraîchissement toutes les 15 minutes et un quota de 50 000 appels API par utilisateur et par mois. Les données temps réel proviennent de télémesures complétées par des forfaits et estimations ; elles sont ensuite remplacées par des données consolidées puis définitives.

## Raw complet et colonnes curated

La requête d'ingestion n'utilise aucun paramètre `select` : la zone `raw` conserve toutes les colonnes renvoyées par ODRÉ. Le `metadata.json` déclare `raw_projection: "all"` et inventorie les champs et types réellement observés. Cela permet de dériver ultérieurement le mix de production, les échanges ou le CO₂ sans retélécharger la journée.

Lors de `make explore`, toutes les pages raw complètes sont également exposées dans la vue DuckDB `eco2mix_raw`. Les champs sont développés dynamiquement depuis les objets JSON : aucune liste de colonnes source n'est codée dans cette vue. Les anciennes archives projetées sont ignorées.

La première transformation curated reste volontairement limitée aux champs nécessaires :

| Champ source | Type annoncé | Signification | Champ normalisé |
|---|---|---|---|
| `date_heure` | datetime | instant de l'observation | `event_time_utc`, `event_time_local` |
| `consommation` | entier | consommation réalisée en MW | `actual_consumption_mw` |
| `prevision_j` | entier | prévision réactualisée le jour même en MW | `forecast_consumption_mw` |
| `prevision_j1` | entier | prévision réalisée la veille en MW | conservé dans le raw complet, hors curated initial |

La prévision J est retenue pour la première table parce qu'elle représente la prévision opérationnelle la plus récente fournie dans ce dataset. La prévision J-1 reste intacte dans l'archive et pourra être ajoutée ultérieurement sans retéléchargement.

## Temps et période

Les métadonnées du dataset déclarent `Europe/Paris`. L'API accepte un paramètre `timezone`; GridScope demande explicitement `UTC`, archive le timestamp reçu, stocke `event_time_utc` en UTC et dérive `event_time_local` en `Europe/Paris`.

DuckDB rend les `TIMESTAMPTZ` dans le fuseau de la session. GridScope fixe donc la session d'exploration en UTC et expose `event_time_local` comme heure civile `Europe/Paris` dérivée de l'instant UTC. Ainsi, l'UI ne dépend pas du fuseau configuré sur la machine Linux.

Dans les commandes GridScope, `DATE=YYYY-MM-DD` désigne exactement la période UTC :

```text
[YYYY-MM-DD 00:00:00Z, jour suivant 00:00:00Z[
```

Cela produit normalement 96 quarts d'heure, y compris lors des changements d'heure locaux. Ce choix évite qu'une « journée » ait 23 ou 25 heures ; la date locale reste consultable dans `event_time_local`.

## Pagination et limites vérifiées

La spécification OpenAPI v2.1 du portail indique :

- `limit` maximal de 100 sans `group_by` ;
- pagination avec `offset` ;
- `offset + limit` strictement inférieur à 10 000 ;
- utilisation de l'endpoint `exports` au-delà de cette limite.

Une journée attendue de 96 points tient sur une page. Le connecteur implémente néanmoins la pagination et conserve chaque page JSON séparément, sans la réécrire.

## Conservation et redistribution

Chaque archive contient les octets exacts de chaque réponse complète ainsi qu'un `metadata.json` avec URL de requête, période, instant d'ingestion, licence, attribution, schéma observé et checksum SHA-256. Les données générées sont exclues de Git ; seules les petites fixtures de test sont versionnées.

Références :

- <https://odre.opendatasoft.com/api/explore/v2.1/swagger.json>
- <https://www.etalab.gouv.fr/licence-ouverte-open-licence/>
