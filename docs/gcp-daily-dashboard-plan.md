# Plan — Pipeline BigQuery et dashboard quotidien

**Statut :** Proposition

**Date :** 22 août 2026

**Objectif :** publier chaque jour une journée UTC éCO2mix validée dans BigQuery et mettre à jour automatiquement le dashboard public de GridScope.

Ce document décrit la cible et l'ordre de mise en œuvre. Il ne remplace pas l'ADR-0001 et n'autorise pas, à lui seul, la création de ressources payantes.

---

## 1. Résultat attendu

Chaque jour, GridScope doit :

1. récupérer la journée UTC précédente depuis ODRÉ ;
2. conserver la réponse brute et ses métadonnées ;
3. produire le Parquet normalisé ;
4. exécuter les contrôles de qualité ;
5. charger la journée dans BigQuery sans créer de doublon ;
6. générer un petit fichier JSON destiné au dashboard ;
7. conserver la dernière publication valide si le nouveau traitement échoue.

Le dashboard doit afficher la date et l'heure de sa dernière mise à jour. Le navigateur ne doit ni accéder directement à BigQuery, ni contenir de secret ou d'identifiant privilégié.

---

## 2. Architecture cible

```mermaid
flowchart TD
    scheduler[Cloud Scheduler<br/>Déclenchement quotidien] --> job[Cloud Run Job<br/>Pipeline Python GridScope]
    odre[API publique ODRÉ / RTE] --> job

    job --> raw[Cloud Storage<br/>raw JSON immuable]
    job --> curated[Cloud Storage<br/>curated Parquet]
    curated --> bq[BigQuery<br/>staging et mart]
    bq --> publisher[Génération du bundle public]
    publisher --> published[Cloud Storage<br/>published/dashboard/latest.json]

    published --> dashboard[Dashboard statique<br/>Firebase Hosting]
    github[GitHub Actions<br/>déploiement sans clé persistante] --> registry[Artifact Registry]
    registry --> job
    github --> dashboard

    job --> logs[Cloud Logging et Monitoring]
```

Version linéaire du flux quotidien :

```text
02:00 UTC
   │
   ▼
Cloud Scheduler
   │ déclenche
   ▼
Cloud Run Job
   │ récupère J-1
   ▼
API ODRÉ ──> GCS raw ──> GCS curated ──> BigQuery
                                              │
                                              ▼
                                    dashboard/latest.json
                                              │
                                              ▼
                                      Dashboard public
```

Le choix de traiter `J-1` évite de publier une journée encore incomplète. Par exemple, l'exécution du 21 août à 02:00 UTC traite la période du 20 août `00:00:00Z` inclus au 21 août `00:00:00Z` exclu.

---

## 3. Responsabilité de chaque service

### Cloud Scheduler — le réveil

Cloud Scheduler déclenche une exécution par jour. Il ne télécharge, ne transforme et ne stocke aucune donnée.

Configuration initiale proposée :

- fréquence : une fois par jour ;
- horaire : `02:00 UTC` ;
- cible : le Cloud Run Job quotidien ;
- identité : un compte de service autorisé uniquement à invoquer ce job.

### Cloud Run Job — le moteur

Cloud Run Job exécute une image conteneur contenant le pipeline Python GridScope. Le job reçoit la date à traiter, exécute le pipeline, publie les résultats, puis s'arrête.

Il porte les responsabilités suivantes :

- calculer la date UTC précédente si aucune date n'est fournie ;
- appeler l'API ODRÉ avec des limites et erreurs explicites ;
- écrire les archives raw et curated dans Cloud Storage ;
- lancer les contrôles de qualité ;
- charger ou remplacer la partition BigQuery correspondante ;
- générer le bundle public seulement après validation ;
- produire des logs structurés et un statut d'exécution exploitable.

Le conteneur doit rester exécutable localement pour préserver la reproductibilité.

### Cloud Storage — les fichiers et la provenance

Le bucket conserve trois zones :

```text
gs://<bucket-gridscope>/
├── raw/
│   └── odre/eco2mix-national-tr/date=2026-08-20/
│       ├── page-000.json
│       └── metadata.json
├── curated/
│   └── eco2mix_consumption/date=2026-08-20/
│       ├── data.parquet
│       └── quality.json
└── published/
    └── dashboard/
        ├── latest.json
        └── days/
            └── 2026-08-20.json
```

