# Les commandes en détail

Vous tapez ces commandes dans votre outil d'IA, dans le dépôt où vous avez lancé `rico install`.

Trois choses valent pour toutes :

- **Une commande s'arrête et demande.** À chaque arrêt, vous avez le choix entre « Valider », « Corriger » et « Arrêter », et vous pouvez toujours taper votre propre réponse.
- **Rien n'est public sans votre accord.** Aucun commit, push, pull request ou commentaire ne part tout seul.
- **Vous pouvez partir et revenir.** Le travail est enregistré dans des fichiers. `/rico-status` vous dit où vous en êtes.

Un `<ticket>` est une clé de votre outil de tickets (`PROJ-123`) ou une phrase.

## Réaliser un ticket

### `/rico-build <ticket>`

Le parcours complet, du ticket à la pull request.

1. **Analyse et plan.** L'analyste lit le ticket et le code, puis écrit le plan : de petites étapes, un commit pour chacune. **Arrêt : vous validez le plan.**
2. **Code.** Vous choisissez comment :
   - `step` : une étape à la fois. **Arrêt après chaque étape : vous validez le commit.**
   - `auto` : toutes les étapes à la suite, avec des commits locaux. Il s'arrête au premier problème et ne fait jamais de push.
   - `me` : vous écrivez le code, un assistant vous guide et vérifie votre diff. Agentic workflow uniquement.
3. **Revue.** Le relecteur lit tout ce qui a changé. Les problèmes sont corrigés, puis relus, jusqu'à ce qu'il n'en reste aucun.
4. **Ensuite, chacun vous est proposé :** une visite guidée des fichiers modifiés, la recette, la pull request.

Si une partie du travail est déjà faite (un affinage, un plan validé), `/rico-build` repart de là.

### `/rico-quick <ticket or sentence>`

Le parcours court, pour une petite correction.

1. L'analyste vérifie qu'elle est vraiment petite et écrit un plan court. **Arrêt : vous validez.**
2. Le code est écrit d'une traite, puis relu.
3. **Arrêt : vous validez le commit.** La pull request vous est proposée.

