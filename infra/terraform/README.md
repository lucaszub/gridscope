# Infrastructure GCP — fondation

Ce module prépare la fondation GridScope avant tout déploiement de pipeline :

- APIs GCP nécessaires ;
- bucket privé et versionné pour `raw/` et `curated/` ;
- dataset et table BigQuery partitionnée protégés contre la suppression ;
- dépôt Docker Artifact Registry ;
- comptes de service du pipeline et du futur ordonnanceur ;
- droits minimaux du pipeline sur le bucket et le dataset ;
- budget mensuel avec seuils à 50 %, 80 %, 100 % et 100 % prévisionnel.

Il ne crée pas encore Cloud Run Job, Cloud Scheduler ou Firebase Hosting. Ces ressources seront ajoutées après le chargement manuel réussi d'une journée.

## Prérequis manuels

Le projet GCP et son lien avec un compte de facturation constituent le bootstrap. Ils sont créés manuellement afin d'éviter de mélanger les permissions d'organisation et l'infrastructure GridScope.

Il faut connaître :

- un identifiant de projet GCP unique ;
- l'identifiant du compte de facturation ;
- le compte Google qui recevra les alertes de budget.

Ne pas utiliser le compte de service éventuellement actif sur une machine de développement. Pour une première configuration locale, s'authentifier avec son compte Google :

```bash
gcloud auth login
gcloud auth application-default login
gcloud config set project PROJECT_ID
```

Vérifier l'identité avant chaque plan :

```bash
gcloud auth list
gcloud config list
```

## Configuration

Copier l'exemple, puis remplacer toutes les valeurs :

```bash
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars
```

`terraform.tfvars` est ignoré par Git. L'identifiant de facturation est marqué sensible dans Terraform et ne doit apparaître ni dans un commit, ni dans les logs partagés.

La région par défaut est `us-central1`, conformément à l'ADR-0001. Le bucket et le dataset BigQuery sont colocalisés dans cette région.

## Première vérification

Terraform ou OpenTofu doit être installé avant de poursuivre. Exécuter ensuite :

```bash
terraform init
terraform fmt -check -recursive
terraform validate
terraform plan -out=foundation.tfplan
terraform show foundation.tfplan
```

Ne pas exécuter `terraform apply` avant d'avoir vérifié :

- le projet ciblé ;
- le compte utilisé ;
- le compte de facturation ;
- la région ;
- le montant du budget dans la devise du compte de facturation ;
- l'adresse qui recevra les alertes de budget ;
- la liste exacte des ressources du plan.

Le fichier `foundation.tfplan` est local et ignoré. Après validation humaine du plan :

```bash
terraform apply foundation.tfplan
```

## Ressources attendues

Le premier plan doit proposer approximativement :

```text
APIs GCP
  ├── BigQuery
  ├── Cloud Storage
  ├── Artifact Registry
  ├── Cloud Run
  ├── Billing Budgets
  ├── Logging et Monitoring
  └── IAM Credentials et STS

Stockage
  └── PROJECT_ID-gridscope-data-dev

BigQuery
  └── PROJECT_ID.gridscope
      ├── eco2mix_consumption, partitionnée sur event_time_utc
      └── eco2mix_raw, objets JSON complets partitionnés sur requested_date_utc

Artifact Registry
  └── us-central1-docker.pkg.dev/PROJECT_ID/gridscope

Comptes de service
  ├── gridscope-pipeline@PROJECT_ID.iam.gserviceaccount.com
  └── gridscope-scheduler@PROJECT_ID.iam.gserviceaccount.com

Garde-fou
  └── budget mensuel GridScope dev
```

## Protections

- Le bucket refuse l'accès public et `force_destroy` est désactivé.
- Le versionnement du bucket est actif ; les anciennes versions sont supprimées après 90 jours en conservant la plus récente.
- Le dataset refuse la suppression via Terraform.
- Le schéma BigQuery accepte la nullabilité physique de Parquet ; les contrôles qualité imposent la présence des valeurs avant chargement et publication.
- Le compte du pipeline peut modifier les objets du bucket, lancer des jobs BigQuery et écrire dans le seul dataset GridScope.
- Le compte du Scheduler ne possède encore aucune permission : son droit d'invocation sera ajouté en même temps que le Cloud Run Job ciblé.
- Les APIs restent actives si le module Terraform est retiré afin de ne pas interrompre accidentellement d'autres ressources du projet.

## État Terraform

Cette première tranche utilise un état local, ignoré par Git. Avant un travail à plusieurs ou une exécution CI, déplacer l'état dans un bucket dédié avec versionnement et accès restreint. Ne jamais stocker un fichier `*.tfstate` dans Git : il peut contenir des informations sensibles.

## Étape suivante

Après un `apply` contrôlé, la démonstration attendue est volontairement manuelle :

1. envoyer un Parquet validé dans `curated/` ;
2. créer une table BigQuery partitionnée ;
3. charger exactement une journée ;
4. vérifier les 96 observations ;
5. rejouer le chargement sans créer de doublon.

Cloud Run et Scheduler ne sont ajoutés qu'après cette validation.
