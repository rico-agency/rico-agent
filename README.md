# Rico 🐧

> « Rico, l'outil ! » — et il recrache le bon agent.

La mécanique de BMAD (rôles, ticket → plan → étapes → revue → rétro, angles morts, `baseline_revision`, mode autonome), **sans aucune spec dans le dépôt**, écrite une fois et compilée pour **OpenCode, Claude Code, Codex et Antigravity**.

## Principe

- **Générique** (`src/`) : les rôles et les déroulés, identiques pour tous les projets. Ils ne connaissent aucun projet : ils lisent `.rico/PROJET.md`.
- **Propre au projet** (`~/.rico/<projet>/`, hors de tout dépôt) : la fiche `PROJET.md`, les règles, la mémoire, les agents de dev, et les fichiers de travail par ticket.
- **Dans le dépôt** : seulement des liens (`.rico`, `.opencode`, `.claude`, `.codex`, `.agents`), exclus par `.git/info/exclude`. Rien n'est commité, l'équipe ne voit rien.
- **La spec qui dure, c'est le code et les tests.** Les fichiers de `tickets/` sont jetables.

## Arborescence

```
~/Projects/rico/                 ce dépôt
├── rico                         CLI (Python, sans dépendance)
├── install.sh                   lien ~/.local/bin/rico
├── src/skills/rico-init/        scan du projet et agents de code (partie IA de l'init)
├── config/models.json           tier strong | standard | fast → modèle par outil
├── src/                         SOURCE UNIQUE, format neutre
│   ├── agents/                  architecte · analyste · po · dev · dev-assistant · reviewer · qa · publisher · retro
│   ├── skills/                  build · review   (standard SKILL.md)
│   └── commands/                /build /review /decoupage /retro
├── a-generaliser/               repris de media, encore spécifiques (à passer dans src/)
├── templates/projet/            squelette de ~/.rico/<projet>/
└── dist/                        GÉNÉRÉ par `rico init` / `rico update`
    ├── opencode/  agents/*.md  skills/  commands/
    ├── claude/    agents/*.md  skills/  commands/
    ├── codex/     agents/*.toml
    └── agents/    skills/  (Codex et Antigravity : skills, rôles role-*, commandes)

~/.rico/<projet>/                un dossier par projet, hors git
├── PROJET.md  ARCHITECTURE.md  AGENTS.md  rules/  memory/
├── modeles/PR.md                modèle de description de PR, enregistrable depuis /pr
├── agents/                      agents propres au projet (dev-*), même format neutre
├── tickets/<CLE>/               CADRAGE · ANALYSE-REFINEMENT · REFINEMENT · ANALYSE · PLAN
└── dist/                        GÉNÉRÉ : les agents du projet pour chaque outil

<dépôt>/.rico      → ~/.rico/<projet>
<dépôt>/.opencode  → ~/.rico/<projet>/dist/opencode     (si absent)
<dépôt>/.claude    → ~/.rico/<projet>/dist/claude
<dépôt>/.codex     → ~/.rico/<projet>/dist/codex
<dépôt>/.agents    → ~/.rico/<projet>/dist/agents
```

## Format neutre d'un agent

```markdown
---
name: review
description: "Revue de code … Lecture seule."
tier: strong            # strong | standard | fast
effort: high            # optionnel : low | high | max
readonly: true
writes: [.rico/tickets/**]   # exceptions à readonly
---
Prompt en clair.
```

| Outil | Agents | Skills | Commandes |
|---|---|---|---|
| OpenCode | `agents/*.md` (permissions) | `skills/` | `commands/` |
| Claude Code | `agents/*.md` (`tools`) | `skills/` | `commands/` |
| Codex | `agents/*.toml` | `.agents/skills/` | commande → skill |
| Antigravity | rôle → skill `role-*` | `.agents/skills/` | commande → skill |

## Utilisation

```sh
~/Projects/rico/install.sh           # une fois : rend « rico » disponible dans le terminal
cd ~/Projects/mon-projet
rico init                            # déroulé interactif ci-dessous
```

