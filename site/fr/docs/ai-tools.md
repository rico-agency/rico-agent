# Outils d'IA

Rico écrit ses agents et ses commandes une seule fois, puis les installe au format de chaque outil d'IA que vous choisissez à `rico install`. Vous pouvez en choisir plusieurs : les mêmes commandes fonctionnent alors dans chacun.

## Le niveau de connaissance de chaque outil

| Niveau | Outils | Ce que cela veut dire |
|---|---|---|
| Référence | Claude Code, OpenCode, Codex | Rico est construit et vérifié d'abord avec ceux-ci. |
| Pas encore essayé | tous les autres outils du tableau ci-dessous | Écrit à partir de la documentation publique de l'outil. Les dossiers, les formats de fichier et les noms de modèle n'ont pas été vérifiés dans l'outil lui-même. |

`rico install` vous prévient quand vous choisissez un outil qui n'a pas encore été essayé. Merci de [signaler](https://github.com/rico-agency/rico-agent/issues) ce qui ne correspond pas : c'est le moyen le plus rapide de faire d'un outil un outil de référence.

## Première utilisation dans un outil d'IA

La première fois que vous utilisez un outil, vérifiez une fois ces cinq points, dans un dépôt où vous avez lancé `rico install` :

1. **Les commandes sont là.** Tapez `/rico-` et cherchez `/rico-plan`, `/rico-build`… Dans un outil sans commandes, cherchez des skills du même nom.
2. **Les agents sont là.** Demandez « quels agents as-tu ? » et cherchez `rico-reviewer`, `rico-analyst`… Dans un outil sans agents, cherchez les skills `rico-role-reviewer`, `rico-role-analyst`…
3. **Un agent démarre avec son modèle.** Lancez `/rico-review` sur un petit changement : le travail doit aller à `rico-reviewer`. Si l'outil refuse le nom du modèle, corrigez-le avec `rico set <project> reviewer <tool> <model>`.
4. **La lecture seule tient.** Après cette revue, `git status` ne montre aucun changement.
5. **Le même agent est repris.** Répondez à l'une de ses questions : la suite doit venir du même agent, avec ce qu'il a déjà lu.

Si le point 1 ou 2 échoue alors que `rico status` montre les liens, l'outil ne suit pas les liens symboliques. Merci de le signaler : cet outil a besoin de copies à la place des liens.

## Outils pris en charge

« → skills » veut dire que l'outil n'a pas cette notion : Rico installe donc un skill qui fait le même travail.

| Outil | Agents | Commandes | Skills |
|---|---|---|---|
| Claude Code | `.claude/agents` | `.claude/commands` | `.claude/skills` |
| OpenCode | `.opencode/agents` | `.opencode/commands` | `.opencode/skills` |
| Codex | `.codex/agents` (TOML) | → skills | `.agents/skills` |
| Antigravity | → skills | → skills | `.agents/skills` |
| Cursor | `.cursor/agents` | → skills | `.agents/skills` |
| Gemini CLI | `.gemini/agents` | `.gemini/commands` (TOML) | `.agents/skills` |
| GitHub Copilot | `.github/agents` | → skills | `.agents/skills` |
| Devin / Windsurf | `.devin/agents` | `.devin/workflows` | `.agents/skills` |
| Kilo Code | `.kilo/agents` | `.kilo/commands` | `.agents/skills` |
| JetBrains Junie | `.junie/agents` | `.junie/commands` | `.agents/skills` |
| Kiro | `.kiro/agents` | `.kiro/prompts` | `.kiro/skills` |
| Qwen Code | `.qwen/agents` | `.qwen/commands` | `.agents/skills` |
| Factory Droid | `.factory/droids` | `.factory/commands` | `.agents/skills` |
| Augment (Auggie) | `.augment/agents` | `.augment/commands` | `.agents/skills` |
| Pi | → skills | `.pi/prompts` | `.agents/skills` |
| Cline | → skills | → skills | `.cline/skills` |
| Grok Build (terminal) | → skills | → skills | `.grok/skills` |
| Amp, Goose, Zed, Crush, Mistral Vibe | → skills | → skills | `.agents/skills` |

Non pris en charge : Aider et Continue (ni skills ni agents documentés), Roo Code (abandonné).

## Modèles

Chaque agent a un niveau : fort, standard ou rapide. Rico traduit ce niveau en un modèle de votre outil, et `rico install` montre le tableau avant d'installer. Pour le voir ou le changer plus tard :

