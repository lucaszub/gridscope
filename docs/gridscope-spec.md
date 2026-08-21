# GridScope — Spécification produit et technique

**Statut :** Draft v0.1

**Date :** 20 août 2026

**Nature :** Side project open source, data-first

**Horizon :** 12 à 18 mois, développé par une personne avec l'assistance de Codex
**Périmètre initial :** France métropolitaine, puis Europe interconnectée

---

## 1. Résumé

GridScope est un observatoire public de l'énergie qui ingère, historise, normalise et met en relation des données ouvertes sur l'électricité, la météo, le climat, les infrastructures et l'économie.

Elle permet à toute personne, sans compte, d'observer le système électrique, de consulter des analyses éditorialisées, de rejouer son passé, de prévoir son évolution et de simuler des scénarios tels qu'une vague de froid, l'indisponibilité d'une centrale, l'ajout de capacités renouvelables, l'installation d'une batterie ou l'arrivée d'une nouvelle charge industrielle.

Le produit n'est pas un chatbot et ne dépend pas d'un LLM à l'exécution. Les modèles génératifs peuvent être utilisés pendant le développement, mais les résultats exposés par GridScope doivent provenir de données traçables, d'algorithmes déterministes, de modèles statistiques ou de modèles de machine learning évalués.

### Vision

Construire un « terminal de l'énergie » européen qui réunisse dans une même interface :

- observation temps réel ;
- exploration historique ;
- cartographie géospatiale ;
- prévisions probabilistes ;
- simulation de scénarios ;
- optimisation ;
- API et exports reproductibles.
- analyses publiques partageables et indexables ;
- journal de construction documentant les choix, erreurs et apprentissages.

### Proposition de valeur

Les données énergétiques européennes sont riches mais fragmentées entre de nombreux opérateurs, formats, granularités et calendriers de publication. GridScope transforme ces sources hétérogènes en un modèle cohérent, documenté, interrogeable et exploitable pour la décision.

---

## 2. Utilisateurs visés

### Utilisateurs prioritaires

1. **Analyste énergie** : explore des événements, construit des indicateurs et exporte les données.
2. **Consultant énergétique** : produit rapidement une analyse de marché ou de territoire.
3. **Développeur renouvelable** : évalue une zone, sa production potentielle et ses contraintes.
4. **Acheteur industriel d'énergie** : analyse l'exposition d'un site aux prix et aux tensions.
5. **Chercheur ou journaliste** : vérifie une affirmation avec un historique reproductible.

### Utilisateurs secondaires

- collectivités ;
- investisseurs en infrastructures ;
- opérateurs de batteries ou de flottes électriques ;
- étudiants ;
- développeurs utilisant l'API.

---

## 3. Principes produit

1. **Data-first** : toute fonctionnalité commence par une source, une définition et une mesure de qualité.
2. **Traçabilité** : chaque valeur dérivée conserve sa source, sa version et sa date d'ingestion.
3. **Reproductibilité** : une analyse peut être rejouée avec le même snapshot de données et la même version de modèle.
4. **Incertitude visible** : les prévisions présentent des intervalles et non une fausse précision.
5. **Explicabilité** : les simulations exposent hypothèses, contraintes et formules.
6. **Temps réel sans sacrifier l'historique** : les données récentes et les corrections tardives sont toutes deux conservées.
7. **Progression verticale** : terminer un parcours France complet avant d'ajouter de nombreux pays.
8. **Open source par défaut** : le produit doit pouvoir fonctionner localement sans service propriétaire obligatoire.
9. **Public par défaut** : lecture, exploration et téléchargement ne nécessitent aucun compte.
10. **Publication reproductible** : une analyse publiée référence son snapshot, son code et sa méthodologie.
11. **Static-first** : pré-calculer et distribuer par CDN tout ce qui ne nécessite pas un serveur dynamique.

---

## 4. Objectifs et non-objectifs

### Objectifs

- Unifier au minimum cinq familles de données énergétiques et contextuelles.
- Afficher la situation électrique française avec un retard cible inférieur à 15 minutes lorsque les sources le permettent.
- Rejouer n'importe quelle période historique ingérée.
- Produire une prévision de consommation France à J+1 et J+7 avec backtesting.
- Produire une prévision solaire et éolienne avec intervalles d'incertitude.
- Simuler des scénarios simples de modification de l'offre et de la demande.
- Exposer les données normalisées par API documentée.
- Publier des analyses publiques avec URL stable, graphiques interactifs et données téléchargeables.
- Maintenir un blog technique lié aux évolutions réelles du projet.
- Étendre l'architecture à plusieurs pays sans réécriture fondamentale.

### Non-objectifs initiaux

