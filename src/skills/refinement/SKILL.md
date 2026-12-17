---
name: refinement
description: Préparation d'un refinement d'un ou plusieurs tickets — le po cadre, l'analyste vérifie le code et ses angles morts, le po découpe en fonctionnel et/ou technique, en parallèle ou en séquence ; après la réunion, consigne les réponses. À utiliser quand l'utilisateur lance /refinement ou demande de préparer un refinement, une estimation, un découpage ou les questions d'un ticket.
argument-hint: "<CLE> [<CLE> …] [lien maquette]"
---

# Refinement

**Arrêts** : chaque arrêt pose une seule question avec toujours les mêmes options de base — « Valider », « Corriger » (l'utilisateur précise quoi), « Arrêter » — au plus une option propre à l'arrêt quand elle est utile (indiquée ci-dessous), et toujours un champ libre « Autre » (l'outil de question l'ajoute souvent de lui-même ; sinon, écrire « ou réponds librement »). Une réponse libre est lue et suivie : changer de mode, poser une question, demander une vérification, etc.

Lire d'abord `.rico/PROJET.md`. Tout se passe dans la session principale : un agent ne lance pas d'autre agent, c'est toi qui fais passer les rendus. Rien n'est posté sur l'outil de tickets sans accord de l'utilisateur.

Plusieurs tickets : dérouler les étapes 1 à 3 pour chacun, les tickets en parallèle entre eux.

## 1. Cadrage — `po`, phase 1

Lancer `po` en phase « cadrage » avec le ticket et le lien de maquette s'il est donné. Garder son identifiant de session : la phase 2 le reprend.

- « Lien maquette absent du ticket » et UI touchée : demander le lien à l'utilisateur, puis relancer le même `po`.
- Contrôler `CADRAGE.md` : critères numérotés, demandes à l'analyste concrètes.

## 2. Vérification du code — `analyste`, mode refinement

Lancer `analyste` en mode « refinement » avec le chemin de `CADRAGE.md`. Contrôler `ANALYSE-REFINEMENT.md` : chaque demande du po a une réponse, deux ou trois preuves vérifiées ici dans le code.

## 3. Découpage — `po`, phase 2

Relancer **le même** `po` (même session) en phase « découpage », avec le chemin de `ANALYSE-REFINEMENT.md`. Contrôler `REFINEMENT.md` : chaque critère du cadrage est dans une story, chaque story séquentielle dit après quoi et pourquoi, pas de cycle de dépendances.

## 4. Présenter

Plusieurs tickets : tableau ticket, découpage, nombre de stories (asynchrones / séquentielles), complexité, questions bloquantes, dépendances entre tickets.

Par ticket : le besoin, le type de découpage et pourquoi, les stories avec leur ordre (schéma), les risques de l'analyste, les questions par interlocuteur avec l'option recommandée. Liens vers `CADRAGE.md`, `ANALYSE-REFINEMENT.md` et `REFINEMENT.md`.

Question : « Valider », « Corriger » (relancer le même `po` avec la remarque), « Arrêter », plus « Revérifier un point » (relancer `analyste` sur ce point, puis le `po`).

## 5. Réponses, pendant ou après la réunion

Quand l'utilisateur donne des réponses, même sans refaire la préparation :

- Dans `REFINEMENT.md`, ajouter une entrée datée au journal (n°, réponse, source, date) et mettre à jour le statut et la réponse dans le tableau.
- Si une réponse change le découpage ou l'ordre, relancer le `po` en phase 2 avec la réponse ; si elle demande une vérification du code, relancer d'abord `analyste`. Le dire en une phrase.
- Si le ticket a déjà un `PLAN.md`, signaler les étapes touchées sans les modifier.
- Sur demande : la liste des questions `ouvertes` ou `reportées` par interlocuteur, et un commentaire récapitulatif proposé sans être posté.

`/build` partira ensuite de `REFINEMENT.md` et de l'analyse.
