---
name: clean-branch
description: Nettoyage du dépôt media — branches locales dont la MR est fusionnée, worktrees des sessions OpenCode (`~/.local/share/opencode/worktree/92f3bb/`) et branches `claude/*` laissées par les sessions, dossiers de travail du dossier media `~/.config/opencode/media/` et notes de mémoire des tickets livrés ; inventaire classé, puis suppression seulement de ce que Thomas coche. À utiliser quand Thomas lance /clean-branch ou demande de nettoyer les branches, les worktrees ou les fichiers laissés par Claude.
argument-hint: "[--dry-run]"
---

# Nettoyage media

Suivre ces étapes dans la session principale. Rien n'est supprimé avant le choix de Thomas, et rien n'est jamais supprimé sur le serveur : ni `git push --delete`, ni branche distante, ni MR.

## 1. Inventaire

- `git fetch --prune origin`, puis la branche courante et `git status --short` du checkout principal.
- **Branches locales** : pour chacune, le suivi distant, la date du dernier commit et le nombre de commits hors `master`. L'état de sa MR vient de GitLab, pas de git : les MR sont squashées à la fusion, donc `git branch --merged` ne les voit pas. `glab mr list --merged --source-branch <branche>` (et `--all` pour une MR fermée sans fusion).
- **Worktrees** : `git worktree list`, et pour chacun sa branche, `git -C <worktree> status --porcelain` et sa taille (`du -sh`).
- **Stashes** : `git stash list`, avec la branche et le ticket de chacun.
- **Dossiers de travail** : `~/.config/opencode/media/tickets/`, `~/.config/opencode/media/qa/`, `~/.config/opencode/media/revue/`, `~/.config/opencode/media/mr/`, rattachés à leur ticket et à l'état de sa MR.
- **Notes de mémoire** des tickets (`media-*.md`) dont la MR est fusionnée.
- **Fichiers générés non suivis** dans le checkout (par exemple `tsconfig.tsbuildinfo`).
- **Sessions OpenCode** (barre latérale) : sessions non archivées de `~/.local/share/opencode/opencode.db`, table `session_v2`, avec leur titre, leur `directory` et leur `parent_id`. Une session est rattachée à un ticket par son titre (`MEDIA-XXXX…`) ou son dossier (`worktree/92f3bb/<nom>`, `worktrees/media-XXXX-review`). Les sessions enfants (`parent_id` pointant vers une session du lot) suivent leur parent. Lecture seule avec `sqlite3 -readonly`.

## 2. Classer

Chaque élément va dans une seule catégorie :

- **Supprimable sans risque** :
  - branche dont la MR est fusionnée ;
  - session dont le ticket ou le worktree appartient à une MR fusionnée (et ses sessions enfants) ;
  - branche `claude/*` sans aucun commit hors `master` ;
  - worktree OpenCode (`~/.local/share/opencode/worktree/92f3bb/<nom>`, HEAD détachée) propre, sans commit hors `master` et qui n'est pas celui de la session en cours ;
  - worktree propre (`status` vide) dont la branche est supprimable ;
  - dossier de travail d'un ticket fusionné.
- **À regarder** : branche `claude/*` ou locale avec des commits hors `master` et sans MR fusionnée, MR fermée sans fusion, worktree avec des modifications non commitées, stash d'un ticket fusionné, note de mémoire d'un ticket fusionné qui contient encore des points ouverts.
- **Jamais touché** : le worktree de la session en cours, `~/Projects/media/.claude/` et la mémoire de Claude Code (`~/.claude/`), `master`, la branche courante, les branches `env-*`, toute branche avec une MR ouverte, son worktree et ses fichiers de travail.

Si l'argument est `--dry-run`, s'arrêter après l'étape 3.

## 3. Présenter

Un tableau par catégorie : élément, ticket, raison du classement, et pour les worktrees la place libérée. Pour « À regarder », les commits hors `master` (`git log --oneline master..<branche>`) ou les fichiers modifiés.

**Arrêt** : questions à choix multiples, une par type (branches, worktrees, stashes, dossiers de travail, notes de mémoire), les éléments « Supprimable sans risque » cochés par défaut en premier. Ne rien supprimer avant la réponse.

## 4. Supprimer la sélection

Dans cet ordre, en s'arrêtant à la première erreur :

1. **Worktrees** : `git worktree remove <chemin>`, sans `--force`. S'il refuse (modifications, fichiers non suivis), le laisser et le signaler. Puis `git worktree prune`.
2. **Branches** : `git branch -d` ; `git branch -D` seulement pour une branche dont la MR est fusionnée (le squash la fait paraître non fusionnée) ou que Thomas a cochée dans « À regarder ».
3. **Stashes** : `git stash drop stash@{n}`, de l'index le plus haut au plus bas pour garder les numéros valides.
4. **Dossiers de travail** : supprimés.
5. **Notes de mémoire** : déplacées dans `memory/archive/`, jamais supprimées. Les pièges toujours utiles sont d'abord repris dans une note générale, puis l'index `MEMORY.md` et les liens `[[…]]` sont mis à jour.
6. **Sessions OpenCode** : seulement celles que Thomas a cochées, après une sauvegarde de `opencode.db` (et de son `-wal` et `-shm`) dans le dossier temporaire. Dans une seule transaction `sqlite3` : d'abord `session_message`, `instruction_state` et les autres tables qui portent un `session_id`, puis `session_v2`. Les sessions enfants sont à inclure dans la même suppression, ou à demander à Thomas : une session enfant ne doit pas garder un `parent_id` qui pointe vers une session supprimée. Contrôle après coup : aucun `parent_id` orphelin, et le nombre de sessions non archivées. La barre latérale peut afficher les anciennes sessions tant qu'OpenCode n'a pas relu sa base : le dire à Thomas et lui proposer de redémarrer OpenCode.

## 5. Bilan

Ce qui a été supprimé, ce qui a été laissé et pourquoi, la place libérée. Rappeler qu'une branche supprimée se retrouve encore pendant environ 90 jours avec `git reflog`. Pour les sessions, rappeler la sauvegarde et son chemin.
