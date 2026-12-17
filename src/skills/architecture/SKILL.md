---
name: architecture
description: Établit ou revoit l'architecture du projet (.rico/ARCHITECTURE.md, décisions D-n) avec l'agent architecte, validée décision par décision par l'utilisateur. À utiliser quand l'utilisateur lance /architecture, demande d'établir ou de revoir l'architecture, d'ajouter, modifier ou remplacer une décision, ou depuis /rico-init.
argument-hint: "[établir | décision à ajouter ou revoir]"
---

# Architecture

Tout se passe dans la session principale. Chaque question propose « Valider », « Corriger », « Arrêter », au plus une option propre, et un champ libre « Autre ».

## 1. Établir (fichier encore au modèle, argument « établir », ou depuis `/rico-init`)

1. Demander si un document d'architecture existe hors du dépôt (chemin à donner), sinon continuer.
2. Lancer `architecte` en mode « établir ». Garder son identifiant de session.
3. Montrer le résumé : couches, flux, contrats, puis le tableau des décisions (numéro, titre, statut, preuve), les écarts et les questions.
4. Valider décision par décision, les `à confirmer` d'abord (les `constatées` peuvent être validées en bloc) : « Valider » (statut `validée`), « Corriger » (l'utilisateur précise, le même `architecte` reprend la fiche), « Arrêter », plus « Retirer » (la décision n'entre pas).
5. Après validation, relancer le même `architecte` pour écrire `.rico/ARCHITECTURE.md` depuis le brouillon validé, puis supprimer le brouillon.

## 2. Revoir (une décision à ajouter, modifier ou remplacer)

Lancer `architecte` en mode « revoir » avec la demande. Montrer le diff proposé. « Valider » : le relancer pour écrire ; « Corriger » : il reprend.

## 3. Effets

Après chaque écriture, signaler les tickets en cours (`.rico/tickets/*/PLAN.md` avec des étapes `à faire`) qui citent une décision modifiée ou remplacée, sans les changer.
