---
name: feedback
description: Retours de revue d'une PR / MR, dans les deux sens — si l'utilisateur est l'auteur, publisher relève les fils, analyste propose pour chacun une correction ou, seulement si nécessaire, un commentaire, l'agent de dev applique, publisher pousse et commente, sans jamais résoudre un fil ; si l'utilisateur fait la revue d'une PR d'un autre, reviewer relit, chaque constat devient un commentaire simple validé un à un, publisher publie la revue et son verdict, puis suit les réponses de l'auteur. À utiliser quand l'utilisateur lance /feedback, ou demande de traiter les retours de sa PR, ou de faire, publier ou suivre la revue d'une PR.
argument-hint: "[numéro de PR/MR, sinon celle de la branche courante]"
---

# Feedback

**Le fil appartient au reviewer** : c'est lui qui le valide et le résout. Auteur, on ne résout jamais un fil. Reviewer, l'utilisateur peut résoudre les fils qu'il a ouverts, seulement quand il le valide.

Tout se passe dans la session principale, qui fait passer le travail d'un agent à l'autre et pose les questions une à la fois. Garder l'identifiant de session de chaque agent pour le relancer. Rien n'est publié, poussé, approuvé ni résolu sans « Valider ».

Chaque question propose « Valider », « Corriger », « Arrêter », au plus une option propre, et un champ libre « Autre ».

## 0. Qui est l'utilisateur sur cette PR ?

PR/MR : l'argument, sinon celle de la branche courante. Comparer son auteur à l'utilisateur connecté (`gh api user` / `glab api user`), et regarder s'il a déjà relu la PR (fils ouverts par lui, revue déjà publiée).

- Auteur → **A. Traiter les retours de ma PR**.
- Pas auteur, pas encore de revue de sa part → **B. Faire la revue**.
- Pas auteur, revue déjà publiée → **C. Suivre ma revue**.

Annoncer le cas retenu avec sa raison ; l'utilisateur peut en choisir un autre par « Autre ».

## A. Traiter les retours de ma PR

### A1. Relevé — `publisher`

Lancer `publisher` en phase « relevé des retours » sur la PR/MR (argument, sinon celle de la branche courante). Clé du ticket : tirée de la branche ou de la PR.

### A2. Analyse — `analyste`, mode « feedback »

Lancer `analyste` en mode « feedback » avec `.rico/pr/<CLE>-retours.md`. Montrer le tableau des fils (n°, auteur, `fichier:ligne`, retour en une ligne, correction ou réponse), puis passer au premier fil.

### A3. Un fil à la fois

Montrer : `n/total · auteur · fichier:ligne` avec le lien ; le retour en entier et les réponses déjà faites ; le code actuel ; l'avis en deux phrases ; la proposition (diff, éventuellement avec un commentaire s'il est nécessaire ; ou commentaire seul).

