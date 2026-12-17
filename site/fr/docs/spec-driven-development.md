# Deux façons de travailler

Rico travaille de l'une de ces deux façons. Vous choisissez à `rico install`, juste après la langue, et vous pouvez changer plus tard :

```sh
rico mode sdd        # Spec Driven Development
rico mode agentic    # Agentic workflow
```

## Laquelle choisir

| | Agentic workflow | Spec Driven Development |
|---|---|---|
| La source de vérité | le ticket | une spec écrite |
| Ce qui reste après la livraison | le code et les tests | le code, les tests et la spec |
| Qui écrit le code | les agents, ou vous avec un guide | les agents, toujours |
| Ce qui va dans votre dépôt | rien | les specs, l'architecture et les règles, après votre validation |
| Convient bien quand | les tickets sont clairs et vivent peu de temps | une fonctionnalité vit longtemps et doit rester documentée |

Les agents et la plupart des commandes sont les mêmes dans les deux. Spec Driven Development ajoute des règles à chaque agent et une commande, `/rico-spec`.

## Agentic workflow

Le ticket dit quoi faire. Le parcours habituel :

1. `/rico-refinement <ticket>` si le ticket est gros ou flou.
2. `/rico-build <ticket>` : plan, code, revue, tests, pull request.

Les plans et les analyses sont des fichiers de travail. Ils restent hors de git et peuvent être jetés une fois le ticket livré.

## Spec Driven Development

La spec dit ce que la fonctionnalité doit faire, sous forme d'exigences numérotées (`R-1`, `R-2`…), chacune avec des critères que vous pouvez vérifier sans lire le code. Tout le reste en découle :

1. `/rico-spec <feature>` : le po écrit la spec, l'analyste la vérifie, vous la validez.
2. `/rico-plan <ticket>` : chaque étape du plan nomme les exigences qu'elle couvre.
3. `/rico-do <ticket>` : les agents écrivent tout le code. Vous ne codez pas et rien ne vous est demandé à chaque étape, sauf si vous le demandez avec `step`.
4. La revue se fait par rapport à la spec, les tests de recette viennent de ses critères, et la pull request liste les exigences livrées.

### L'historique d'une spec

Chaque spec se termine par son historique : une ligne par exigence ajoutée, modifiée ou supprimée, avec la date, le ticket et la raison. Une exigence modifiée y garde son ancienne formulation.

| Date | Ticket | Ce qui a changé | Pourquoi |
|---|---|---|---|
| 2026-03-02 | SHOP-212 | R-4 modifiée (avant : « un panier expire après 24 h ») | Le service juridique a demandé 7 jours |
| 2026-01-15 | SHOP-180 | création : R-1 à R-5 | Première version |

Une ligne n'est écrite que lorsque vous validez le changement, et n'est jamais réécrite ensuite. Six mois plus tard, elle répond à la question « pourquoi est-ce que cela marche ainsi ? » sans fouiller dans git.

### Les petits changements n'ont pas besoin de la spec

Tout ne passe pas par une spec. Posez-vous une question : après ce changement, la spec dit-elle encore la vérité sans être modifiée ?

| Le changement | Ce qu'il faut lancer |
|---|---|
| Un bug (le code ne fait pas ce que dit la spec), un refactoring, un libellé, une dépendance, des tests | `/rico-quick <ticket>`, ou `/rico-plan` si ce n'est pas petit. La spec n'est pas touchée. |
| Ce que la fonctionnalité doit faire change, ou personne ne sait le dire | `/rico-spec <feature>` d'abord. |

La revue vous protège quand même : un petit changement qui se révèle modifier un comportement est bloqué et renvoyé vers la spec.

### Où vivent les specs, l'architecture et les règles

Dans votre dépôt, dans un dossier d'équipe que vous choisissez à `rico install` (`_rico` par défaut). Ils sont commités et poussés avec le code, après votre validation : ils suivent donc vos branches et arrivent jusqu'à votre équipe.

Le dossier est créé dès que vous choisissez cette façon de travailler, avec l'architecture et les règles de votre projet et un `specs/INDEX.md` vide : git les voit comme nouveaux, et vous les commitez quand vous voulez. Ce dossier est la seule chose que Rico écrit dans votre dépôt. Les tickets, les plans et les rapports restent hors de git.

```
_rico/
├── ARCHITECTURE.md           the decisions D-n the specs and the plans cite
├── DESIGN.md                 optional: the design system, with its rules U-n
├── rules/<zone>.md           the rules of each part of the code
└── specs/
    ├── INDEX.md              the list of specs and their status
    ├── PRODUCT.md            optional: what every feature shares
    └── <feature>/
        ├── SPEC.md           the requirements
        ├── UX.md             optional: journeys, screens and states of the feature
        └── SOURCES.md        only after an import: what existed before
```

L'architecture et les règles suivent la façon de travailler : `rico mode sdd` les déplace de votre dossier de projet vers le dépôt, et `rico mode agentic` les recopie hors de git, en laissant la copie du dépôt telle quelle. L'UX d'une fonctionnalité est écrite à `/rico-spec`, une fois la spec validée, à partir des parcours et de la lecture de maquette que `/rico-design` a produits pour le ticket : seul ce qui dure est gardé, chaque écran et chaque état étant relié à son exigence. Le design system est écrit par `/rico-design system`, à partir de vos documents de design, de votre outil de design et du thème de votre code : il renvoie à vos documents au lieu de les copier, et les specs et les revues UX citent ses règles. Vos agents, leurs modèles, le fichier de règles de votre équipe (`AGENTS.md`), la fiche projet et la mémoire ne sont jamais partagés : ils restent dans votre dossier de projet.

### Aller plus loin avec `/rico-spec`

| Commande | Elle sert à |
|---|---|
| `/rico-spec <feature>` | Écrire une spec, ou en modifier une. Les numéros d'exigence ne changent jamais et ne sont jamais réutilisés. |
| `/rico-spec import [folder]` | Donner une spec à une fonctionnalité qui existe déjà. Rico lit vos documents et votre code, montre où ils s'accordent et où ils se contredisent, et vous tranchez chaque contradiction. Vos documents ne sont jamais modifiés. |
| `/rico-spec audit [feature]` | Vérifier que le code fait toujours ce que dit la spec, exigence par exigence. Pour chaque écart, vous décidez : corriger le code, modifier la spec, ou plus tard. |
| `/rico-spec product` | Écrire ce que toutes les fonctionnalités partagent : les utilisateurs, le vocabulaire, et des exigences comme la rapidité ou l'accessibilité, chacune avec une mesure. |

---

Retour au [README](../README.md).
