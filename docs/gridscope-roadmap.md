# GridScope — Roadmap d'exécution M0–M1

**Version :** 1.0

**Horizon :** 14 semaines

**Capacité :** une personne, 8 à 12 heures par semaine
**Objectif :** publier une première analyse RTE reproductible, alimentée automatiquement sur GCP et consultable sans compte.

Cette roadmap transforme les jalons M0 et M1 de la [spécification](gridscope-spec.md) en sprints exécutables. Les dates sont volontairement relatives : le projet doit rester compatible avec une activité salariée, des congés et des semaines sans disponibilité.

---

## 1. Règles de fonctionnement

- Un sprint dure deux semaines.
- La capacité planifiée est de **18 heures par sprint**. Les heures restantes servent de marge, pas à ajouter du périmètre.
- Une tâche doit durer entre 2 et 8 heures. Si elle dépasse 8 heures, elle est redécoupée avant de commencer.
- Un seul objectif de sprint est obligatoire. Les tâches optionnelles ne commencent qu'après validation de cet objectif.
- Une fonctionnalité est terminée seulement si elle est testée, documentée et reproductible depuis une nouvelle installation.
- Toute nouvelle idée va dans le parking lot ; elle ne modifie jamais un sprint en cours.
- Une semaine manquée décale le calendrier. Elle ne doit pas être compensée par une dette de sommeil.

### Cadence conseillée

| Moment | Durée | Activité |
|---|---:|---|
| Début du sprint | 20 min | choisir l'objectif, vérifier les dépendances, limiter le travail engagé |
| Deux sessions en semaine | 2 × 2 h | développement ciblé |
| Une session le week-end | 4 à 6 h | intégration, tests et documentation |
| Fin du sprint | 30 min | démonstration, rétrospective et mesure du coût |

Le tableau de suivi minimal utilise quatre états : `Backlog`, `Ready`, `In progress`, `Done`. Une seule tâche peut être `In progress`.

---

## 2. Résultat attendu à la fin des 14 semaines

Un visiteur peut ouvrir une page publique intitulée, par exemple, **« Prévision contre réalité : peut-on anticiper la consommation électrique française ? »** et y trouver :

- une visualisation de la consommation prévue et réalisée ;
- une analyse des erreurs par heure et par jour ;
- la source, la licence, la fraîcheur et les limites des données ;
- un téléchargement des données publiées ;
- un manifeste de reproductibilité ;
- un lien vers un article technique expliquant la construction du pipeline.

Le pipeline récupère une série RTE, conserve le brut, normalise les données, exécute les contrôles qualité, écrit du Parquet, charge BigQuery et publie les artefacts avec Cloud Run Jobs.

### Contraintes de succès

| Dimension | Cible M1 |
|---|---|
| Coût | 0 à 5 € par mois, alerte avant 10 € |
| Exploitation | aucun serveur permanent, aucune opération quotidienne manuelle |
| Reproductibilité | reconstruction locale avec une commande documentée |
| Qualité | tests des doublons, trous, unités, fuseaux horaires et révisions |
| Publication | page accessible sans compte et générée à partir des données certifiées |
| Sécurité | aucune clé GCP persistante dans GitHub ou le dépôt |

---

## 3. Vue d'ensemble des sprints

| Sprint | Semaines | Objectif démontrable | Budget engagé |
|---|---:|---|---:|
| S1 — Cadrage exécutable | 1–2 | décisions produit prises et dépôt utilisable | 17 h |
| S2 — Portail public | 3–4 | site, article et preview accessibles | 18 h |
| S3 — Première donnée RTE | 5–6 | réponse RTE capturée et validée localement | 18 h |
| S4 — Pipeline local certifié | 7–8 | raw → curated → analyse reproductible | 18 h |
| S5 — Fondation GCP | 9–10 | infrastructure minimale créée par code | 18 h |
| S6 — Pipeline automatisé | 11–12 | exécution cloud planifiée et observable | 18 h |
| S7 — Première analyse publique | 13–14 | analyse publiée et M1 démontrable | 18 h |

**Charge engagée : 125 heures.** Avec les imprévus et la marge de 20 à 30 %, prévoir environ **14 à 18 semaines calendaires**.

---

## 4. Backlog détaillé

### Sprint 1 — Cadrage exécutable

**But :** supprimer les décisions qui pourraient faire réécrire le pipeline.

