# Fiche projet — {{projet}}

Lue par tous les agents et skills de Rico. Tout ce qui est propre au projet est ici ; le reste est dans `AGENTS.md`, `rules/` et `memory/` de ce dossier (`.rico/` dans le dépôt).

## Dépôt et dossier de travail

- Checkout principal : `{{depot}}`. Coder là, sur la branche du ticket.
- Fichiers de travail : `.rico/tickets/<CLE>/` (`DECOUPAGE.md`, `REFINEMENT.md`, `ANALYSE.md`, `PLAN.md`).
- Worktree de lecture pour une autre branche : `git worktree add …` puis `rico link {{projet}} <worktree>`.

## Tickets et maquettes

- Clé : `XXX-1234`. Outil : Jira / GitHub Issues / Linear (préciser le MCP ou la CLI).
- Maquette : Figma par le MCP Figma / autre. Valeurs à reprendre dans `ANALYSE.md` pour les agents de dev.

## Zones

| Zone | Dossier | Agent de dev | Règle | Références à lire en entier |
|---|---|---|---|---|
| `BACK` | `…` | `dev` | `rules/back.md` | `CONTRIBUTING.md` |
| `FRONT` | `…` | `dev` | `rules/front.md` | `…` |

- Ordre des étapes : `BACK`, puis `FRONT`.

## Git, MR et CI

- Commit : `[CLE][ZONE] …`.
- MR / PR : `glab` ou `gh` (lecture en GET pour les agents), branche cible.
- Titre de PR : format (à défaut, celui des commits).
- Description de PR : modèle dans `modeles/PR.md` (sections attendues et interdites), lien du ticket.
- CI : …

## Vérifications par défaut

- Commandes : format, analyse, tests par zone.
- Notes de `memory/` à lire pour toute revue.
- Cas limites propres au projet : …

## Recette

- Environnements et URL (local, recette…), comptes ou rôles de test (sans mot de passe).
- Cibles : API, web (largeurs), app iOS / Android (simulateur, appareil).
- Commandes pour lancer chaque cible.
- Données de test : autorisées ou non, où, comment les nommer et les supprimer.

## Finitions disponibles

- Revue (automatique), relecture, recette (`/acceptance-testing`), PR (`/pr`), CI.

## Modèle plus fort

Proposer, jamais lancer sans accord : architecture, bug multi-couches sans cause, grosse MR, parcours critique, agent en échec deux fois.