- Piloter physiquement le réseau ou des équipements.
- Exécuter des transactions sur les marchés de l'énergie.
- Fournir des conseils financiers garantis.
- Reconstituer précisément le réseau électrique basse tension.
- Remplacer les outils opérationnels des gestionnaires de réseau.
- Prédire les prix avant que les données et méthodes de validation soient suffisamment solides.
- Construire une architecture Kubernetes avant que la charge réelle le justifie.

---

## 5. Sources de données initiales

| Source | Données | Fréquence cible | Usage |
|---|---|---:|---|
| RTE | consommation, prévisions, production, échanges | quasi temps réel à journalier | vue France et prévisions |
| Enedis Open Data | consommation agrégée par profil, puissance et activité | trimestriel / historique | profils sectoriels |
| Eurostat | prix, bilans énergétiques, économie, industrie | mensuel à annuel | comparaison européenne |
| Copernicus ERA5 | température, vent, rayonnement, précipitations | horaire historique | entraînement et normalisation météo |
| Open-Meteo | prévisions et historique météo simplifié | horaire | prototype et prévision opérationnelle |
| GISCO | limites administratives NUTS | versionné | cartographie européenne |
| JRC Energy & Industry Geography Lab | infrastructures énergie et industrie | selon publication | analyse géographique |

### Exigences pour chaque connecteur

Chaque source doit posséder :

- une fiche de catalogue ;
- l'URL officielle ;
- la licence et les obligations d'attribution ;
- la granularité spatiale et temporelle ;
- le fuseau horaire ;
- l'unité native ;
- la politique de révision connue ;
- un schéma versionné ;
- des tests de contrat ;
- une stratégie de reprise et de backfill ;
- des indicateurs de fraîcheur, complétude et validité.

---

## 6. Fonctionnalités

### F1 — Catalogue de données

Le catalogue expose les jeux disponibles, leur couverture, leur fraîcheur, leur licence, leurs unités et leur qualité.

**Critères d'acceptation :**

- chaque série affichée possède une source consultable ;
- les périodes manquantes sont visibles ;
- le statut du dernier pipeline est disponible ;
- l'utilisateur peut télécharger les métadonnées.

### F2 — Terminal temps réel France

Vue synthétique de la consommation, de la production par filière, des imports/exports et des écarts par rapport aux prévisions.

**Critères d'acceptation :**

- rafraîchissement automatique ;
- affichage de l'heure de mesure et de l'heure d'ingestion ;
- séparation claire entre mesure, estimation et prévision ;
- gestion explicite des données indisponibles ;
- vue accessible sur ordinateur et tablette.

### F3 — Explorateur historique

L'utilisateur sélectionne une période, plusieurs séries et une granularité. Il peut comparer, normaliser, annoter et exporter les données.

**Critères d'acceptation :**

- zoom de plusieurs années à une heure ;
- agrégations cohérentes avec les unités ;
- comparaison année sur année ;
- téléchargement CSV et Parquet ;
- URL partageable représentant la requête.

### F4 — Carte énergétique

Carte temporelle affichant régions, installations, capacités, production, demande, météo et indicateurs calculés.

**Critères d'acceptation :**

- animation temporelle ;
- sélection et comparaison de régions ;
- filtres par filière et infrastructure ;
- légende et unités toujours visibles ;
- rendu fluide de 50 000 entités géographiques sur une machine de développement raisonnable.

### F5 — Prévision de consommation

Prévision probabiliste France à 24 heures et 7 jours à partir de l'historique, du calendrier et de la météo.

**Critères d'acceptation :**

- baseline naïve obligatoire ;
- comparaison de chaque modèle à cette baseline ;
- aucun entraînement avec des données futures ;
- backtesting glissant ;
- métriques MAE, RMSE, MAPE/WMAPE et couverture des intervalles ;
- conservation de chaque prévision telle qu'elle était connue à son émission.

### F6 — Prévision renouvelable

Prévisions séparées pour le solaire et l'éolien, d'abord au niveau national puis régional.

**Critères d'acceptation :**

- capacité installée prise en compte ;
- météo issue d'un run de prévision réellement disponible à l'instant simulé ;
- absence de fuite temporelle dans le backtesting ;
- incertitude présentée par quantiles.

### F7 — Détection d'événements

Détection des changements et anomalies : consommation atypique, erreur de source, révision importante, indisponibilité ou divergence prévision/réalité.

**Critères d'acceptation :**

- distinction entre anomalie du système et anomalie de données ;
- score de sévérité ;
- justification calculable ;
- possibilité de confirmer ou rejeter un événement ;
- journal des décisions.

### F8 — Simulateur de scénarios

Le simulateur applique des modifications contrôlées à un scénario de référence.

**Variables initiales :**

