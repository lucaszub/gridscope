# ADR-0001 — Google Cloud comme plateforme principale

**Statut :** Accepté

**Date :** 20 août 2026
**Décideur :** Mainteneur de GridScope

## Contexte

GridScope est un observatoire public de l'énergie et un side project destiné à développer des compétences approfondies en data engineering et analytics. Il doit ingérer des données publiques, conserver leur historique, produire des tables analytiques, entraîner et évaluer des modèles, publier des analyses reproductibles et rester financièrement soutenable pour une personne seule.

Les plateformes considérées étaient Cloudflare, AWS, Google Cloud, Azure et un VPS auto-administré.

Cloudflare optimise très bien la diffusion statique à faible coût, mais n'offre pas à lui seul le parcours data engineering recherché. AWS possède l'écosystème le plus large, au prix d'une surface opérationnelle et IAM plus importante. Azure est particulièrement pertinent dans un environnement Microsoft. Google Cloud propose un parcours cohérent autour de Cloud Storage, BigQuery et Cloud Run, suffisamment riche pour le projet tout en restant serverless.

## Décision

Google Cloud Platform est la plateforme principale de GridScope.

La première architecture utilise :

- **Firebase Hosting** pour le portail Astro, le blog et les petits bundles de données liés aux articles ;
- **Cloud Storage** pour les zones raw, curated et published ainsi que les fichiers Parquet, PMTiles et artefacts de modèles ;
- **BigQuery** pour les tables analytiques, les marts publics, les contrôles SQL et les requêtes exploratoires ;
- **Cloud Run Jobs** pour l'ingestion, les transformations Python, les backfills, les prévisions et les simulations ;
- **Cloud Run service** pour les routes API qui ne peuvent pas être statiques ;
- **Cloud Scheduler** pour les déclenchements planifiés ;
- **Artifact Registry** pour les images de conteneurs ;
- **Secret Manager** pour les secrets d'accès aux sources ;
- **Cloud Logging et Cloud Monitoring** pour les journaux, métriques et alertes ;
- **GitHub Actions avec Workload Identity Federation** pour la CI/CD sans clé de service longue durée ;
- **Terraform ou OpenTofu** pour provisionner l'infrastructure.

Pub/Sub, Dataflow, Composer, Dataproc, Kubernetes et Vertex AI ne sont pas introduits au départ. Ils nécessitent un cas d'usage et une mesure démontrant que Cloud Run Jobs et BigQuery ne suffisent plus.

## Architecture retenue

```text
Sources publiques
      │
      ▼
Cloud Scheduler ──> Cloud Run Jobs
                         │
           ┌─────────────┼──────────────┐
           ▼             ▼              ▼
      GCS raw       GCS curated      BigQuery staging
      immuable      Parquet          + quality checks
           │             │              │
           └─────────────┼──────────────┘
                         ▼
                 BigQuery marts
                         │
            ┌────────────┴────────────┐
            ▼                         ▼
      GCS published              Cloud Run API
      JSON/Parquet/PMTiles       requêtes bornées
            │                         │
            └────────────┬────────────┘
                         ▼
             Firebase Hosting + Astro
             analyses publiques + blog
```

## Localisation initiale

Les données initiales sont publiques et ne contiennent pas de données personnelles. Les ressources de calcul et de stockage peuvent donc démarrer en `us-central1` afin de profiter au mieux des free tiers actuels et de garder les services colocalisés. Le portail est distribué par le CDN de Firebase Hosting.

Une migration vers une région européenne devra être réévaluée si GridScope traite ultérieurement des données personnelles, des données sous contrainte de résidence, ou si un besoin commercial l'impose.

## Contraintes financières

- BigQuery fonctionne en mode on-demand avec quotas de requêtes et estimation préalable des octets traités.
- Les tables sont partitionnées par date et clusterisées selon les dimensions fréquemment filtrées.
- Les requêtes publiques ne reçoivent jamais du SQL arbitraire.
- Cloud Run conserve `min-instances=0`, un maximum d'instances faible, une mémoire bornée et un timeout explicite.
- Cloud Scheduler reste d'abord limité à trois jobs regroupant plusieurs tâches.
- Cloud Storage applique versionnement sélectif et règles de cycle de vie.
- Firebase Hosting ne contient que le site et les petits bundles ; les gros artefacts restent dans Cloud Storage.
- Dataflow, Composer, GKE et les instances toujours actives sont interdits avant décision d'architecture dédiée.
- Les alertes de budget sont obligatoires mais ne sont pas considérées comme un plafond de dépense.

## Alternatives rejetées

### Cloudflare

Excellent pour Pages/R2/Workers et l'egress gratuit. Rejeté comme plateforme principale parce que l'objectif prioritaire est désormais l'apprentissage de l'analytics et de la data platform. Il reste une option future de CDN ou de réplication, mais ne doit pas être ajouté sans bénéfice mesuré.

### AWS

Architecture très complète autour de S3, Athena, Glue, Lambda/ECS, Step Functions et CloudFront. Rejetée pour M0 afin de réduire la surface de services et concentrer l'apprentissage sur les pipelines et l'analytique. Une comparaison GCP/AWS pourra devenir un article ultérieur.

### Azure

Solution solide autour de Blob Storage, Functions, Container Apps et Fabric/Synapse. Rejetée en l'absence de contrainte Microsoft spécifique.

### VPS

Coût prévisible et contrôle maximal. Rejeté pour le départ car il déplacerait trop de temps vers les mises à jour, sauvegardes, certificats et opérations système.

## Conséquences positives

- apprentissage direct de BigQuery, Cloud Run et IAM GCP ;
- calcul et stockage découplés ;
- montée à l'échelle sans cluster permanent ;
- architecture crédible pour un portfolio data engineering ;
- parcours local reproductible grâce aux conteneurs, Parquet et dbt-core ;
- analyses publiques alimentées par les mêmes tables certifiées.

## Conséquences négatives

- compte de facturation requis pour plusieurs services ;
- alertes de budget sans arrêt automatique garanti ;
- risque de coût BigQuery si les requêtes sont mal bornées ;
- frais de trafic possibles pour les gros téléchargements publics ;
- dépendance aux concepts IAM, projets, régions et quotas GCP ;
- Firebase Hosting gratuit limité en transfert mensuel.

## Critères de réévaluation

La décision sera revue si l'une de ces conditions persiste pendant deux mois :

- coût GCP supérieur à 20 € par mois ;
- plus de 100 Go mensuels servis au public ;
- besoin d'une base transactionnelle ou d'un flux temps réel important ;
- pipelines dépassant régulièrement les limites de Cloud Run Jobs ;
- obligation de résidence européenne ;
- BigQuery ne respecte plus les objectifs de coût ou de latence ;
- temps d'exploitation supérieur à 20 % du temps consacré au projet.
