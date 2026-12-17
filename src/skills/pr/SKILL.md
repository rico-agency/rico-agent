---
name: pr
description: Publication pour la revue — un seul agent, publisher, établit les conventions de PR du projet, rédige titre et description selon le modèle, vérifie la branche, pousse et crée ou met à jour la PR / MR ; chaque étape publique seulement sur accord de l'utilisateur. À utiliser quand l'utilisateur lance /pr, accepte la PR proposée par /build, ou demande de préparer, rédiger, pousser ou créer une PR ou une MR.
argument-hint: "[<CLE> | numéro de PR/MR]"
---

# PR

Un seul agent : `publisher`. Le lancer une fois, garder son identifiant de session, et relancer **le même** à chaque phase en lui disant laquelle, avec la décision de l'utilisateur. Il ne pose pas de question : c'est la session qui les pose.

Chaque question propose « Valider », « Corriger », « Arrêter », au plus une option propre, et un champ libre « Autre ».

Clé du ticket : argument, ou tirée du nom de branche. Depuis `/build`, transmettre aussi le rendu du `reviewer` et le chemin du rapport de recette.

## 1. Conventions (au premier usage du projet)

Si le modèle `.rico/modeles/PR.md` n'est pas encore validé, lancer `publisher` en phase « conventions ». Montrer ce qu'il a trouvé, chaque convention avec sa source, et ses propositions pour le reste.

Question : « Valider », « Corriger » (l'utilisateur précise), « Arrêter », plus « Partir d'une PR existante » (l'utilisateur en donne une, le même agent en tire les conventions). Une réponse vide garde la proposition, et le dire.

Puis relancer `publisher` : « conventions validées par l'utilisateur : <liste> » → il les enregistre. Elles ne seront plus redemandées pour ce projet.

## 2. Rédaction

Relancer `publisher` en phase « rédaction ». Montrer le titre et la description en entier, puis les `À compléter`.

Question « La description te va ? » : « Valider », « Corriger » (il reprend), « Arrêter », plus « Compléter les À compléter » (poser les questions, puis le relancer avec les réponses).

**Enregistrer pour les prochaines PR** : si les corrections ont touché la structure ou une convention (section, ordre, titre, langue, labels, relecteurs, branche cible, ton), ou si `publisher` a proposé une évolution du modèle, montrer le diff du modèle. Question « J'enregistre ce modèle pour les prochaines PR ? » : « Valider » (le relancer : « enregistrer le modèle, validé par l'utilisateur »), « Arrêter », plus « Seulement pour cette PR ».

## 3. Push

Relancer `publisher` en phase « vérification avant push » et montrer : branche, remote, cible, commits qui partiraient, retard sur la cible, réécriture d'historique, PR déjà ouverte. S'il reste du non-commité ou si la branche est la cible ou protégée : le dire et s'arrêter.

Question « Je pousse la branche ? » : « Valider », « Arrêter » (rien n'est poussé ; le texte reste dans `.rico/pr/<CLE>.md`), plus « Mettre à jour depuis la cible d'abord » (demander rebase ou merge). Sur « Valider », relancer `publisher` en phase « push, validé par l'utilisateur » (avec `--force-with-lease` seulement s'il l'a annoncé). Conflit ou hook en échec : montrer et s'arrêter.

## 4. Création de la PR/MR

Montrer exactement ce qui sera envoyé : titre, branche source et cible, labels, relecteurs, brouillon, création ou mise à jour d'une PR existante.

Question « Je crée la PR ? » : « Valider », « Arrêter » (la branche reste poussée ; rendre la commande ou le lien pour la créer plus tard), plus « En brouillon ». Sur « Valider », relancer `publisher` en phase « création, validée par l'utilisateur ».

Vérifier le lien rendu avant de l'annoncer. Proposer de suivre la CI si elle se lance, sans l'attendre d'office.

Rendre : le lien de la PR/MR, ce qui a été poussé, ou ce qui reste à faire avec la commande correspondante.