- variation de température ;
- variation de demande ;
- ajout ou retrait de capacité solaire/éolienne ;
- indisponibilité d'une capacité pilotable ;
- modification des limites d'import/export ;
- ajout d'une batterie avec puissance, capacité et rendement.

**Sorties initiales :**

- équilibre offre-demande ;
- énergie importée/exportée ;
- énergie renouvelable écrêtée ;
- déficit non couvert théorique ;
- utilisation et cycles de batterie ;
- émissions estimées ;
- comparaison au scénario de référence.

**Limite obligatoire :** chaque résultat est présenté comme une simulation dépendant d'hypothèses, jamais comme une prévision opérationnelle garantie.

### F9 — Analyse d'implantation

Classement multicritère de régions pour une nouvelle charge industrielle.

**Entrées :** puissance, énergie annuelle, flexibilité, profil horaire, préférence bas carbone, contraintes géographiques et pondérations.

**Sorties :** score décomposé, carte, sensibilité aux pondérations et données sources.

### F10 — API publique

API de consultation pour séries, régions, installations, prévisions, scénarios et métadonnées.

**Critères d'acceptation :**

- OpenAPI à jour ;
- pagination et filtres temporels ;
- limites et erreurs documentées ;
- exemples Python et TypeScript ;
- versionnement de l'API ;
- clés d'API facultatives en local.

### F11 — Analyses publiques

GridScope publie des dossiers éditorialisés qui combinent texte, visualisations, cartes, méthodologie et jeux de données dérivés.

**Exemples :**

- anatomie d'une pointe de consommation hivernale ;
- effet d'une canicule sur la demande et le solaire ;
- dépendance de la France aux échanges pendant une indisponibilité nucléaire ;
- évolution de la variabilité éolienne sur cinq ans ;
- simulation d'une batterie de 1 GWh sur une semaine réelle.

**Critères d'acceptation :**

- lecture sans compte et sans JavaScript pour le contenu essentiel ;
- URL permanente avec titre, description, image sociale et données structurées ;
- graphiques interactifs améliorant une version statique déjà lisible ;
- date de publication et date de dernière mise à jour distinctes ;
- sources, licences, hypothèses, code et snapshot référencés ;
- téléchargement des données utilisées dans un format ouvert ;
- citation stable recommandée ;
- une reconstruction en CI produit le même résultat à tolérance numérique définie.

### F12 — Blog et journal de construction

Le blog documente à la fois le domaine énergétique et l'ingénierie du projet. Il sert de portfolio vivant et de support de transmission pendant la carrière de l'auteur.

**Catégories :**

- `analysis` : résultat énergétique fondé sur les données ;
- `engineering` : architecture, pipelines, performance et incidents ;
- `data-notes` : qualité, licences et particularités d'une source ;
- `model-notes` : prévisions, métriques et backtests ;
- `build-log` : avancées courtes, décisions et rétrospectives.

**Critères d'acceptation :**

- contenu Markdown/MDX versionné dans Git ;
- validation du front matter et des liens en CI ;
- flux RSS, sitemap et pages par thème ;
- graphiques réutilisables entre terminal et articles ;
- aucun CMS ou service payant requis ;
- chaque jalon important produit au moins un article de fond et un build log.

---

## 7. Architecture cible

L'architecture est conçue pour un side project public : aucun cluster permanent au départ, calcul déplacé vers les pipelines batch, résultats publiés sous forme de fichiers immuables et lecture distribuée par CDN.

La sélection de GCP et les alternatives étudiées sont documentées dans [ADR-0001 — Google Cloud comme plateforme principale](adr/0001-gcp-platform.md).

```text
RTE / Enedis / Eurostat / Copernicus / GISCO / JRC
                         │
                         ▼
                  Cloud Scheduler
                         │
                         ▼
                   Cloud Run Jobs
          Python / Polars / DuckDB / dbt-core
                         ▼
          ┌──────────────┼──────────────────┐
          ▼              ▼                  ▼
     GCS raw        GCS curated       BigQuery staging
     immuable       Parquet           + contrôles qualité
          │              │                  │
          └──────────────┼──────────────────┘
                         │
                         ▼
                   BigQuery marts
                         │
             ┌───────────┴────────────┐
             ▼                        ▼
       GCS published             Cloud Run API
       JSON/Parquet/PMTiles      requêtes bornées
             │                        │
             └───────────┬────────────┘
                         ▼
        Firebase Hosting + Astro + React islands
        Blog + analyses + terminal public
```

### Chemin d'une publication