Si la correction grossit (un fichier hors du plan, une deuxième partie du code, un comportement que personne n'a décrit), Rico le dit et vous renvoie vers `/rico-build`.

### `/rico-plan <ticket>` et `/rico-do <ticket>`

Les deux moitiés de `/rico-build`, quand vous les voulez séparées.

- `/rico-plan` écrit l'analyse et le plan. Rien n'est codé.
- `/rico-do` code un plan validé et reprend à la première étape qui n'est pas faite. Sans plan, il propose d'en faire un.

## Avant le code

### `/rico-discover <idea>`

Pour une idée qui n'est pas encore un ticket.

1. Le pm met par écrit le problème et le résultat que vous voulez. **Arrêt.**
2. Vous l'explorez ensemble, dans la conversation.
3. Le pm propose trois à cinq options, chiffrées par l'analyste, avec une recommandation. **Arrêt : vous choisissez.**
4. Le pm écrit la décision : ce qui en fait partie, ce qui n'en fait pas partie, comment vous saurez que cela a marché. **Arrêt.**

Le résultat est un brief. À partir de là : `/rico-spec` en Spec Driven Development, ou des brouillons de tickets à affiner ou à réaliser.

### `/rico-design <topic or ticket>`

Trois usages, tous écrits dans un seul fichier que les autres agents lisent :

- `journeys` : le designer décrit les parcours utilisateur, les écrans, les états et les textes. Aucune maquette n'est nécessaire.
- `mockup` : le designer lit une maquette avec votre outil de design (Figma ou tout autre outil que vous avez connecté) et liste ce dont le code a besoin. Vous pouvez donner le lien.
- `review` : le designer compare ce qui a été construit avec la maquette.

Le designer ne modifie jamais rien dans votre outil de design.

### `/rico-epics <topic>`

Pour un sujet plus gros qu'un ticket.

1. Le pm propose des epics, l'analyste les chiffre et les ordonne, le pm décide. **Arrêt.**
2. Le po découpe chaque epic en premières stories. **Arrêt.**

Vous créez vous-même les epics et les stories dans votre outil de tickets. Chacune est ensuite affinée ou réalisée.

### `/rico-refinement <ticket>`

Pour un ticket gros ou flou.

1. Le po met par écrit le besoin et ses critères.
2. L'analyste regarde le code : ce qui est touché, les risques, ce à quoi personne n'a pensé.
3. Le po découpe le ticket et liste les questions ouvertes.

`/rico-slice` suit les mêmes étapes pour un besoin ou un epic.

## Relire et livrer

### `/rico-review`

Relit un diff local, une branche ou une pull request. Le relecteur ne modifie jamais le code. Après les corrections, il relit.

### `/rico-acceptance-testing`

Teste ce qui a été construit par rapport au ticket. Le qa propose les cas, puis vous choisissez qui les joue : le qa, vous avec des cas de test écrits, ou les deux. Vous recevez un rapport avec les preuves.

### `/rico-pr`

Le publisher écrit le titre et la description, en suivant le modèle de votre projet.

- **Arrêt : faire le push ?** Les vérifications passent d'abord. Jamais de push forcé.
- **Arrêt : créer ou mettre à jour la pull request ?**

Si vous corrigez la structure de la description, Rico propose de l'enregistrer comme modèle.

### `/rico-feedback`

Pour les commentaires d'une pull request.

- **Vous êtes l'auteur.** Pour chaque commentaire, l'analyste propose une correction, ou une réponse quand il en faut une. Vous validez, corrigez, passez ou arrêtez. Les corrections sont codées, commitées, puis poussées. Un fil appartient au relecteur : Rico ne le résout jamais et ne répond jamais « Fait ».
- **Vous êtes le relecteur.** Le relecteur lit le code et propose un commentaire simple par constat. Vous les validez un par un, puis la revue est publiée.

## Garder le projet en bon état

### `/rico-init`

Une fois par projet, et de nouveau quand le projet change beaucoup. Rico lit le code et écrit la fiche projet, les règles de chaque partie du code et les décisions d'architecture. Il peut proposer des agents dev qui connaissent une partie de votre projet.

### `/rico-architecture`

Enregistre une décision d'architecture, ou en révise une. Une décision remplacée est marquée, jamais supprimée. Vous validez chaque changement.

### `/rico-retro`

Après un ticket : ce qui s'est bien passé, ce qui s'est mal passé, ce qu'il faut retenir. Vous choisissez les notes à garder. Les tickets suivants les lisent.

### `/rico-status`

Dit où en est un ticket, ce qui le bloque et quelle commande lancer ensuite. Il ne fait que lire : aucun agent ne tourne, rien ne change.

## Trois garde-fous

**La traçabilité.** Pour chaque ticket, un tableau suit chaque règle énoncée par le ticket : l'étape du plan qui la couvre, le code, le test, la revue, le résultat de la recette. La description de la pull request dit ce qui n'est pas couvert.

**Le contrôle avant de coder.** Avant la première ligne de code, `/rico-do` vérifie que le plan est prêt : aucune question ouverte dont dépend une étape, chaque règle a une étape, chaque étape a ses fichiers et ses tests. S'il manque quelque chose, rien n'est codé et Rico propose une correction pour chaque manque. Vous pouvez les appliquer, les modifier, arrêter, ou coder quand même (les manques sont alors écrits dans la pull request).

**Un changement en cours de route.** Si un comportement que personne n'a décrit apparaît pendant le code, rien n'est codé pour lui. Rico propose la règle à ajouter. Avec votre accord, seule cette règle est ajoutée au plan et le travail reprend. Vous pouvez aussi l'écarter comme hors périmètre.

---

Les fichiers derrière tout cela : [contrats](../contracts/README.md). Retour au [README](../README.md).
