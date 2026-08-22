# Runbook — Charger le raw éCO2mix complet dans BigQuery

Ce runbook archive une page ODRÉ originale dans Cloud Storage et charge chaque objet source complet dans `gridscope.eco2mix_raw`.

La table ne transforme pas les champs métier. Chaque observation est conservée dans une colonne BigQuery `JSON`, ce qui rend les champs présents et futurs interrogeables sans modifier le schéma de la table à chaque évolution ODRÉ.

## Structure d'une ligne

```text
dataset_id          identifiant du dataset ODRÉ
requested_date_utc  partition BigQuery
ingested_at_utc     instant de récupération
page_sha256         checksum de la page originale
record              objet ODRÉ complet au format JSON
```

Exemples de lecture :

```sql
SELECT
  JSON_VALUE(record.date_heure) AS date_heure,
  LAX_INT64(record.consommation) AS consommation_mw,
  LAX_INT64(record.nucleaire) AS nucleaire_mw,
  LAX_INT64(record.eolien) AS eolien_mw,
  LAX_INT64(record.solaire) AS solaire_mw,
  LAX_INT64(record.taux_co2) AS taux_co2
FROM `gridscope-lucas-dev.gridscope.eco2mix_raw`
WHERE requested_date_utc = DATE "2026-08-20";
```

## 1. Archiver les fichiers originaux

Ces copies ne modifient pas leur contenu :

```bash
gcloud storage cp \
  data/raw/odre/eco2mix-national-tr/date=2026-08-20/page-000.json \
  gs://gridscope-lucas-dev-gridscope-data-dev/raw/odre/eco2mix-national-tr/date=2026-08-20/page-000.json

gcloud storage cp \
  data/raw/odre/eco2mix-national-tr/date=2026-08-20/metadata.json \
  gs://gridscope-lucas-dev-gridscope-data-dev/raw/odre/eco2mix-national-tr/date=2026-08-20/metadata.json
```

## 2. Préparer le flux de chargement

BigQuery attend un objet JSON par ligne. La page ODRÉ originale contient les observations dans un tableau `results`. `jq` produit donc un flux NDJSON dérivé, envoyé directement vers Cloud Storage sans réécrire le fichier original :

```bash
jq -c \
  --arg dataset_id "eco2mix-national-tr" \
  --arg requested_date_utc "2026-08-20" \
  --arg ingested_at_utc "2026-08-21T07:31:57.683367Z" \
  --arg page_sha256 "b521c1fe15b5b0ddd2219c121cc32d8b5b4e69efa6ad795b6204520db7002cf6" \
  '.results[] | {
    dataset_id: $dataset_id,
    requested_date_utc: $requested_date_utc,
    ingested_at_utc: $ingested_at_utc,
    page_sha256: $page_sha256,
    record: .
  }' \
  data/raw/odre/eco2mix-national-tr/date=2026-08-20/page-000.json \
  | gcloud storage cp - \
      gs://gridscope-lucas-dev-gridscope-data-dev/staging/eco2mix_raw/date=2026-08-20/records.ndjson
```

Les valeurs de provenance doivent venir de `metadata.json`. Elles sont explicites dans cet exemple afin que la commande soit vérifiable.

## 3. Remplacer la partition raw

```bash
bq \
  --project_id=gridscope-lucas-dev \
  --location=us-central1 \
  load \
  --source_format=NEWLINE_DELIMITED_JSON \
  --replace \
  'gridscope.eco2mix_raw$20260820' \
  'gs://gridscope-lucas-dev-gridscope-data-dev/staging/eco2mix_raw/date=2026-08-20/records.ndjson'
```

## 4. Vérifier la complétude

```sql
WITH records AS (
  SELECT *
  FROM `gridscope-lucas-dev.gridscope.eco2mix_raw`
  WHERE requested_date_utc = DATE "2026-08-20"
), source_keys AS (
  SELECT DISTINCT json_key
  FROM records, UNNEST(JSON_KEYS(record)) AS json_key
)
SELECT
  (SELECT COUNT(*) FROM records) AS observation_count,
  (SELECT COUNT(DISTINCT JSON_VALUE(record.date_heure)) FROM records)
    AS distinct_event_times,
  (SELECT COUNT(DISTINCT page_sha256) FROM records) AS source_page_count,
  (SELECT COUNT(*) FROM source_keys) AS distinct_source_keys;
```

Résultat vérifié le 22 août 2026 :

```text
observation_count       96
distinct_event_times    96
source_page_count        1
distinct_source_keys    41
```

Une seconde exécution avec `--replace` conserve 96 observations et zéro timestamp dupliqué.