```text
Pipeline validé
   ├── écrit un snapshot versionné dans Cloud Storage
   ├── produit un manifeste avec hash, sources et couverture
   ├── charge les tables certifiées dans BigQuery
   ├── calcule les agrégats utilisés par les graphiques
   ├── exécute les tests de qualité et de reproductibilité
   └── déclenche le build Astro
             │
             ▼
Article MDX + graphiques + données téléchargeables
             │
             ▼
Firebase Hosting/CDN → consultation publique sans compte
```

### Pourquoi cette architecture

- La majorité des lectures ne déclenche aucun serveur.
- Les traitements coûteux ont lieu une fois dans les pipelines, pas à chaque visite.
- BigQuery fournit un véritable entrepôt analytique serverless et un parcours d'apprentissage data engineering.
- Cloud Run Jobs exécute les connecteurs et modèles sous forme de conteneurs portables, sans machine permanente.
- Cloud Storage sépare les zones raw, curated et published.
- Les analyses restent accessibles même si l'API dynamique est indisponible.
- Un article et un dashboard consomment les mêmes artefacts versionnés.
- Firebase Hosting distribue le site et les petits bundles par CDN ; les gros téléchargements sont suivis séparément.

### Décisions d'architecture

- **Monorepo** pour garder les contrats synchronisés.
- **Astro** pour réunir pages publiques, blog, analyses et îlots React interactifs.
- **Static-first** : HTML, JSON, Parquet et tuiles pré-calculés avant toute API dynamique.
- **GitHub Actions avec Workload Identity Federation** pour la CI/CD sans clé GCP longue durée.
- **Firebase Hosting** pour le portail public et les bundles légers associés aux analyses.
- **Cloud Storage** pour les zones raw, curated et published ainsi que les artefacts volumineux.
- **BigQuery** comme entrepôt analytique principal, en mode on-demand, partitionné et clusterisé.
- **Cloud Run Jobs** pour l'ingestion, les transformations, les modèles et les simulations.
- **Cloud Run service** uniquement pour les requêtes dynamiques bornées qui ne peuvent pas être pré-calculées.
- **Cloud Scheduler** pour déclencher les pipelines, avec regroupement des tâches pour rester dans le free tier initial.
- **DuckDB local** pour développer et tester rapidement les transformations avant exécution BigQuery.
- **Docker Compose** pour reproduire localement les pipelines et leurs dépendances.
- **Terraform/OpenTofu** pour l'IAM, les buckets, datasets, jobs, services et budgets.
- **Pas de Pub/Sub, Dataflow, Composer, Dataproc, GKE ou Vertex AI au départ** ; leur ajout nécessite une mesure démontrant le besoin.
- **Stockage brut immuable** pour permettre la réinterprétation des sources.
- **Parquet** comme format analytique portable.
- **UTC en stockage**, fuseau local uniquement dans la présentation.
- **Unités explicites** dans le schéma ; aucune conversion implicite.
- **Identifiants stables** indépendants des libellés des fournisseurs.
- **As-of time** séparé de l'event time pour gérer les publications et révisions.

### Architecture d'évolution

| Niveau | Déclencheur | Évolution |
|---|---|---|
| Niveau 0 — local | développement | fichiers locaux, DuckDB, Astro |
| Niveau 1 — public gratuit | premières analyses | Firebase Hosting, GCS, BigQuery, Cloud Run Jobs |
| Niveau 2 — beta active | plus de pipelines et d'API | Workflows/Pub/Sub ciblés, API Cloud Run renforcée |
| Niveau 3 — données volumineuses | batchs ou flux dépassant Cloud Run | Dataflow ou Dataproc après benchmark |
| Niveau 4 — forte audience | SLO et charge mesurée | cache/CDN dédié, réplication et autoscaling borné |

Chaque passage de niveau doit être justifié par une métrique : durée de pipeline, volume, fréquence, latence, disponibilité ou coût. L'ambition porte sur la qualité du système, pas sur le nombre de services déployés.

---

## 8. Modèle de données conceptuel

### Entités principales

- `data_source` : fournisseur, licence, méthode d'accès ;
- `dataset` : jeu logique et version de schéma ;
- `ingestion_run` : exécution, statut, couverture et erreurs ;
- `observation` : valeur, unité, temps d'événement, temps de publication ;
- `revision` : remplacement ou correction d'une observation ;
- `geo_entity` : pays, région, zone de marché, géométrie ;
- `asset` : centrale, parc, batterie, interconnexion ;
- `forecast_run` : modèle, features, horizon et date d'émission ;
- `forecast_value` : point, quantiles et vérité observée ultérieure ;
- `scenario` : référence, hypothèses et version du moteur ;
- `scenario_result` : indicateurs et séries simulées ;
- `event` : anomalie, changement, sévérité et statut de revue.

### Contraintes temporelles

Chaque donnée critique doit distinguer :

