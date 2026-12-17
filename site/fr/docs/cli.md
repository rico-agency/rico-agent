# La commande `rico`

`rico` est ce que vous tapez dans le terminal. Elle installe Rico dans un projet et le garde à jour. Le travail sur les tickets se passe ailleurs : dans votre outil d'IA, avec les [commandes](commands.md).

## Toutes les commandes

| Commande | Ce qu'elle fait |
|---|---|
| `rico install` | Installe Rico dans le dépôt où vous vous trouvez. |
| `rico install --yes` | Réinstalle avec les choix que vous avez déjà faits, sans poser de questions. |
| `rico update` | Reconstruit et réinstalle. À lancer après une mise à jour de Rico ou la modification d'un agent. |
| `rico status` | Liste vos projets, leurs outils d'IA et leurs tickets en cours. |
| `rico mode [agentic\|sdd]` | Change la [façon de travailler](spec-driven-development.md). |
| `rico connect` | Règle votre hébergeur de code, votre outil de tickets et votre outil de design. |
| `rico extend <name>` | Ajoute vos propres règles à un agent ou à une commande. |
| `rico tool [tool]` | Fait passer le projet à un autre outil d'IA : sauvegarde le dossier du projet dans un fichier, retire les liens de l'ancien outil, installe le nouveau. `--yes` ne demande rien. |
| `rico provider [provider]` | Change le fournisseur des modèles qui font tourner les agents (`claude`, `gpt`, `gemini`…), pour les outils qui vous laissent choisir : OpenCode, Kilo Code, GitHub Copilot. |
| `rico model <level\|agent> <model>` | Change le modèle d'un niveau (`strong`, `standard`, `fast`) ou d'un seul agent, puis reconstruit. Un tiret à la place du modèle rétablit la valeur par défaut. Sans arguments : identique à `rico models choose`. |
| `rico models [tool]` | Affiche les modèles que Rico connaît pour chaque outil d'IA. |
| `rico models choose [project]` | Redemande le modèle et l'effort des agents, puis reconstruit. Sans nom : le projet du dossier courant. |
| `rico set <project> <agent> <tool> <model> [effort]` | Fixe le modèle d'un seul agent. |
| `rico link <project> <folder>` | Relie un worktree git à un projet. |
| `rico backup [file.tgz]` | Sauvegarde vos dossiers de projet dans un seul fichier. |
| `rico uninstall [project]` | Retire Rico d'un projet. Vos notes sont conservées. |
| `rico --version` | Affiche la version. |

`update`, `connect`, `mode`, `tool`, `provider`, `model` et `uninstall` prennent le projet du dossier où vous vous trouvez quand vous n'en nommez aucun.

## `rico install`, question par question

Appuyez sur Entrée pour garder une valeur par défaut. Rien n'est écrit avant le récapitulatif final.

Les choix sont des listes où vous vous déplacez avec les flèches. Là où le terminal ne peut pas les dessiner (un script, un tube), Rico demande à la place des numéros sur une ligne.

1. **Langue** : anglais ou français. Les agents vous répondent et écrivent leurs fichiers dans cette langue.
2. **Façon de travailler** : Agentic workflow ou Spec Driven Development.
3. **Projet** : Rico trouve le dépôt et propose un nom. En Spec Driven Development, il demande aussi où ranger les specs dans votre dépôt.
4. **Outil d'IA** : une liste où vous en choisissez un. L'outil trouvé sur votre machine est déjà sélectionné : déplacez-vous avec les flèches, confirmez avec Entrée. Sans terminal où dessiner (un script, un tube), Rico affiche à la place des numéros à taper, et vous pouvez alors donner plusieurs outils.
5. **Modèles** : OpenCode, Kilo Code et GitHub Copilot donnent accès aux modèles de plusieurs éditeurs. Rico demande donc d'abord lesquels vous utilisez. Pour OpenCode, il demande lesquels se trouvent derrière : Claude, GPT, Gemini, GitHub Copilot, DeepSeek, Mistral, Grok, OpenRouter ou un autre fournisseur. Choisissez-en un, ou le modèle de votre session. Le modèle de chaque niveau de travail est ensuite proposé parmi ceux de ce fournisseur : vous le gardez, vous en choisissez un autre ou vous en tapez un. Puis, pour chaque outil d'IA, un tableau des agents avec leur modèle et leur effort. Entrée les garde tous. Pour en changer certains, cochez-les avec Espace, puis choisissez le modèle et l'effort de chacun dans une liste où la valeur recommandée est signalée. Vous pouvez aussi taper le nom d'un modèle que Rico ne connaît pas.
6. **Portée** : `project` installe dans ce dépôt seulement ; `global` rend les agents disponibles dans tous vos projets.
7. **Récapitulatif et confirmation.** Puis Rico installe.
8. **Worktrees** : Rico propose un hook git qui relie tout seul les nouveaux worktrees.
9. **Vos outils** : hébergeur de code, outil de tickets, outil de design. Voir « Connecter vos outils » ci-dessous.