| Tâche | Effort | Dépend de | Terminé lorsque |
|---|---:|---|---|
| Rédiger ADR-0002 produit | 4 h | — | persona, langue, dataset, scénario M1 et politique de correction sont décidés |
| Vérifier accès, licence et redistribution RTE | 3 h | — | URLs, conditions, attribution et limites sont consignées dans un registre |
| Initialiser le monorepo et les commandes communes | 4 h | ADR-0001 | installation, lint et tests fonctionnent localement |
| Fixer les conventions Python, SQL et TypeScript | 3 h | monorepo | formatage et contrôles sont automatisés |
| Créer le backlog et le modèle d'issue | 3 h | ADR-0002 | chaque tâche possède résultat, dépendances et critère de fin |

**Critère de sortie :** une nouvelle personne peut cloner le dépôt, exécuter les contrôles et comprendre exactement ce que M1 livrera.

### Sprint 2 — Portail public

**But :** disposer très tôt d'un endroit où montrer chaque progrès.

| Tâche | Effort | Dépend de | Terminé lorsque |
|---|---:|---|---|
| Créer Astro et les collections de contenu | 5 h | S1 | accueil, analyse et article sont générés statiquement |
| Construire les layouts responsive et accessibles | 5 h | Astro | navigation clavier et contraste passent les contrôles retenus |
| Ajouter RSS, sitemap et métadonnées sociales | 3 h | collections | les sorties sont présentes dans le build |
| Configurer CI et preview Firebase | 3 h | portail | une branche produit automatiquement un aperçu testable |
| Publier le build log n°1 | 2 h | preview | l'architecture et les objectifs sont présentés publiquement |

**Critère de sortie :** une URL publique affiche le projet et un premier article, même avec des données fictives clairement signalées.

### Sprint 3 — Première donnée RTE

**But :** établir un contrat robuste avec une seule série de consommation.

| Tâche | Effort | Dépend de | Terminé lorsque |
|---|---:|---|---|
| Obtenir l'accès RTE et capturer des fixtures | 3 h | registre des sources | succès, réponse vide et erreur sont disponibles sans secret dans les tests |
| Définir le schéma canonique et les métadonnées | 4 h | fixtures | timestamps, unités, valeurs, source et temps de publication sont spécifiés |
| Implémenter le client RTE avec retry borné | 5 h | schéma | une plage de dates peut être téléchargée avec erreurs explicites |
| Ajouter les tests de contrat | 4 h | client | changements de structure et champs obligatoires manquants font échouer la CI |
| Documenter secrets, quotas et exécution locale | 2 h | client | aucun secret n'est commité et la récupération est reproductible |

**Critère de sortie :** une commande locale récupère une journée et stocke la réponse originale avec checksum et métadonnées.

### Sprint 4 — Pipeline local certifié

**But :** produire une donnée exploitable sans dépendre du cloud.

| Tâche | Effort | Dépend de | Terminé lorsque |
|---|---:|---|---|
| Définir l'arborescence raw/curated/published | 2 h | S3 | chemins et règles d'immuabilité sont testés |
| Normaliser timestamps, unités et révisions | 5 h | schéma canonique | le traitement est déterministe et idempotent |
| Écrire les contrôles de qualité | 4 h | transformation | doublons, trous, bornes, DST et fraîcheur sont couverts |
| Produire Parquet et manifeste | 3 h | qualité | schéma, checksum, période et provenance accompagnent le fichier |
| Créer le mart DuckDB et les métriques d'erreur | 3 h | Parquet | prévu/réalisé et erreurs horaires sont requêtables |
| Fournir une commande de bout en bout | 1 h | toutes | une commande reconstruit les artefacts depuis les fixtures |

**Critère de sortie :** supprimer les fichiers générés puis relancer la commande produit exactement les mêmes résultats.

### Sprint 5 — Fondation GCP

**But :** provisionner uniquement les ressources nécessaires à M1.

| Tâche | Effort | Dépend de | Terminé lorsque |
|---|---:|---|---|
| Créer projet, facturation et alertes | 3 h | ADR-0001 | budget et alertes sont actifs et testés |
| Écrire le socle Terraform/OpenTofu | 5 h | projet GCP | buckets, dataset et registre sont déclaratifs |
| Définir IAM à privilège minimal | 4 h | socle | comptes d'exécution séparés et permissions documentées |
| Configurer GitHub OIDC/WIF | 4 h | IAM | la CI s'authentifie sans clé persistante |
| Ajouter politiques de cycle de vie et quotas | 2 h | buckets/dataset | rétention et limites BigQuery sont vérifiables |

