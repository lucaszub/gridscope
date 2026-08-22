# Runbook — Charger une journée éCO2mix dans BigQuery

Ce runbook charge manuellement une journée curated validée dans la table partitionnée `gridscope.eco2mix_consumption`. Il sert de démonstration avant l'automatisation Cloud Run.

## Prérequis

- le pipeline local a produit `consumption.parquet` et `quality.json` ;
- `quality.json` déclare 96 observations, aucun doublon et aucune valeur manquante ;
- la fondation Terraform et la table BigQuery sont appliquées ;
- `gcloud` et `bq` ciblent le projet GridScope.

Vérifier le projet et la facturation :

```bash
gcloud config get-value project
gcloud billing projects describe gridscope-lucas-dev
```

## Paramètres de l'exemple

```text
Projet      gridscope-lucas-dev
Région      us-central1
Dataset     gridscope
Table       eco2mix_consumption
Date UTC    2026-08-20
Partition   20260820
```

## 1. Vérifier la qualité locale

```bash
sed -n '1,200p' \
  data/curated/eco2mix-national-tr/date=2026-08-20/quality.json
```

Ne pas charger la journée si les contrôles attendus ne sont pas satisfaits.

## 2. Envoyer les artefacts curated dans Cloud Storage

```bash
gcloud storage cp \
  data/curated/eco2mix-national-tr/date=2026-08-20/consumption.parquet \
  gs://gridscope-lucas-dev-gridscope-data-dev/curated/eco2mix-national-tr/date=2026-08-20/consumption.parquet

gcloud storage cp \
  data/curated/eco2mix-national-tr/date=2026-08-20/quality.json \
  gs://gridscope-lucas-dev-gridscope-data-dev/curated/eco2mix-national-tr/date=2026-08-20/quality.json
```

Vérifier les objets :

```bash
gcloud storage ls -l \
  gs://gridscope-lucas-dev-gridscope-data-dev/curated/eco2mix-national-tr/date=2026-08-20/
```

## 3. Remplacer la partition BigQuery

La décoration `$20260820` cible une seule partition. `--replace` garantit qu'un rejeu remplace cette partition au lieu d'ajouter 96 lignes supplémentaires.

```bash
bq \
  --project_id=gridscope-lucas-dev \
  --location=us-central1 \
  load \
  --source_format=PARQUET \
  --replace \
  'gridscope.eco2mix_consumption$20260820' \
  'gs://gridscope-lucas-dev-gridscope-data-dev/curated/eco2mix-national-tr/date=2026-08-20/consumption.parquet'
```

Les colonnes BigQuery sont physiquement `NULLABLE` parce que Parquet les expose ainsi. La règle fonctionnelle de non-nullité est vérifiée avant et après le chargement.

## 4. Contrôler la partition

```bash
bq \
  --project_id=gridscope-lucas-dev \
  --location=us-central1 \
  query \
  --use_legacy_sql=false \
  'SELECT
     COUNT(*) AS observation_count,
     COUNT(DISTINCT event_time_utc) AS distinct_event_times,
     COUNTIF(event_time_utc IS NULL) AS missing_event_time_count,
     COUNTIF(actual_consumption_mw IS NULL) AS missing_actual_count,
     COUNTIF(forecast_consumption_mw IS NULL) AS missing_forecast_count,
     MIN(event_time_utc) AS minimum_event_time_utc,
     MAX(event_time_utc) AS maximum_event_time_utc
   FROM `gridscope-lucas-dev.gridscope.eco2mix_consumption`
   WHERE DATE(event_time_utc) = DATE "2026-08-20"'
```

Résultat attendu :

```text
observation_count             96
distinct_event_times          96
missing_event_time_count       0
missing_actual_count           0
missing_forecast_count         0
minimum_event_time_utc         2026-08-20 00:00:00 UTC
maximum_event_time_utc         2026-08-20 23:45:00 UTC
```

## 5. Vérifier l'idempotence

Relancer la commande `bq load --replace`, puis vérifier :

```sql
SELECT
  COUNT(*) AS observation_count,
  COUNT(*) - COUNT(DISTINCT event_time_utc) AS duplicate_count
FROM `gridscope-lucas-dev.gridscope.eco2mix_consumption`
WHERE DATE(event_time_utc) = DATE "2026-08-20";
```

Le résultat doit rester :

```text
observation_count  96
duplicate_count     0
```

## Résultat vérifié le 22 août 2026

- deux chargements successifs de la partition `20260820` ont réussi ;
- la table contient 96 observations et 96 timestamps distincts ;
- aucune valeur contrôlée n'est manquante ;
- aucun doublon n'a été créé ;
- Cloud Storage contient le Parquet et son rapport qualité.
