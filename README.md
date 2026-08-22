# GridScope

GridScope commence par une tranche locale et reproductible des données électriques françaises : une journée UTC éCO2mix complète, archivée avec toutes les colonnes reçues, puis une sélection de consommation normalisée en Parquet et explorée avec DuckDB UI.

## Prérequis

- Linux avec Python 3.12 ou supérieur ;
- [`uv`](https://docs.astral.sh/uv/) ;
- une connexion internet pour l'installation, la première ingestion et le téléchargement initial de l'extension DuckDB UI.

## Démarrage

```bash
make install
make ingest DATE=2026-08-20
make transform DATE=2026-08-20
make explore
```

Ou pour exécuter ingestion et transformation ensemble :

```bash
make pipeline DATE=2026-08-20
```

`DATE` représente une journée **UTC**, de `00:00:00Z` inclus à la journée suivante exclue. Une journée ordinaire contient 96 observations de 15 minutes. Les archives déjà présentes sont réutilisées sans nouvel appel réseau.

`make explore` prépare `data/gridscope.duckdb`, détecte tous les Parquet de `data/curated/`, crée les vues puis lance l'interface sur [http://localhost:4213](http://localhost:4213).

Vues disponibles :

- `eco2mix_raw` : toutes les colonnes JSON reçues, sans projection codée en dur ;
- `eco2mix_consumption` : données normalisées ;
- `eco2mix_forecast_errors` : erreurs signées et absolues ;
- `eco2mix_data_quality` : couverture, valeurs manquantes et doublons.

Les requêtes prêtes à l'emploi se trouvent dans [`sql/explore.sql`](sql/explore.sql). Arrêter l'interface avec `Ctrl+C` dans le terminal.

## Zones de données

```text
data/
├── raw/        # réponses JSON complètes, originales et métadonnées d'ingestion
├── curated/    # Parquet normalisé
├── published/  # réservé aux futurs artefacts publics
└── gridscope.duckdb
```

Les données générées et la base locale sont ignorées par Git. Seules de petites fixtures stables sous `tests/fixtures/` peuvent être versionnées.

## Tests

```bash
make test
```

La source, le schéma, la licence, la pagination et les décisions temporelles sont détaillés dans [`docs/data-sources/eco2mix-national-tr.md`](docs/data-sources/eco2mix-national-tr.md).
