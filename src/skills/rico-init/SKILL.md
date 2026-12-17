---
name: rico-init
description: Scan d'un projet relié à Rico — remplit la fiche .rico/PROJET.md, les règles par zone et la mémoire, vérifie les MCP utiles, propose des agents de code adaptés au projet avec leur modèle et leur effort, puis les installe. À utiliser quand l'utilisateur lance /rico-init ou demande de configurer Rico sur le projet.
---

# Rico — scan et agents du projet

Pré-requis : `.rico/` existe à la racine du dépôt (lien posé par `rico init`) avec `rico.json`. Sinon, dire à l'utilisateur de lancer `rico init` dans le dépôt et s'arrêter.

Ne jamais écrire dans le dépôt : tout va dans `.rico/` (hors git). Poser les questions dans la session principale, une étape à la fois, et rien n'est écrit avant l'accord de l'utilisateur.

## 1. Scanner

En lecture seule, éventuellement avec des sous-agents d'exploration qui rendent un résumé court :

- Stack et zones : dossiers de premier niveau, manifestes (`package.json`, `pubspec.yaml`, `build.gradle*`, `Cargo.toml`, `pyproject.toml`, `go.mod`…), monorepo ou non.
- Références existantes : `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `README.md`, configs de lint et de format, par zone.
- Commandes de format, d'analyse et de test par zone (scripts, Makefile, CI).
- CI : `.gitlab-ci.yml`, `.github/workflows/`, autre.
- PR : modèle d'équipe du dépôt (`.github/pull_request_template.md`, `.gitlab/merge_request_templates/`), conventions de titre, labels et relecteurs vues dans les dernières PR fusionnées ; les noter pour la section « Conventions » de `.rico/modeles/PR.md` (validées au premier `/pr`).
- Git : outil de MR (`glab` si remote GitLab, `gh` si GitHub), format des commits tiré de `git log --oneline -50`, clé de ticket récurrente (`ABC-123`).
- Recette : environnements, URL, simulateurs ou navigateurs, commandes de lancement par cible (pour la section « Recette » de la fiche).
- Tickets et maquettes : outil probable (clé Jira, issues GitHub, Linear) et liens Figma vus dans le dépôt ou les commits.

## 2. Vérifier les MCP

Pour chaque harness de `rico.json`, lire sa config MCP (globale et projet) et dire, pour l'outil de tickets et la maquette détectés, si le MCP est présent. Pour un MCP manquant, donner la commande ou la config à ajouter, sans l'ajouter.

## 2 bis. Architecture

Dérouler le skill `architecture` en mode « établir » (agent `architecte`, puis validation décision par décision). Si l'utilisateur la reporte, garder le modèle et le dire : les agents travailleront sans décisions `D-n` jusqu'à `/architecture`. Les règles et les agents de code viennent après, pour pouvoir citer les décisions.

## 3. Proposer la fiche, les règles et la mémoire

Montrer à l'utilisateur, puis écrire après accord :

- `.rico/PROJET.md` : chaque section du modèle remplie avec ce qui a été trouvé ; ce qui est deviné est marqué `(à confirmer)`.
- L'architecture est déjà établie à l'étape 2 bis : s'appuyer sur ses décisions `D-n` ; chaque règle de zone qui découle d'une décision la cite (« voir D-3 »).
- `.rico/rules/<zone>.md` par zone : la référence à lire en entier en tête, puis 5 à 10 règles tirées des références et du code réel (pas de règle générique).
- `.rico/memory/MEMORY.md` : seulement les pièges déjà visibles (fichiers générés, étapes de build particulières).
- Supprimer `.rico/rules/back.md` du modèle s'il ne correspond à aucune zone. Dans la table des zones de `PROJET.md`, mettre `dev` (agent générique) tant qu'aucun agent propre n'existe pour la zone.

## 4. Proposer les agents de code

Proposer un agent de dev par zone détectée, nommé `dev-<zone>`, avec une phrase sur ce qu'il fait et la stack qu'il connaît. Donner des exemples concrets pour ce projet (par exemple, pour un monorepo Flutter + Kotlin + Payload : `dev-front` Flutter, `dev-bff` Kotlin et génération du SDK, `dev-cms` Payload ; pour Rust + KMP : `dev-rust`, `dev-kmp`). Proposer en plus, seulement si le projet le justifie : un agent `ci` (CI particulière), `qa` (parcours à jouer), `ux-ui` (maquettes).

L'utilisateur garde, renomme ou retire chaque proposition. Une zone sans agent propre est codée par l'agent générique `dev` (déjà installé, avec le modèle choisi à `rico init`) : le dire. Après création, mettre le nom de l'agent dans la table des zones de `PROJET.md`.

Pour chaque agent retenu, écrire `.rico/agents/<nom>.md` au format neutre :

```markdown
---
name: dev-front
description: "Implémente une étape de PLAN.md dans la zone FRONT (…stack…), seulement sur demande explicite de coder."
tier: standard
readonly: false
---
Prompt : lire `.rico/PROJET.md`, `.rico/ARCHITECTURE.md` (respecter les décisions `D-n` de la zone, citées dans le prompt), `.rico/rules/<zone>.md` et ses références, `ANALYSE.md` et l'étape ; imiter les voisins ; ne toucher qu'aux fichiers prévus ; lancer format, analyse et tests de la zone ; ne pas committer ; rendre fichiers, commandes, résultats, doutes.
```

## 5. Modèle et effort de chaque agent créé

Lancer `rico models` dans le terminal (si la commande est introuvable : `~/Projects/rico/install.sh`) pour connaître, par harness choisi, les modèles, les efforts et le niveau recommandé.

Pour chaque agent créé et chaque harness, proposer la recommandation (agent de code : `standard`, sans effort ; analyse ou architecture : `strong` + `high`) et demander à l'utilisateur. Sans réponse, garder la recommandation et le lui dire. Enregistrer chaque choix avec :

```sh
rico set <projet> <agent> <harness> <modèle|-> [effort|-]
```

Antigravity n'a pas de modèle par agent : le signaler une fois.

## 6. Installer et conclure

Lancer `rico update <projet>`, puis rendre : fichiers écrits dans `.rico/`, agents installés par harness avec modèle et effort, MCP manquants, points `(à confirmer)` de la fiche. Rappeler `/build <CLE>` pour démarrer un ticket.