1. le moment où le phénomène s'est produit ;
2. le moment où la donnée a été publiée ;
3. le moment où GridScope l'a ingérée ;
4. la version ou révision de la donnée.

Cette séparation est indispensable pour produire des backtests honnêtes.

---

## 9. Qualité et gouvernance des données

### Dimensions suivies

- fraîcheur ;
- complétude ;
- unicité ;
- validité des unités et plages ;
- cohérence temporelle ;
- cohérence entre agrégats ;
- taux de révision ;
- dérive de distribution.

### Règles initiales

- production et consommation ne peuvent pas être négatives sauf définition explicite ;
- toutes les séries possèdent une unité canonique ;
- aucun timestamp ambigu lors des changements d'heure ;
- un total national doit être rapproché de ses composantes lorsqu'elles existent ;
- un pipeline ne publie pas une partition invalide dans la zone normalisée ;
- les données brutes ne sont jamais modifiées ;
- les corrections créent une nouvelle version.

---

## 10. Machine learning et validation

### Ordre d'implémentation

1. baseline saisonnière ;
2. régression avec météo et calendrier ;
3. gradient boosting ;
4. modèles probabilistes ;
5. modèles neuronaux uniquement si les backtests justifient leur complexité.

### Registre expérimental minimal

Chaque expérience conserve :

- version du code ;
- snapshot de données ;
- features ;
- hyperparamètres ;
- fenêtres d'entraînement et de test ;
- métriques globales et segmentées ;
- temps de calcul ;
- artefact du modèle.

### Règle de promotion

Un modèle n'est promu que s'il bat la baseline sur plusieurs fenêtres temporelles, n'introduit pas de régression majeure sur les événements extrêmes et produit des intervalles raisonnablement calibrés.

---

## 11. Exigences non fonctionnelles

### Performance

- requête simple sur une série annuelle : p95 < 500 ms ;
- agrégation interactive courante : p95 < 2 s ;
- premier rendu du terminal : < 3 s sur connexion standard ;
- ingestion idempotente ;
- reprise après interruption sans duplication.

### Fiabilité

- statut et retard de chaque source visibles ;
- aucune valeur inventée silencieusement ;
- sauvegarde documentée des métadonnées et scénarios ;
- tests de restauration trimestriels à partir du jalon public beta.

### Sécurité

- secrets hors du dépôt ;
- dépendances et images analysées ;
- API protégée contre les requêtes non bornées ;
- validation stricte des fichiers et paramètres ;
- journalisation des opérations d'administration ;
- aucune donnée privée requise pour le produit initial.

### Accessibilité et internationalisation

- interface clavier ;
- contrastes WCAG AA ;
- unités et formats localisés ;
- français et anglais à partir de la beta ;
- graphiques accompagnés de tableaux accessibles.

---

## 12. Monorepo proposé

```text
gridscope/
├── apps/
│   ├── portal/              # Astro : accueil, blog, analyses, terminal
│   └── query-api/           # Cloud Run : routes dynamiques bornées
├── content/
│   ├── analyses/            # Dossiers publics MDX
│   ├── engineering/         # Articles techniques
│   ├── data-notes/          # Documentation des sources
│   └── build-log/           # Journal de construction
├── services/
│   ├── ingestion/           # Connecteurs et workers
│   ├── forecasting/         # Entraînement, inférence, backtests
│   └── simulation/          # Scénarios et optimisation
├── packages/
│   ├── contracts/           # Schémas partagés
│   ├── data-quality/        # Règles et rapports
│   ├── charts/              # Visualisations partagées articles/terminal
│   ├── publication/         # Manifestes, snapshots, citations
│   ├── sdk-python/
│   └── sdk-typescript/
├── pipelines/
│   ├── jobs/                # Conteneurs Cloud Run Jobs
│   └── dbt/                 # Transformations DuckDB/BigQuery
├── infrastructure/
│   ├── compose/
│   ├── gcp/
│   └── terraform/           # IAM, GCS, BigQuery, Cloud Run, budgets
├── data-contracts/          # Sources, licences, schémas et qualité
├── notebooks/               # Exploration non production
├── tests/
│   ├── contracts/
│   ├── integration/
│   ├── e2e/
│   └── data-quality/
├── docs/
└── Makefile
```

---

## 13. Infrastructure et stratégie de coûts

### Free tiers retenus

Limites relevées au 20 août 2026 ; elles doivent être vérifiées avant chaque déploiement majeur.