```sh
rico models                                   # the models Rico knows, per tool
rico models choose                            # choose again the model and effort of the agents
rico model strong fable                       # change the model of a level: strong, standard or fast
rico model dev opus                           # or of one agent; a dash goes back to the default
rico set <project> <agent> <tool> <model>     # name a model for one agent, on a tool you name
```

## Changer d'outil ou de fournisseur

```sh
rico tool opencode       # switch the project to another AI tool
rico provider gpt        # change whose models run the agents: claude, gpt, gemini…
```

`rico tool` enregistre d'abord le dossier du projet dans `~/rico-backup-<project>-<old tool>-<date>.tgz`, puis retire du dépôt les liens de l'ancien outil, demande les modèles du nouveau et l'installe. Vos agents, vos règles, votre mémoire et vos tickets ne bougent pas : ils sont dans `.rico/`, partagé par tous les outils. Les modèles que vous aviez choisis pour l'ancien outil restent enregistrés : si vous y revenez, vous les retrouvez. Vos propres fichiers dans le dossier de l'ancien outil ne sont jamais touchés. Lancez ensuite `rico connect` si votre hébergeur de code, vos tickets ou votre outil de design passent par des serveurs MCP : ils se règlent outil par outil.

`rico provider` sert aux outils dont les modèles viennent de vos propres fournisseurs (OpenCode, Kilo Code, GitHub Copilot) : il règle les trois niveaux sur les modèles de ce fournisseur, et tous les agents suivent. Un outil qui a ses propres modèles, comme Claude Code ou Codex, n'a pas de fournisseur à choisir : changez plutôt d'outil.

Rico a une liste de modèles pour Claude Code, Codex, Cursor, Gemini CLI, Devin, Junie, Qwen Code, Factory Droid et Augment. Dans les autres outils, les agents utilisent le modèle de votre session, sauf si vous en nommez un avec `rico set`.

**GitHub Copilot** donne accès aux modèles de plusieurs éditeurs. `rico install` demande donc lesquels vos agents utilisent : Claude, GPT, Gemini, ou Grok, Kimi et MAI Code. Choisissez-en un, puis gardez ou changez le modèle proposé pour chaque niveau de travail. Ou gardez le modèle de votre session. Changez à tout moment avec `rico models choose`.

**Kilo Code** fonctionne comme OpenCode, avec un choix de plus : les modèles de la Kilo Gateway, ou ceux d'un fournisseur dont vous avez une clé.

**OpenCode** est aussi un cas à part : ses modèles viennent des fournisseurs que vous avez configurés. `rico install` demande donc lesquels sont derrière.

| Réponse | Ce que les agents utilisent |
|---|---|
| L'un de Claude, GPT, Gemini, GitHub Copilot, DeepSeek, Mistral, Grok, OpenRouter | Rico propose un modèle de ce fournisseur pour chaque niveau de travail : le travail le plus difficile, le code de tous les jours, les tâches rapides. Vous le gardez, vous en choisissez un autre, ou vous tapez le vôtre. GitHub Copilot liste tous les modèles qu'il propose (Claude, GPT, Gemini, Grok, Kimi, MAI). Les noms viennent du catalogue public models.dev ; si l'un d'eux est refusé, `/models` dans OpenCode liste les vôtres. |
| Un autre fournisseur | vous nommez vous-même le modèle de chaque niveau, sous la forme `provider/model` |
| Le modèle de votre session | aucun modèle n'est réglé : chaque agent tourne sur le modèle que vous utilisez. C'est le choix par défaut, et il marche toujours. Choisissez des modèles plus tard avec `rico models choose`. |

## Les agents qui ne doivent pas écrire

Certains agents, comme le relecteur, ne doivent jamais modifier votre code. La force de cette garantie dépend de l'outil :

| Garanti par | Outils |
|---|---|
| Un vrai réglage de l'outil | Cursor, Factory Droid, OpenCode (permissions) |
| Les outils d'écriture de fichiers sont retirés | Claude Code, Kilo Code, Junie, Qwen Code, Augment, Gemini CLI |
| Une simple consigne dans le prompt | Codex, Copilot, Devin, Kiro, et les outils où les agents sont des skills |

Dans le dernier groupe, gardez actives les demandes de confirmation de votre outil.

## Ajouter un outil

Un outil est une entrée de `config/tools.json`. Quand il lit des agents en Markdown avec un en-tête YAML, l'ajouter ne demande aucun code : voir [CONTRIBUTING](../CONTRIBUTING.md).

---

Retour au [README](../README.md).