`rico install` ne lit pas votre code : il faut pour cela votre outil d'IA. Il se termine donc en vous indiquant l'étape suivante, l'examen de l'architecture. Ouvrez votre outil d'IA dans le projet et lancez `/rico-init` une fois. Il lit votre code et soumet à votre approbation :

- l'architecture : les parties du projet, les couches, les décisions qui tiennent le code ensemble ;
- la fiche projet et les règles de chaque partie ;
- des agents dev propres à votre code, un par partie distincte (par exemple `rico-dev-mobile` pour une application Flutter et `rico-dev-api` pour un service Go), quand le projet en compte plusieurs.

## Ce que `rico install` installe

- Un dossier pour le projet dans `~/.rico/`, hors de tout dépôt.
- Tous les agents et toutes les commandes de Rico, chacun nommé `rico-<name>` (`/rico-build`, `rico-reviewer`…). Ainsi, aucun ne prend le nom d'une commande que votre outil d'IA possède déjà, comme `/plan` ou `/review`. Il n'y a rien à choisir : seul `dev-assistant` est écarté en Spec Driven Development, où vous ne codez pas.
- Des liens vers ce dossier dans votre dépôt, un par fichier, chacun masqué pour git sur votre machine.
- Si vous l'acceptez, un hook git qui relie tout seul les nouveaux worktrees.

`rico uninstall` retire tout cela et rien d'autre.

## Connecter vos outils

```sh
rico connect
```

Pour votre hébergeur de code (GitHub, GitLab, Bitbucket…), votre outil de tickets (Jira, Linear, Notion, issues…) et votre outil de design (Figma…), Rico cherche un moyen de l'atteindre, dans cet ordre :

1. **Une connexion que vous avez déjà** dans l'un de vos outils d'IA : Rico la réutilise et propose de l'ajouter à vos autres outils.
2. **Le connecteur officiel de l'outil** (un serveur MCP) : Rico le propose et ne l'ajoute qu'avec votre accord, après une sauvegarde du fichier de configuration.
3. **Un outil en ligne de commande ou un jeton d'API** : Rico vous indique seulement les options. Il n'installe rien et ne se connecte jamais à un compte. Faites le réglage vous-même, puis relancez `rico connect`.

Les jetons restent dans votre profil de shell ou votre trousseau, jamais dans les fichiers de Rico. Un outil qui n'est pas encore réglé est signalé comme tel : les agents vous posent alors la question au lieu d'essayer de l'installer.

## Ajouter vos propres règles

```sh
rico extend reviewer            # for this project
rico extend reviewer --global   # for all your projects
```

Cette commande crée un fichier et affiche son chemin (et l'ouvre dans votre éditeur quand `EDITOR` est défini). Écrivez-y vos règles en mots simples, par exemple « toujours vérifier les migrations de base de données ». L'agent ou la commande les lit à chaque exécution. Vos règles s'ajoutent à celles de Rico : elles ne peuvent pas retirer une règle de sécurité, comme demander avant un push.

## Mettre à jour et retirer

```sh
npm update -g rico-agent   # a new version of Rico
rico update                # then, in each project
```

```sh
rico uninstall             # removes the links and the hook
```

Votre dossier de projet dans `~/.rico/` est conservé. `rico backup` le sauvegarde dans un seul fichier.

---

Retour au [README](../README.md).