| Besoin | Service | Usage prévu | Limite gratuite utile |
|---|---|---|---|
| dépôt et CI | GitHub public + Actions | tests, builds, petits pipelines | runners standards gratuits sur dépôt public |
| portail public | Firebase Hosting | Astro, blog, analyses | 10 Go de stockage et 10 Go/mois de transfert |
| stockage objet | Cloud Storage | raw, curated, published | 5 Go-mois dans les régions US éligibles |
| entrepôt analytique | BigQuery on-demand | staging, marts et requêtes | premier 1 Tio analysé/mois gratuit |
| calcul batch et API | Cloud Run | jobs Python et routes bornées | quotas CPU/mémoire/requêtes mensuels gratuits |
| planification | Cloud Scheduler | ingestion et publications | trois jobs gratuits par compte de facturation |
| messagerie future | Pub/Sub | événements uniquement si nécessaire | premiers 10 Gio de throughput/mois gratuits |
| observabilité | Cloud Logging/Monitoring | logs, métriques et alertes | quotas gratuits à surveiller |
| calcul lourd | ordinateur personnel | backfills, modèles, tuiles | coût local uniquement |

**Références officielles :** [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [Firebase Hosting quotas](https://firebase.google.com/docs/hosting/usage-quotas-pricing), [Cloud Storage pricing](https://cloud.google.com/storage/pricing), [BigQuery pricing](https://cloud.google.com/bigquery/pricing), [Cloud Run pricing](https://cloud.google.com/run/pricing), [Cloud Scheduler pricing](https://cloud.google.com/scheduler/pricing), [Pub/Sub pricing](https://cloud.google.com/pubsub/pricing).

### Budget cible

| Phase | Budget mensuel cible | Dépenses admises |
|---|---:|---|
| développement local | 0 € | aucune infrastructure permanente |
| première publication | 0–5 € | nom de domaine amorti, services gratuits |
| beta avec audience | 5–20 € | stockage, requêtes BigQuery ou jobs supplémentaires |
| projet mature | 20–50 € | trafic public, calcul batch ou observabilité supplémentaire |

Le budget n'inclut pas le temps personnel ni l'électricité de la machine locale. Aucun abonnement ne doit être pris « au cas où ».

### Garde-fous financiers

- définir un budget avec arrêt dur lorsqu'il est disponible ;
- comprendre que les alertes GCP ne constituent pas un plafond automatique ;
- publier un dashboard interne de volume, requêtes et coût estimé ;
- appliquer des politiques de rétention aux données intermédiaires ;
- conserver durablement les données brutes uniquement si leur licence et leur coût le permettent ;
- partitionner et clusteriser BigQuery, interdire `SELECT *` dans le code de production ;
- définir `maximum_bytes_billed` et des quotas de requêtes BigQuery ;
- configurer Cloud Run avec `min-instances=0`, timeout, mémoire et maximum d'instances bornés ;
- compresser et partitionner les fichiers Cloud Storage ;
- limiter les bundles Firebase et réserver Cloud Storage aux gros téléchargements ;
- déclencher une revue d'architecture avant tout dépassement durable de 20 €/mois.

### Répartition du calcul

| Travail | Lieu | Motif |
|---|---|---|
| CI/CD | GitHub Actions | reproductible, gratuit sur dépôt public, authentification WIF |
| ingestion planifiée | Cloud Run Jobs | conteneurs serverless et observables |
| backfills historiques | machine personnelle | évite des heures de CI et garde le coût nul |
| transformations SQL | BigQuery + dbt | entrepôt analytique managé |
| entraînement périodique | local puis Cloud Run Jobs | charge ponctuelle, pas de serveur permanent |
| consultation publique | Firebase Hosting/CDN | site et analyses pré-calculées |
| requêtes dynamiques | Cloud Run API + BigQuery | routes bornées avec budgets par requête |

---

## 14. Stratégie de publication et de partage

### Structure du site public

```text
/
├── /live                       # état énergétique actuel
├── /explore                    # explorateur historique
├── /map                        # carte énergétique
├── /analyses                   # dossiers data éditorialisés
│   └── /[slug]
├── /blog                       # ingénierie et journal de construction
│   └── /[slug]
├── /data                       # catalogue, qualité, licences, téléchargements
├── /models                     # méthodologies et performances
├── /api                        # documentation API
└── /about                      # projet, auteur, carrière et principes
```

### Contrat d'une analyse publiée

Chaque analyse possède :

- un identifiant et une URL stables ;
- un résumé compréhensible sans expertise énergétique ;
- une question précise et une conclusion limitée aux données ;
- un ou plusieurs graphiques avec texte alternatif ;
- un manifeste machine-readable ;
- les sources et licences ;
- la période de données ;
- le commit de code ;
- le hash du snapshot ;
- les hypothèses et limites ;
- un téléchargement des données dérivées ;
- une citation suggérée ;
- un historique des corrections importantes.

### Cadence éditoriale soutenable

- un build log toutes les deux semaines ;
- un article technique par jalon ;
- une analyse énergétique approfondie toutes les six à huit semaines ;
- une rétrospective trimestrielle avec métriques, coûts et erreurs ;
- aucune cadence artificielle si elle ralentit le produit.

Le blog doit raconter des problèmes réellement rencontrés : changement de schéma d'une source, gestion de l'heure d'été, fuite temporelle dans un modèle, optimisation d'un fichier Parquet ou coût d'une décision d'architecture.

---

## 15. Roadmap

Hypothèse : une personne, 8 à 12 heures par semaine. Les durées incluent environ 25 % de marge.

Le découpage opérationnel de M0 et M1 en sprints, tâches, dépendances et critères de sortie est maintenu dans la [roadmap d'exécution M0–M1](gridscope-roadmap.md). En cas d'écart sur les premières semaines, ce document détaillé prévaut sur les périodes indicatives ci-dessous.

| Jalon | Période indicative | Résultat vérifiable |
|---|---:|---|
| M0 — Fondation publique | Semaines 1–5 | monorepo, Astro, blog, CI et première note publiée |
| M1 — Pipeline France | Semaines 6–12 | une source RTE de bout en bout, snapshot GCS, table BigQuery et page publique |
| M2 — Terminal historique | Semaines 13–19 | exploration et export d'une année de données sans serveur permanent |
| M3 — Temps réel | Semaines 20–24 | terminal France actualisé et observable |
| M4 — Météo et carte | Semaines 25–32 | ERA5/Open-Meteo, PMTiles et carte temporelle |
| M5 — Forecasting | Semaines 33–42 | J+1/J+7, backtests et registre des prévisions |
| M6 — Simulation | Semaines 43–52 | scénarios demande, capacité et batterie |
| M7 — Europe | Semaines 53–66 | trois pays et modèle d'interconnexion |
| M8 — Beta publique | Semaines 67–76 | API, SDK, documentation, sécurité et dix analyses publiques |

### M0 — Plan exécutable

| Tâche | Effort | Dépend de | Terminé lorsque |
|---|---:|---|---|
| Valider ADR-0001 GCP et rédiger ADR-0002 produit | 4 h | — | persona, budget, langue et périmètre M1 sont décidés |
| Initialiser le monorepo et les commandes communes | 4 h | ADR-0001 | installation, lint et tests fonctionnent localement |
| Créer le portail Astro et les collections de contenu | 6 h | monorepo | accueil, analyse et article sont générés statiquement |
| Créer le design minimal et les layouts éditoriaux | 8 h | portail | lecture mobile/desktop et WCAG AA vérifiées |
| Configurer CI, previews et Firebase Hosting | 4 h | portail | chaque pull request est testée et le main est publié |
| Provisionner le socle GCP avec Terraform/OpenTofu | 8 h | ADR-001 | IAM, buckets, dataset, registre et budgets existent |
| Configurer GitHub OIDC/WIF vers GCP | 4 h | socle GCP | la CI déploie sans clé de service persistante |
| Définir le contrat de publication d'une analyse | 4 h | ADR-0002 | schéma validé avec manifeste d'exemple |
| Créer le squelette du premier connecteur RTE | 8 h | contrats | fixture récupérée, validée et testée |
| Publier le premier build log | 3 h | portail | article disponible avec RSS et métadonnées sociales |
| Ajouter budgets, métriques et alertes de quota | 4 h | déploiement | limites documentées et dépassement surveillé |

**Effort M0 estimé :** 57 heures, soit environ cinq à sept semaines à 8–12 heures par semaine. La roadmap globale conserve une marge ; ce plan détaillé prévaut pour le démarrage.

### Critical path

```text
Contrats de données
      ↓
Ingestion brute
      ↓
Normalisation + qualité
      ├──────────→ Terminal historique
      ├──────────→ Carte
      └──────────→ Features → Backtests → Prévisions
                                      ↓
                              Moteur de scénarios
                                      ↓
                                Extension Europe
```

### Premier incrément vertical

Le premier incrément doit prouver l'architecture de bout en bout avec une seule série RTE :

1. télécharger une journée de consommation ;
2. conserver la réponse brute ;
3. valider et normaliser les timestamps et unités ;
4. écrire une partition Parquet et son manifeste ;
5. publier les artefacts dans Cloud Storage ;
6. charger une table partitionnée dans BigQuery ;
7. exécuter un contrôle SQL de qualité avec un budget d'octets ;
8. lire un agrégat publié depuis une page Astro avec un graphique interactif ;
9. publier une courte analyse expliquant la journée ;
10. montrer fraîcheur, source, licence et statut du pipeline ;
11. tester automatiquement le parcours et sa reproductibilité.

Ce parcours doit être terminé avant l'ajout massif de sources.

---

## 16. Risques et mitigations

| Risque | Impact | Probabilité | Mitigation |
|---|---|---|---|
| Sources instables ou modifiées | Élevé | Élevée | adaptateurs isolés, tests de contrat, stockage brut |
| Licences incompatibles | Élevé | Moyenne | registre des licences avant ingestion |
| Périmètre trop large | Élevé | Élevée | France verticale, jalons avec critères stricts |
| Mauvais backtesting | Élevé | Élevée | temps de publication, snapshots et tests anti-fuite |
| Coûts d'infrastructure | Moyen | Moyenne | local-first, Parquet, quotas et mesure des coûts |
| Carte trop lente | Moyen | Moyenne | tuiles vectorielles, agrégation et rendu GPU |
| Simulation trompeuse | Élevé | Moyenne | hypothèses visibles, validation et limites explicites |
| Surarchitecture précoce | Moyen | Élevée | Docker Compose avant Kubernetes, mesure avant scaling |
| Maintenance solo | Élevé | Élevée | automatisation, documentation et réduction du nombre de technologies |

---

## 17. Définition de la beta publique

La beta est prête lorsque :

- au moins trois sources sont ingérées automatiquement ;
- la totalité des analyses et du terminal est consultable sans compte ;
- un an de données françaises peut être exploré ;
- la situation du jour est visible avec la fraîcheur des sources ;
- la prévision J+1 possède au moins six mois de backtests ;
- un scénario batterie peut être sauvegardé et rejoué ;
- l'API est versionnée et documentée ;
- au moins dix analyses publiques et six articles techniques sont publiés ;
- chaque analyse possède un manifeste, des sources et un téléchargement reproductible ;
- le flux RSS, le sitemap, les métadonnées sociales et les pages d'auteur fonctionnent ;
- les licences et attributions sont publiées ;
- les principaux pipelines possèdent alertes et runbooks ;
- une nouvelle installation locale peut être réalisée à partir de la documentation ;
- les tests critiques passent dans la CI ;
- aucune erreur critique de sécurité connue n'est ouverte.

---

## 18. Indicateurs du projet

### Produit

- utilisateurs actifs hebdomadaires ;
- analyses ou scénarios sauvegardés ;
- téléchargements de données ;
- utilisation de l'API ;
- lectures d'analyses, profondeur de lecture et références externes ;
- abonnements RSS et visites récurrentes sans collecte intrusive ;
- temps nécessaire pour répondre à une question d'analyse type.

### Données

- fraîcheur par source ;
- taux de complétude ;
- taux d'échec des pipelines ;
- nombre de révisions détectées ;
- temps moyen de backfill.

### Modèles

- gain par rapport aux baselines ;
- erreur par horizon et saison ;
- couverture des intervalles ;
- dérive des features ;
- coût et durée d'entraînement.

### Ingénierie

- durée de CI ;
- couverture des contrats de données ;
- fréquence de déploiement ;
- temps de restauration ;
- coût mensuel d'infrastructure.

---

## 19. Questions ouvertes

1. Cibler en premier les analystes, les développeurs renouvelables ou les industriels ?
2. Quelle licence open source adopter pour le code et pour les datasets dérivés ?
3. Quel partitionnement et clustering BigQuery minimisent le coût sans dégrader l'exploration ?
4. Quelle source de prévisions météo permet un backtesting sans fuite avec un coût acceptable ?
5. Quel niveau de détail géographique est réaliste sans données propriétaires du réseau ?
6. Le simulateur initial doit-il utiliser une optimisation linéaire ou une simulation chronologique plus simple ?
7. Quelles données peuvent légalement être redistribuées, et lesquelles doivent seulement être référencées ?
8. Quel scénario de démonstration servira de benchmark public permanent ?
9. Les articles seront-ils publiés d'abord en français, en anglais, ou dans les deux langues ?
10. Quels indicateurs d'audience sont acceptables sans compromettre la vie privée des visiteurs ?

---

## 20. Décisions suivantes

La plateforme principale est décidée dans [ADR-0001](adr/0001-gcp-platform.md). Avant d'écrire l'application, produire ADR-0002 afin de trancher :

- le persona prioritaire ;
- le premier dataset RTE ;
- la licence du dépôt ;
- les budgets maximums local et hébergé ;
- le scénario de démonstration de M1 ;
- le nom de domaine et la langue initiale du site ;
- la politique de publication et de correction des analyses.

Le découpage initial de M0 et M1 en tickets de 2 à 8 heures est défini dans la [roadmap d'exécution](gridscope-roadmap.md). Il doit être ajusté à chaque rétrospective sans élargir l'objectif du sprint en cours.
