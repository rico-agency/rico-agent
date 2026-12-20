<p align="center"><img src="assets/logo.svg" alt="Rico, un pingouin avec un talkie-walkie" width="180"></p>

# Rico 🐧

<p align="center"><a href="https://www.npmjs.com/package/rico-agent"><img src="https://img.shields.io/npm/v/rico-agent?label=npm&color=cb3837" alt="npm version"></a> <a href="LICENSE"><img src="https://img.shields.io/npm/l/rico-agent?color=blue" alt="Licence MIT"></a></p>

<p align="center"><a href="README.md">English</a> · <b>Français</b></p>

**Une équipe d'agents IA pour vos tickets, dans l'outil d'IA que vous utilisez déjà.**

Vous donnez un ticket. Les agents de Rico l'analysent, écrivent un plan, le codent étape par étape, relisent le code, le testent et préparent la pull request. Vous validez à chaque arrêt : rien n'est commité, poussé ni publié sans votre accord.

Rico fonctionne avec [quatre outils d'IA](https://rico-agent.com/fr/docs/ai-tools/) : Claude Code, OpenCode, Codex et Antigravity. Il n'ajoute à votre dépôt rien que votre équipe puisse voir.

<p align="center"><img src="assets/rico-demo.gif" alt="Terminal : rico install dans un dépôt git, les skills de Rico apparaissent dans .claude, et git status reste propre" width="760"></p>

## Installation

Il vous faut macOS, Linux ou Windows, Python 3.9 ou plus récent, git et au moins un outil d'IA. Sous Windows, activez d'abord le Mode développeur (Paramètres, Système, Espace développeurs) : Rico installe des liens, et Windows ne les autorise que dans ce mode.

```sh
npm install -g rico-agent
```

Puis, dans le dépôt git de votre projet :

```sh
rico install
```

`rico install` pose quelques questions (langue, façon de travailler, outil d'IA). Appuyez sur Entrée pour garder chaque valeur par défaut. Rien n'est écrit avant la confirmation finale.

Pas de Node ? Clonez le dépôt et lancez `./install.sh` à la place. Pour essayer sans installer : `npx rico-agent install`.

## Premiers pas

Ouvrez votre outil d'IA dans le projet et tapez :

| Étape | Commande | Ce qui se passe |
|---|---|---|
| 1 | `/rico-init` | Une fois par projet. Rico lit votre code et note comment le projet fonctionne : zones, commandes, conventions, décisions d'architecture. |
| 2 | `/rico-quick fix the typo on the login page` | Un premier petit changement : un plan court, le code, une revue. Deux validations. |
| 3 | `/rico-build PROJ-123` | Un ticket complet : analyse, plan, code, revue, tests, pull request. |
| à tout moment | `/rico-help` | Quoi faire maintenant, et toutes les commandes. `/rico-status` pour savoir où en est un ticket. |

Un ticket peut être une clé de votre outil de tickets (Jira, Linear, GitHub issues…) ou une phrase.

## Les commandes

**Au quotidien**

| Commande | Elle sert à |
|---|---|
| `/rico-build <ticket>` | Traiter un ticket du début à la fin. |
| `/rico-quick <ticket or sentence>` | Faire vite une petite correction. Rico passe au parcours complet si elle grossit. |
| `/rico-review` | Relire un diff, une branche ou une pull request. |
| `/rico-pr` | Rédiger la pull request puis, avec votre accord, la pousser et l'ouvrir ; ensuite, traiter ses commentaires. Sur la pull request de quelqu'un d'autre : la relire. |
| `/rico-status` | Voir où en est un ticket. |
| `/rico-help [question]` | Savoir quoi faire maintenant, ou quelle commande fait quelque chose. |

**Avant le code**

| Commande | Elle sert à |
|---|---|
| `/rico-discover <idea>` | Transformer une idée vague en un problème clair et une option choisie. |
| `/rico-design <topic>` | Décrire des parcours utilisateur, ou lire une maquette depuis votre outil de design. |
| `/rico-epics <topic>` | Découper un gros sujet en epics, puis en stories. |
| `/rico-refinement <ticket>` | Clarifier un ticket et le découper avant de planifier. |

**Étape par étape, si vous préférez**

| Commande | Elle sert à |
|---|---|
| `/rico-plan <ticket>` | Obtenir seulement l'analyse et le plan. Rien n'est codé. |
| `/rico-do <ticket>` | Coder un plan validé. Reprend là où il s'était arrêté. |
| `/rico-acceptance-testing` | Tester ce qui a été construit par rapport au ticket. |
| `/rico-architecture` | Noter ou réviser une décision d'architecture. `verify` : vérifier que l'architecture et la fiche projet correspondent toujours au code. |
| `/rico-retro` | Garder ce qui a été appris pour les prochains tickets. |
| `/rico-clean` | Supprimer les dossiers des tickets fusionnés, après leur rétro. |

Chaque commande, avec ses arrêts et ses agents : [la page des commandes](https://rico-agent.com/fr/docs/commands/).

## Les agents

Chaque agent a un seul métier. Les commandes les appellent pour vous, et un badge dans le terminal montre qui travaille.

| Agent | Métier |
|---|---|
| 🐧🧭 `pm` | Cadre le problème, compare les options, découpe en epics. |
| 🐧📋 `po` | Rédige et découpe les tickets et les specs. |
| 🐧🎨 `designer` | Parcours utilisateur, maquettes, revue de design. |
| 🐧📐 `architect` | Décisions d'architecture. |
| 🐧🔍 `analyst` | Lit le code, repère les risques, écrit le plan. |
| 🐧🔨 `dev` | Écrit le code, une étape à la fois. |
| 🐧🤝 `dev-assistant` | Vous guide quand vous voulez coder vous-même. |
| 🐧👓 `reviewer` | Relit le code. Ne le modifie jamais. |
| 🐧🧪 `qa` | Teste par rapport au ticket. |
| 🐧📣 `publisher` | Pull requests et commentaires de revue. |
| 🐧🔁 `retro` | Garde les leçons. |

`/rico-init` peut aussi créer des agents dev qui connaissent une zone de votre projet (par exemple votre API ou votre application mobile).

## Deux façons de travailler

Vous choisissez à `rico install`, et vous changez avec `rico mode`.

- **Agentic workflow.** Le ticket est la source. Les plans et les analyses sont des fichiers de travail, jetés après la livraison. Vous pouvez laisser les agents coder ou coder vous-même avec un guide.
- **Spec Driven Development.** Une spec écrite est la source de vérité. Elle vit dans votre dépôt (`_rico/specs` par défaut), à côté de l'architecture et des règles de chaque partie du code, et chaque ligne de code renvoie à l'une de ses exigences. Les agents écrivent tout le code. Vous commencez par `/rico-spec <feature>`.

Pour aller plus loin : [la page des deux façons de travailler](https://rico-agent.com/fr/docs/spec-driven-development/).

## Ce que Rico fait à votre projet

- **Votre dépôt reste propre.** Les fichiers de Rico vivent dans `~/.rico/`, hors de git. Votre dépôt ne reçoit que des liens, masqués pour git sur votre machine. `git status` ne change pas et votre équipe ne voit rien.
- **Vos fichiers ne sont jamais remplacés.** Si un fichier ou un réglage existe déjà, Rico n'y touche pas et vous le dit.
- **Rien de public sans vous.** Les commits, les pushs, les pull requests et les commentaires attendent tous votre « Valider ».
- **Aucun secret.** Rico n'installe jamais d'outil à votre place, ne se connecte jamais à un compte et ne conserve jamais de jeton.
- **Une exception, par choix.** En Spec Driven Development, les specs, l'architecture et les règles de chaque partie du code sont commitées dans votre dépôt, après votre validation. Vos agents et leurs modèles restent à vous.

Pour tout retirer : `rico uninstall`. Vos notes de projet dans `~/.rico/` sont conservées.

## Dans le terminal

```sh
rico install            # installer Rico dans le dépôt courant
rico update          # après une mise à jour de Rico, ou après avoir modifié un agent
rico status          # vos projets et leurs tickets en cours
rico connect         # votre hébergeur de code, votre outil de tickets et votre outil de design
rico mode            # changer de façon de travailler
rico tool            # passer à un autre outil d'IA
rico provider        # changer le fournisseur des modèles qui font tourner les agents
rico model           # changer un modèle
rico uninstall       # retirer Rico d'un projet
```

Mettez à jour Rico lui-même avec `npm update -g rico-agent`, puis `rico update` (ou `rico install`, qui propose d'abord la mise à jour là où Rico est déjà installé). Toutes les commandes et leurs options : [la page de la commande `rico`](https://rico-agent.com/fr/docs/cli/).

## État

**Encore jeune.** La commande `rico` est couverte par des tests automatisés. Les agents n'ont pas encore tourné sur assez de vrais tickets pour que leur comportement soit considéré comme éprouvé : attendez-vous à des imperfections, et merci de [les signaler](https://github.com/rico-agency/rico-agent/issues).

Claude Code, OpenCode et Codex sont les outils de référence. Antigravity est écrit d'après sa documentation et n'a pas encore été exécuté : la première fois, suivez la courte liste de vérifications de [la page des outils d'IA](https://rico-agent.com/fr/docs/ai-tools/).

## En savoir plus

- [Les commandes en détail](https://rico-agent.com/fr/docs/commands/) : chaque commande, ses agents et ses arrêts.
- [Deux façons de travailler](https://rico-agent.com/fr/docs/spec-driven-development/) : Agentic workflow et Spec Driven Development.
- [Outils d'IA](https://rico-agent.com/fr/docs/ai-tools/) : les outils pris en charge et la liste de vérifications du premier lancement.
- [La commande `rico`](https://rico-agent.com/fr/docs/cli/) : l'installation pas à pas, les intégrations, vos propres règles.
- [Comment Rico fonctionne](https://rico-agent.com/fr/docs/how-it-works/) : les fichiers, les liens, le format des agents.
- [Les fichiers que les agents partagent](contracts/README.md) : qui écrit quoi, et ce que contient chaque fichier.
- [Contribuer](CONTRIBUTING.md) · [Sécurité](SECURITY.md) · [Journal des modifications](CHANGELOG.md) · [Licence MIT](LICENSE)

> « Rico, l'outil ! » Et il recrache le bon agent.