- `raw` conserve les octets reçus, la requête, le schéma observé et le checksum ;
- `curated` contient les données normalisées et les résultats de qualité ;
- `published` contient uniquement les petits artefacts destinés au public.

Les zones raw et curated restent privées. Seuls les objets nécessaires au dashboard sont publiés, avec une politique CORS et de cache explicite.

### BigQuery — le stockage analytique

Le premier dataset contient deux tables :

```text
<project>.gridscope
├── staging_eco2mix_consumption
└── mart_daily_consumption
```

`staging_eco2mix_consumption` reçoit les observations normalisées :

| Colonne | Type BigQuery | Description |
|---|---|---|
| `event_time_utc` | `TIMESTAMP` | Instant de mesure normalisé en UTC |
| `event_time_local` | `TIMESTAMP` | Instant source ; l'heure civile `Europe/Paris` est dérivée dans le mart |
| `actual_consumption_mw` | `INT64` | Consommation observée en MW |
| `forecast_consumption_mw` | `INT64` | Prévision J en MW |
| `forecast_error_mw` | `INT64` | Prévision moins observation |
| `source` | `STRING` | Identifiant de la source |
| `ingested_at_utc` | `TIMESTAMP` | Instant de récupération |

La table est partitionnée par date UTC dérivée de `event_time_utc`. Une relance remplace uniquement la partition concernée afin de rester idempotente.

`mart_daily_consumption` fournit les résultats nécessaires à la publication : couverture, valeurs manquantes, doublons, minimum, maximum, moyenne et séries du jour.

Le bucket Cloud Storage et le dataset BigQuery doivent être dans des localisations compatibles. Les requêtes doivent toujours filtrer les partitions et utiliser un maximum d'octets traités.

### Firebase Hosting — l'interface publique

Firebase Hosting sert le HTML, le CSS et le JavaScript du dashboard. Le code du site est déployé seulement lorsqu'il change.

Les données ne nécessitent pas un nouveau déploiement du site : le JavaScript charge `published/dashboard/latest.json` à l'ouverture de la page.

```text
Changement du code du dashboard ──> nouveau déploiement Firebase

Nouvelle journée de données ──────> remplacement de latest.json
```

### Artifact Registry et GitHub Actions — le déploiement

Artifact Registry conserve l'image du pipeline. GitHub Actions construit et déploie cette image après validation de la CI.

L'authentification utilise Workload Identity Federation. Aucune clé de service JSON longue durée n'est ajoutée au dépôt ou aux secrets de développement locaux.

### Cloud Logging et Monitoring — l'exploitation

Chaque exécution doit fournir au minimum :

- date demandée ;
- nombre de pages et d'observations reçues ;
- chemins GCS produits ;
- partition BigQuery chargée ;
- résultats des contrôles de qualité ;
- statut de publication ;
- durée totale ;
- message d'erreur exploitable en cas d'échec.

Une alerte signale l'échec du job quotidien. Le dashboard continue alors à servir la dernière journée valide.

---

## 4. Contrat du dashboard

Le navigateur consomme un fichier borné et versionné :

```json
{
  "schema_version": "1.0",
  "date_utc": "2026-08-20",
  "generated_at_utc": "2026-08-21T02:04:12Z",
  "source": "RTE — données éCO2mix diffusées par ODRÉ",
  "quality": {
    "status": "valid",
    "observation_count": 96,
    "missing_count": 0,
    "duplicate_count": 0
  },
  "latest": {
    "actual_consumption_mw": 38540,
    "forecast_consumption_mw": 38200,
    "forecast_error_mw": -340
  },
  "series": [
    {
      "event_time_utc": "2026-08-20T00:00:00Z",
      "actual_consumption_mw": 38540,
      "forecast_consumption_mw": 38200
    }
  ]
}
```

Le fichier `latest.json` n'est remplacé qu'après la réussite de toutes les étapes. La publication doit être atomique du point de vue du lecteur : un utilisateur voit soit l'ancienne version complète, soit la nouvelle version complète.

Le dashboard doit gérer quatre états :

1. chargement ;
2. données disponibles ;
3. données anciennes avec dernière mise à jour visible ;
4. fichier indisponible avec message explicite.

---

## 5. Flux quotidien détaillé