**Critère de sortie :** un plan d'infrastructure est stable, les ressources M1 existent et une suppression accidentelle critique est protégée.

### Sprint 6 — Pipeline automatisé

**But :** exécuter le pipeline local validé dans le cloud sans intervention quotidienne.

| Tâche | Effort | Dépend de | Terminé lorsque |
|---|---:|---|---|
| Conteneuriser le pipeline | 3 h | S4 | la même image fonctionne localement et dans Cloud Run |
| Déployer le Cloud Run Job | 4 h | S5 | une exécution manuelle écrit raw et curated dans GCS |
| Configurer Secret Manager et Scheduler | 3 h | job | l'exécution planifiée utilise le secret sans l'exposer |
| Charger staging et mart dans BigQuery | 4 h | GCS curated | tables partitionnées, idempotentes et documentées |
| Ajouter garde-fous de coût aux requêtes | 2 h | BigQuery | estimation et maximum d'octets sont appliqués |
| Ajouter logs, métriques et alerte d'échec | 2 h | job | un échec contrôlé déclenche un signal exploitable |

**Critère de sortie :** le pipeline planifié termine deux fois de suite, sans doublon, et un échec volontaire est détecté.

### Sprint 7 — Première analyse publique

**But :** convertir la plateforme technique en résultat visible et utile.

| Tâche | Effort | Dépend de | Terminé lorsque |
|---|---:|---|---|
| Finaliser les requêtes et résultats analytiques | 3 h | mart BigQuery | métriques validées sur un échantillon calculé manuellement |
| Générer le bundle de publication | 3 h | requêtes | JSON/CSV ou Parquet et manifeste sont versionnés |
| Construire la page et le graphique interactif | 5 h | bundle | mobile, clavier, chargement et états d'erreur sont vérifiés |
| Rédiger l'analyse et la méthodologie | 3 h | résultats | sources, limites, révisions et interprétation sont explicites |
| Ajouter le test de parcours et le runbook | 2 h | page/pipeline | publication et récupération après échec sont documentées |
| Faire une revue finale coût, sécurité et qualité | 2 h | toutes | aucun défaut bloquant et budget M1 respecté |

**Critère de sortie :** l'URL publique, le téléchargement et le manifeste fonctionnent ; une reconstruction complète est démontrée dans le build log n°2.

---

## 5. Dépendances et chemin critique

```text
ADR-0002
   ├──> portail public ───────────────────────────────┐
   └──> accès et contrat RTE                          │
               ↓                                     │
        pipeline local certifié                      │
               ↓                                     │
          fondation GCP                              │
               ↓                                     │
        pipeline automatisé                          │
               ↓                                     │
        bundle de publication ──> page + article <───┘
```

Le chemin critique passe par le contrat RTE et le pipeline local. Le design du portail peut avancer en parallèle, mais il ne doit pas retarder la certification des données.

---

## 6. Revue de fin de sprint

À chaque fin de sprint, répondre en cinq lignes :

1. Quelle démonstration fonctionne réellement ?
2. Qu'est-ce qui reste incomplet selon le critère de sortie ?
3. Combien d'heures et d'euros ont été consommés ?
4. Quelle décision ou difficulté mérite un build log ?
5. Quel est l'unique objectif du prochain sprint ?

Un sprint est soit **validé**, soit **prolongé**. Il n'est jamais déclaré terminé à 90 %. Si son objectif échoue, la première tâche du sprint suivant est de réduire ou terminer cet objectif.

---

## 7. Parking lot après M1

Ces sujets sont volontairement exclus des sept premiers sprints :

- seconde source de données ;
- API publique dynamique ;
- authentification utilisateur ;
- streaming Pub/Sub ;
- Dataflow, Composer, Dataproc, GKE ou Vertex AI ;
- prévisions par machine learning ;
- cartographie et données européennes ;
- application mobile ;
- multilingue complet.

Après M1, choisir entre M2 « historique sur un an » et un sprint de consolidation. Le choix dépendra des métriques réelles : temps de maintenance, coût GCP, fiabilité du pipeline et intérêt suscité par la première analyse.

---

## 8. Premier travail à engager

Commencer uniquement par les trois tickets suivants :

1. **ADR-0002 produit** — 4 h ;
2. **registre d'accès et de licence RTE** — 3 h ;
3. **initialisation du monorepo** — 4 h.

Ne pas créer les ressources GCP avant la fin du pipeline local du sprint 4, à l'exception du projet, de la facturation et des alertes si leur configuration doit être anticipée.