1. **Détection** : dépôt, nom du projet, harness installés, dossiers `.opencode`/`.claude`… existants (un lien qui n'appartient pas à Rico n'est jamais modifié).
2. **Harness** : un ou plusieurs (OpenCode, Claude Code, Codex, Antigravity).
3. **Agents génériques** à installer : tous ou une sélection.
4. **Langue** des rendus et **préfixe** des noms (proposé `rico-` si un nom est déjà pris).
5. **Modèle et effort** par agent et par harness : tableau des recommandations, Entrée = tout garder (signalé), sinon « modèle effort » ; avertissement si le modèle est inconnu.
6. **Portée** : `project` (liens dans le dépôt) ou `global` (tous les projets).
7. **Récapitulatif** puis confirmation : rien n'est écrit avant.
8. **Installation** : liens par fichier, exclusion git, hook `post-checkout` optionnel pour les worktrees.
9. **Scan** (si accepté) : ouvrir le harness et lancer `/rico-init`, qui remplit `PROJET.md`, `rules/`, `memory/`, vérifie les MCP, propose les agents de code avec exemples, demande leur modèle et effort (`rico set`) puis lance `rico update`.

Autres commandes :

```sh
rico init --yes                      # relance sans questions avec les choix enregistrés (rico.json)
rico update [projet]                 # recompile et réinstalle après une modification
rico set <projet> <agent> <harness> <modèle|-> [effort|-]
rico models [harness]                # modèles, efforts et recommandations
rico link <projet> <worktree>        # si le hook n'est pas installé
rico status                          # projets, liens, liens morts, tickets en cours
rico backup [fichier.tgz]            # sauvegarde ~/.rico (sans dist/)
rico uninstall <projet>              # retire liens, hook et lignes d'exclusion ; garde les données
```

## Déroulé

```
/refinement (ou /decoupage)
  1. po (cadrage)        → CADRAGE.md : besoin, critères, demandes à l'analyste
  2. analyste            → ANALYSE-REFINEMENT.md : code, risques, angles morts, complexité
  3. po (découpage)      → REFINEMENT.md : fonctionnel/technique, asynchrone/séquentiel, questions
/build <CLE> [pas-a-pas|auto|moi]  (sans précision : question au lancement)
  1. analyste → ANALYSE.md + PLAN.md (+ angles morts) ⏸ validation → baseline_revision
  2. pas-a-pas : étape → agent de la zone (à défaut dev) → vérif → ⏸ commit validé
     auto      : étapes enchaînées, commits locaux, stop au 1er blocage, jamais de push
     moi       : dev-assistant te guide → tu codes → vérif de ton diff → ⏸ commit
  3. reviewer automatique sur baseline..HEAD (3 lentilles + angles morts)
     → corrections → repasse du reviewer sur les corrections (jusqu'à plus de constat)
     → relecture guidée fichier par fichier proposée (pas-a-pas et auto)
     → recette proposée (/acceptance-testing, agent qa)
     → PR proposée (/pr, agent publisher) → finitions
  4. bilan
/acceptance-testing → qa             propositions → qui joue (qa / toi avec les cas de test / les deux)
                                      → RAPPORT.md, preuves, CAS-TEST.md
/architecture → architecte           établir (à l'init) ou revoir une décision D-n, validée par toi
/pr → publisher                      suit modeles/PR.md → titre + description
                                      → push ? (vérifs, jamais --force) → créer/mettre à jour la PR ?
                                      corrections de structure → « enregistrer comme modèle ? »
/feedback  auteur :   publisher relève → analyste propose par fil : correction, ou commentaire seulement si nécessaire
                                      → Valider / Corriger (instruction) / Arrêter / Passer
                                      → dev de la zone corrige → commit → publisher pousse (+ commentaires utiles), pas de « Done », fil jamais résolu
           reviewer : reviewer relit → un commentaire simple par constat, validé un à un → verdict
                      → publisher publie la revue ; suivi : repasse, résoudre / relancer / attendre
/retro → retro                        notes de mémoire validées
```

## Équivalences BMAD

| BMAD | Rico |
|---|---|
| render_skill.py, Jinja, TOML, personas | `rico update`, Markdown lisible tel quel |
| PRD, project-context | `PROJET.md`, `rules/`, `memory/` (hors dépôt) |
| arch-spine (Winston) | `ARCHITECTURE.md` (décisions D-n : Concerne, Empêche, Règle, Vérifiable par), agent `architecte`, `/architecture` |
| Sofia (PO) | `po` |
| Story + plan versionnés | `tickets/<CLE>/` jetables |
| Amelia + bmad-build | `build` + agents dev du projet |
| bmad-build-auto | mode « en autonomie » |
| bmad-code-review (lentilles) | `/review` + agent `reviewer` (repasse après corrections) |
| TEA (bmad-tea-*) | `/acceptance-testing` + agent `qa` |
| bmad-retrospective, memlog | `retro` → `memory/` |