Question « Et pour ce fil ? » : « Valider » (la proposition est retenue ; le fil, lui, reste au reviewer), « Corriger » (l'utilisateur donne une instruction : relancer le même `analyste` sur ce fil avec l'instruction, montrer, reposer la question), « Arrêter » (on passe à l'étape A4 avec ce qui est validé), plus « Passer » (fil sans action). Noter la décision.

### A4. Appliquer et committer — agent de dev de la zone

Pour chaque zone ayant des corrections validées, lancer son agent de dev (table des zones de la fiche ; à défaut `dev`) avec les diffs validés à appliquer **exactement**, et rien d'autre. Vérifier ici : le diff ne contient que ces corrections, l'analyse et les tests passent.

Commit : message au format de la fiche, qui nomme les retours traités, et fichiers. Question : « Valider » (committer, sans `Co-Authored-By`), « Corriger » (le message), « Arrêter ».

### A5. Push — `publisher`

Relancer `publisher` en phase « vérification avant push », montrer branche et commits. Question « Je pousse ? » : « Valider » (phase « push, validé par l'utilisateur »), « Arrêter » (les commentaires qui accompagnent une correction ne seront pas publiés).

### A6. Commentaires — `publisher`

On ne répond pas « Done » : un fil corrigé n'a pas de message. S'il n'y a aucun commentaire retenu, sauter cette étape. Sinon, montrer les commentaires retenus, fil par fil. Question « Je publie ces commentaires ? » : « Valider » (phase « commentaires, validé par l'utilisateur », en disant si le push est fait), « Corriger » (un commentaire à revoir : retour à l'`analyste` sur ce fil), « Arrêter » (rien n'est publié ; les textes restent dans `.rico/pr/<CLE>-retours.md`). Jamais de fil résolu.

### A7. Bilan

Fils corrigés (avec le commit), fils commentés, fils passés, ce qui n'a pas été vérifié. Proposer une repasse du `reviewer` sur les corrections si elles sont importantes, et `/retro` si des retours reviennent souvent.

## B. Faire la revue d'une PR d'un autre

Seulement le code compte : ni le format des commits, ni la description, ni l'état local de l'auteur. Ton des commentaires : simples, courts, bienveillants, compréhensibles ; pour chacun, le problème, un scénario concret qui le déclenche et une suggestion ; une question plutôt qu'un ordre quand on n'est pas sûr ; pas de remarque de goût gratuite (préfixer `nit :` si on en garde une), pas d'emoji.

### B1. Lire

La lire sans toucher au checkout de l'utilisateur : worktree sur la branche de la PR (`git fetch`, `git worktree add …`, `rico link <projet> <worktree>`), comme le dit le skill `review`. Lancer `reviewer` sur la PR (diff contre sa cible, fils existants, ticket et maquette s'ils sont liés). Garder son identifiant de session.

### B2. Un constat à la fois

Montrer le tableau des constats (n°, gravité, `fichier:ligne`, une ligne). Puis pour chacun : le code concerné, le constat et son scénario, et le **commentaire proposé** tel qu'il sera publié (avec suggestion de code si elle est courte).

Question « Je garde ce commentaire ? » : « Valider », « Corriger » (instruction : reformuler, adoucir, transformer en question, retirer la suggestion… ; le même `reviewer` revoit), « Arrêter » (on passe au verdict avec ce qui est retenu), plus « Passer » (constat non publié).

L'utilisateur peut ajouter ses propres remarques par « Autre » : les reformuler au même ton et les rattacher à un `fichier:ligne`.

### B3. Verdict

Proposer un verdict selon les constats retenus, avec un court message d'ensemble (ce qui est bien, ce qui bloque) : « Commenter » (remarques sans blocage), « Demander des changements » (au moins un constat bloquant), « Approuver » (rien de bloquant). Question : « Valider » (le verdict proposé), « Corriger » (un autre verdict ou un autre message), « Arrêter » (rien n'est publié ; tout reste dans `.rico/pr/<CLE ou n°>-revue.md`). Ne jamais approuver si l'utilisateur ne l'a pas choisi.

### B4. Publier

Relancer `publisher` en phase « revue, validée par l'utilisateur » : un commentaire par ligne concernée et le message d'ensemble, en une seule revue avec le verdict. Vérifier les liens, proposer de supprimer le worktree.

## C. Suivre ma revue

### C1. Relevé

Relancer `publisher` en phase « suivi de revue » : mes fils ouverts, les réponses de l'auteur, les commits poussés depuis ma revue.

### C2. Repasse

Relancer `reviewer` (même session si possible) sur les commits ajoutés depuis la revue, avec mes fils : pour chacun, corrigé, partiellement, non corrigé, ou réponse de l'auteur à évaluer ; puis les nouveaux problèmes introduits.

### C3. Un fil à la fois

Proposer : « Résoudre » (corrigé, ou réponse convaincante), « Relancer » (commentaire court et simple : ce qui manque encore), ou « Attendre ». Question : « Valider » (la proposition), « Corriger » (instruction), « Arrêter », plus « Passer ».

### C4. Publier et verdict

Montrer ce qui sera publié (commentaires de relance, fils à résoudre, nouveaux constats éventuels) et le verdict mis à jour. Question : « Valider » (`publisher` en phase « suivi, validé par l'utilisateur »), « Corriger », « Arrêter ». Approuver seulement si l'utilisateur le choisit.
