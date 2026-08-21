# AGENTS.md — GridScope

## Mission

GridScope est un side project open source qui transforme des données énergétiques publiques en analyses reproductibles et consultables sans compte.

Le projet sert aussi de terrain d’apprentissage en data engineering, analytics et GCP. La qualité, la traçabilité et la compréhension des données priment sur le nombre de services utilisés.

## Priorité actuelle

Le travail courant est le milestone GitHub **Sprint 1 — Premier sample RTE**.

La première tranche doit rester volontairement petite :

1. récupérer 24 heures de données éCO2mix via l’API publique ODRÉ ;
2. conserver un sample brut ;
3. comprendre et normaliser quatre champs ;
4. produire un premier graphique local reproductible.

Ne pas commencer l’infrastructure GCP, l’API publique, le machine learning, la carte ou une seconde source avant la validation de cette tranche.

## Sources de vérité

- `docs/gridscope-spec.md` décrit la vision et l’architecture cible.
- `docs/gridscope-roadmap.md` décrit la trajectoire de long terme.
- `docs/adr/` contient les décisions d’architecture acceptées.
- Les GitHub Issues du milestone courant définissent le travail immédiatement exécutable.

En cas d’écart, l’issue du sprint courant prévaut pour le périmètre immédiat, sans invalider les décisions d’architecture déjà acceptées.

## Règles de données

- Ne jamais modifier silencieusement une réponse brute.
- Conserver la source, l’instant de récupération, la période, le schéma et un checksum.
- Utiliser des timestamps explicites avec fuseau ; normaliser en UTC pour le stockage.
- Conserver l’unité avec chaque mesure ou dans un contrat de schéma versionné.
- Rendre visibles les valeurs manquantes, doublons, révisions et changements de schéma.
- Vérifier la licence et l’attribution avant toute republication.
- Les fixtures de test doivent être petites, stables et dépourvues de secret.

## Sécurité

- Ne jamais committer de token, secret OAuth, fichier `.env` réel ou clé de service.
- Fournir uniquement des exemples comme `.env.example`, sans valeur sensible.
- Ne jamais afficher un secret dans les logs, tests, issues ou documentation.
- Ne créer aucune ressource cloud payante sans tâche explicite et garde-fou de coût.

## Manière de travailler

- Une seule issue est en cours à la fois.
- Une tâche doit produire un résultat démontrable en 2 à 8 heures.
- Préférer une tranche verticale simple à une abstraction anticipée.
- Ajouter une dépendance seulement si elle sert le travail courant.
- Garder les changements petits et liés à l’issue active.
- Préserver les modifications existantes de l’utilisateur.
- Ne pas committer, pousser, ouvrir une pull request ou déployer sans demande explicite.

## Conventions initiales

- Documentation et contenu éditorial : français.
- Code, noms de fichiers techniques, schémas et identifiants : anglais.
- Python : code typé, formaté et testé ; privilégier Polars, DuckDB et PyArrow lorsque leur usage devient nécessaire.
- SQL : colonnes explicites, pas de `SELECT *` dans les transformations publiées.
- Données générées volumineuses : ne pas les ajouter à Git sans décision explicite.

Ces conventions pourront être précisées lorsque le squelette Python existera. Ne pas inventer de commandes de projet avant leur ajout réel au dépôt.

## Définition de terminé

Une issue de données est terminée lorsque :

- le résultat attendu est reproductible avec une commande documentée ;
- les erreurs importantes produisent un message exploitable ;
- les contrôles ou tests proportionnés au risque existent ;
- la provenance et les hypothèses sont documentées ;
- aucun secret ni artefact inutile n’est ajouté au dépôt ;
- les critères de validation de l’issue sont tous vérifiés.