```mermaid
sequenceDiagram
    participant S as Cloud Scheduler
    participant J as Cloud Run Job
    participant O as API ODRÉ
    participant G as Cloud Storage
    participant B as BigQuery
    participant D as Dashboard

    S->>J: Déclencher le traitement de J-1
    J->>O: Télécharger la journée UTC
    O-->>J: Pages JSON
    J->>G: Archiver raw + métadonnées
    J->>J: Normaliser et contrôler
    J->>G: Écrire Parquet + qualité

    alt qualité valide
        J->>B: Remplacer la partition du jour
        J->>B: Calculer le mart publié
        B-->>J: Résultats bornés
        J->>G: Écrire days/YYYY-MM-DD.json
        J->>G: Remplacer latest.json
        D->>G: Lire latest.json
        G-->>D: Dernière journée valide
    else qualité invalide
        J->>J: Journaliser l'échec et alerter
        Note over G,D: latest.json reste inchangé
    end
```

---

## 6. Ordre de mise en œuvre

Le travail commence seulement après validation explicite de la tranche locale Sprint 1. Chaque tâche doit rester démontrable en 2 à 8 heures.

### Phase 1 — Certifier le pipeline local

| Tâche | Effort | Dépend de | Terminé lorsque |
|---|---:|---|---|
| Rejouer trois journées UTC distinctes | 3 h | pipeline actuel | chaque journée est complète ou produit une erreur explicite |
| Vérifier l'idempotence et les checksums | 3 h | rejeu | une relance ne crée pas de doublon et ne modifie pas silencieusement le raw |
| Figer le contrat du bundle dashboard | 3 h | contrôles qualité | schéma JSON versionné et testé |

### Phase 2 — Charger manuellement une journée dans BigQuery

| Tâche | Effort | Dépend de | Terminé lorsque |
|---|---:|---|---|
| Créer le projet GCP, le budget et les alertes | 3 h | validation Sprint 1 | budget et notifications sont actifs |
| Déclarer bucket, dataset et IAM avec Terraform/OpenTofu | 6 h | projet GCP | le plan est reproductible et à privilège minimal |
| Charger un Parquet dans une table partitionnée | 4 h | infrastructure | 96 observations sont requêtables dans la bonne partition |
| Rejouer le chargement de la même journée | 2 h | premier chargement | la partition reste sans doublon |

Cette phase est le premier jalon cloud. Elle reste manuelle : aucun ordonnanceur n'est ajouté avant que le stockage et le chargement soient compris et vérifiés.

### Phase 3 — Exécuter le pipeline dans Cloud Run

| Tâche | Effort | Dépend de | Terminé lorsque |
|---|---:|---|---|
| Adapter les entrées/sorties au stockage local ou GCS | 6 h | chargement manuel | le même cœur de pipeline fonctionne avec les deux stockages |
| Créer et tester l'image du pipeline | 3 h | adaptation GCS | l'image traite une fixture localement |
| Déployer un Cloud Run Job | 4 h | image | une exécution manuelle produit raw, curated et BigQuery |
| Ajouter logs structurés et alerte d'échec | 3 h | job | un échec volontaire est visible et signalé |

### Phase 4 — Automatiser l'exécution quotidienne

| Tâche | Effort | Dépend de | Terminé lorsque |
|---|---:|---|---|
| Ajouter le calcul sûr de `J-1` | 2 h | Cloud Run Job | date et période UTC sont testées |
| Configurer Cloud Scheduler et son IAM | 3 h | calcul de date | le Scheduler peut uniquement déclencher le job |
| Observer deux exécutions successives | 2 h réparties | Scheduler | deux journées sont chargées sans doublon |

### Phase 5 — Publier le dashboard

| Tâche | Effort | Dépend de | Terminé lorsque |
|---|---:|---|---|
| Générer les fichiers `days/*.json` et `latest.json` | 4 h | mart BigQuery | bundle conforme au contrat et publication conditionnée par la qualité |
| Connecter la maquette au bundle JSON | 5 h | bundle | valeurs, graphique, qualité et provenance viennent du fichier publié |
| Configurer Firebase Hosting | 3 h | dashboard | une URL HTTPS publique sert le dashboard |
| Tester le dernier succès et l'échec quotidien | 3 h | publication complète | un échec conserve la dernière journée valide et affiche sa date |

