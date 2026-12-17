---
name: review
description: Revue de code (diff local, branche, MR ou PR). À utiliser dès que l'utilisateur demande une review, une revue, une relecture ou la vérification d'une MR, quelle que soit la formulation, sauf une revue guidée ou pas à pas.
argument-hint: "[numéro de MR, branche ou rien pour le diff courant]"
---

# Revue de code

**Fiche projet** : lire d'abord `.rico/PROJET.md` à la racine du dépôt (`.rico/` est le « dossier projet », un lien vers des fichiers hors git), puis `.rico/ARCHITECTURE.md` et `.rico/AGENTS.md`. Sans fiche, partir des `AGENTS.md`, `CONTRIBUTING.md` et `README.md` du dépôt, et le noter dans les angles morts.

Suivre ces étapes dans l'ordre, sans rendre de constat avant la fin de l'étape 3.

## 1. Cerner le changement

- Sans argument : diff de la branche courante contre sa cible. Lancé par `build` : `git diff <baseline_revision>..HEAD` de `PLAN.md`.
- Numéro de MR ou de PR : la lire avec l'outil de la fiche (`glab`, `gh`…), diff et fils de discussion.
- Autre branche que la courante : la lire dans un worktree comme le dit la fiche, sans toucher au checkout principal ; proposer de le supprimer à la fin.
- Lister les zones touchées (table de la fiche).
- Ticket : partir de `.rico/tickets/<CLE>/ANALYSE.md` s'il existe ; sinon lire le ticket avec l'outil de la fiche. UI touchée sans analyse : relever le lien de maquette ; sans lien, le demander (un agent l'écrit en tête de son rendu).

## 2. Lire les références, en entier

- Par zone touchée : sa règle et ses références (table de la fiche).
- Les notes de revue et de mémoire que la fiche liste pour toute revue, et celles pour l'UI si elle est touchée.

## 3. Vérifier

Passer le diff à trois lentilles, chacune séparément et dans cet ordre :

1. **Cas limites** : vide, null, erreurs, droits, concurrence, données anciennes, i18n, plus les cas propres au projet listés dans la fiche.
2. **Trous de vérification** : chaque règle de gestion du ticket a un test qui échouerait sans le code ; régressions par rapport à la branche cible ; chaque angle mort de `PLAN.md` traité ou accepté.
3. **Conformité** : d'abord chaque décision `D-n` de `.rico/ARCHITECTURE.md` qui concerne les zones touchées, contrôlée comme le dit sa ligne « Vérifiable par » (un constat cite la décision : « viole D-1 ») ; les contrats de l'index modifiés et leurs consommateurs ; puis règles et références de chaque zone, règles d'équipe de `.rico/AGENTS.md`.

UI : comparer à la maquette format par format, comme le décrit la fiche. Si la MR n'est pas de l'utilisateur, ne relever que le code.

## 4. Rendre la revue

- La liste des références lues.
- Les constats du plus grave au moins grave, chacun avec fichier, ligne, problème et scénario concret qui le déclenche. Pas de constat sans scénario.
- Architecture : tableau des décisions `D-n` concernées, respectée / violée / non vérifiable.
- UI : tableau format par élément (présent, conforme, écart).
- « Angles morts » : ce qui n'a pas pu être vérifié et pourquoi (ticket ou maquette absents, outil inaccessible, format non vu, test ou build non lancé, fichier généré non relu). « Aucun » seulement si tout a été couvert.
- Ne rien corriger ni poster sans accord de l'utilisateur.

## 5. Repasse

Quand des constats ont été corrigés, relancer le même `reviewer` sur le diff des corrections (depuis le commit de la revue précédente), avec la liste des constats traités : pour chacun, corrigé, partiellement ou non corrigé, puis les nouveaux constats et angles morts. Recommencer tant qu'il reste des constats à corriger ; au-delà de deux repasses, demander avant de continuer.
