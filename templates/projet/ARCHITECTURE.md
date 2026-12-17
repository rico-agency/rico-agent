# Architecture — {{projet}}

La colonne vertébrale du projet, une à deux pages : les décisions qui tiennent le code et leur raison, pas la description du code (le code et les guides du dépôt font foi). Rédigée par l'agent `architecte` à `/rico-init`, validée par l'utilisateur, tenue à jour par `/retro` et `/architecture`. Les agents citent les décisions par leur numéro (`D-1`).

## Vue d'ensemble

- Ce que fait le système, en deux phrases.
- Les parties (applications, services, packages) et leur rôle.

## Couches et dépendances

- Les couches et le sens autorisé des dépendances (ex. `presentation → application → domain ← infrastructure`).

## Flux de bout en bout

- Le chemin d'une donnée de la source à l'écran, et donc l'ordre dans lequel un changement traverse les zones.

## Contrats

| Contrat | Producteur | Consommateurs | Chemin canonique | Régénération |
|---|---|---|---|---|
| … | … | … | … | … |

## Décisions

Une fiche par décision. Statut : `constatée` (imposée par le code ou les guides), `à confirmer` (déduite), `validée` (confirmée par l'utilisateur), `remplacée par D-x`. On ne supprime jamais une décision.

### D-1 — …
- **Concerne** : zones, couches ou dossiers.
- **Empêche** : l'erreur concrète que la décision évite.
- **Règle** : ce qu'il faut faire et ne pas faire, précis et vérifiable.
- **Vérifiable par** : compilateur, lint, test, recherche dans le code…
- **Pourquoi** : la raison. — statut, date.

## Décisions reportées

| Décision | Qui | Quand y revenir |
|---|---|---|

## Références

- Guides du dépôt à lire par zone (`CONTRIBUTING.md`, `README.md`…).