Effort probable total : **47 heures**, avec une marge de 25 %, soit environ **59 heures** pour une personne découvrant les services GCP.

---

## 7. Dépendances et chemin critique

```mermaid
flowchart LR
    local[Pipeline local certifié] --> infra[Budget, GCS, BigQuery et IAM]
    infra --> manual[Chargement manuel d'une journée]
    manual --> container[Conteneur Cloud Run]
    container --> scheduled[Exécution quotidienne]
    scheduled --> bundle[Bundle JSON publié]
    bundle --> ui[Dashboard connecté]
```

Le chemin critique ne passe pas par le design du dashboard : la maquette existe déjà. Le principal risque se trouve dans la conservation de la provenance, l'idempotence des partitions BigQuery et la publication conditionnée par la qualité.

---

## 8. Sécurité et coûts

- Créer un budget et des alertes avant les ressources de traitement.
- Ne jamais créer ou committer de clé de service JSON.
- Utiliser des comptes distincts pour le Scheduler, le job et la CI.
- Donner au job uniquement les permissions nécessaires sur ses préfixes GCS et ses tables BigQuery.
- Garder raw et curated privés.
- Ne rendre publics que les bundles bornés de `published/dashboard/`.
- Partitionner BigQuery et imposer des filtres de partition.
- Définir une limite d'octets traités pour les requêtes du pipeline.
- Garder Cloud Run sans instance minimale et avec une durée, une mémoire et des retries bornés.
- Ne pas introduire Pub/Sub, Dataflow, Composer, GKE ou une API dynamique pour cette tranche.

---

## 9. Risques principaux

| Risque | Impact | Réponse prévue |
|---|---|---|
| Publication d'une journée incomplète | Dashboard trompeur | traiter `J-1` et exiger 96 points pour une journée ordinaire |
| Relance créant des doublons | Analyses incorrectes | remplacer la partition du jour et tester l'idempotence |
| Modification silencieuse du raw | Provenance perdue | archive immuable, checksum et métadonnées |
| Coût BigQuery inattendu | Dépassement du budget | partitions, requêtes bornées, estimation et alertes |
| Secret exposé dans le frontend | Incident de sécurité | dashboard alimenté par JSON public, jamais par BigQuery directement |
| Échec du job quotidien | Données périmées | alerte et conservation du dernier `latest.json` valide |
| Schéma source modifié | Pipeline cassé ou données erronées | tests de contrat et arrêt avant publication |

---

## 10. Définition de terminé

La première version quotidienne est terminée lorsque :

- une commande locale et le Cloud Run Job utilisent le même cœur de pipeline ;
- trois journées consécutives sont présentes dans raw, curated et BigQuery ;
- chaque partition peut être rejouée sans doublon ;
- le dashboard affiche uniquement des valeurs issues du bundle publié ;
- la source, la période, l'heure de génération et la qualité sont visibles ;
- deux exécutions planifiées successives réussissent ;
- un échec volontaire déclenche une alerte sans remplacer `latest.json` ;
- aucun secret ou artefact local n'est ajouté au dépôt ;
- les garde-fous de coût et les permissions IAM sont documentés et testés.

---

## 11. Première tâche recommandée

Avant de créer une ressource GCP, ouvrir une issue unique :

> **Certifier trois journées UTC et figer le contrat `dashboard.json`.**

Cette issue doit produire :

- trois exécutions locales reproductibles ;
- les résultats des contrôles de qualité ;
- un schéma JSON versionné ;
- un test générant le bundle depuis les données curated ;
- un exemple que la maquette peut charger localement.

La tâche suivante pourra alors être limitée à un résultat très simple : charger manuellement un seul Parquet validé dans une seule table BigQuery partitionnée.

---

## Références

- [ADR-0001 — Google Cloud comme plateforme principale](adr/0001-gcp-platform.md)
- [Spécification GridScope](gridscope-spec.md)
- [Roadmap GridScope](gridscope-roadmap.md)
- [Planifier l'exécution d'un Cloud Run Job](https://cloud.google.com/run/docs/execute/jobs-on-schedule)
- [Charger des données Parquet depuis Cloud Storage vers BigQuery](https://cloud.google.com/bigquery/docs/loading-data-cloud-storage-parquet)
- [Démarrer avec Firebase Hosting](https://firebase.google.com/docs/hosting/quickstart)
