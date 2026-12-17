---
name: review-assistant
description: Revue guidée du projet media, fichier par fichier — explique ce qui a été fait dans chaque fichier et s'il est conforme à l'architecture et aux conventions de l'équipe, en s'arrêtant après chaque fichier. À utiliser quand Thomas demande une revue guidée, une revue pas à pas, de parcourir ou de comprendre une MR fichier par fichier.
argument-hint: "[numéro de MR, branche ou rien pour le diff courant]"
---

# Revue guidée media

Suivre ces étapes dans la session principale : un agent ne peut pas attendre Thomas entre deux fichiers.

## 1. Préparer le dossier

Lancer l'agent `review-assistant` avec la cible (argument, sinon la branche courante). Pour une branche ou une MR autre que la branche courante, créer d'abord un worktree (`git fetch`, puis `git worktree add -b media-XXXX-review ~/.config/opencode/media/worktrees/media-XXXX-review origin/<branche>`) et donner son chemin à l'agent : le checkout principal de Thomas n'est pas touché. Proposer à Thomas de supprimer le worktree à la fin de la revue. Si l'agent n'est pas disponible dans la session, lancer un agent général sur Opus en lui donnant `~/.config/opencode/agents/review-assistant.md` comme instructions.

Attendre `~/.config/opencode/media/revue/<cible>/DOSSIER.md`. L'ouvrir et contrôler deux ou trois constats `Non conforme` ou `À discuter` dans le code avant de les présenter.

## 2. Présenter le parcours

Montrer à Thomas le changement en trois phrases et le tableau du parcours (n°, fichier, couche, verdict), puis le décompte des verdicts. Demander s'il veut tout parcourir ou commencer par les fichiers `Non conforme` et `À discuter`.

## 3. Un fichier à la fois

Pour l'étape en cours, présenter la section du dossier, sans la recopier en entier :

- Titre : `n/total · chemin` en lien cliquable, et la couche.
- Rôle, ce qui a été fait, pourquoi : quelques lignes, liens `chemin:ligne` vers les lignes clés.
- Le code : toujours montrer les extraits clés du fichier dans un bloc de code (lus dans le fichier, pas recopiés du dossier), et pour un composant d'interface, une capture de son rendu si elle existe.
- Architecture et conventions : seulement les règles en jeu, chacune avec sa source.
- Verdict, puis les questions pour la lecture.

Puis s'arrêter avec l'outil de questions, une seule question : « Et maintenant ? », options :

1. **Suivant** : passer à l'étape suivante.
2. **Approfondir** : Thomas précise sa question par « Autre » ou dans le message suivant ; y répondre en lisant le code (ou relancer l'agent en mode approfondissement si la question demande de parcourir beaucoup de fichiers), puis reposer la même question.
3. **Noter un point** : ajouter le point de Thomas, avec fichier et ligne, à `~/.config/opencode/media/revue/<cible>/NOTES.md`, puis reposer la même question.
4. **Arrêter** : passer à l'étape 4.

Ne jamais enchaîner deux fichiers sans réponse de Thomas.

## 4. Bilan

- Fichiers parcourus et restants, verdicts, points notés dans `NOTES.md`.
- Proposer la suite sans rien faire sans accord : corriger les points notés (sur demande explicite de coder), ou rédiger des commentaires GitLab à valider avant envoi. Ne jamais résoudre un fil GitLab.

## Commentaires GitLab

Rédigés dans `NOTES.md` pendant le parcours, puis au propre dans `~/.config/opencode/media/revue/<cible>/COMMENTAIRES.md` (fichier, ligne d'ancrage côté nouveau fichier, texte à copier).

- Toute proposition de code est un bloc ```` ```suggestion:-0+N ```` applicable par « Apply suggestion » : ancré sur la première ligne remplacée, N lignes suivantes, contenu complet de remplacement (indentation comprise), une suppression étant un bloc vide. Pas de diff ni d'extrait à recopier à la main.
- Vérifier avant de rédiger : les lignes visées sont dans le diff de la MR, sur le dernier commit (`git fetch`, puis numéros relus sur la branche distante) ; deux suggestions ne se chevauchent pas (les fusionner en une) ; le code proposé passe `dart format --line-length 120` et `dart analyze` (dans un worktree, fichier restauré ensuite).
- Fichier hors diff (GitLab ne peut pas y appliquer de suggestion) : le dire dans le commentaire et donner le code à copier.
- Ton : questions posées simplement plutôt qu'injonctions quand l'intention de l'auteur n'est pas connue ; un seul point par commentaire, sauf quand deux suggestions sur les mêmes lignes ont dû être fusionnées.
