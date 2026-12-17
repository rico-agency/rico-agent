---
name: acceptance-testing
description: Recette (acceptance testing) d'un ticket — l'agent qa propose les parcours, l'utilisateur choisit qui joue (qa, lui-même avec les cas de test, ou les deux), les cibles, la vidéo et les parcours ; qa joue sa part avec preuves et rédige les cas de test manuel, puis consigne les résultats joués par l'utilisateur. À utiliser quand l'utilisateur lance /acceptance-testing, accepte la recette proposée par /build, ou demande une recette, une QA, de tester les parcours d'un ticket ou de préparer le test manuel.
argument-hint: "[<CLE>, sinon tirée du nom de branche]"
---

# Acceptance testing

Lire d'abord `.rico/PROJET.md`. Tout se passe dans la session principale : `qa` ne pose pas de question, il les écrit en tête de son rendu.

**Arrêts** : une validation propose « Valider », « Corriger », « Arrêter », au plus une option propre, et toujours un champ libre « Autre ».

## 1. Propositions

Lancer `qa` en mode « propositions » avec le ticket (argument, ou clé tirée du nom de branche). Garder son identifiant de session : toutes les suites relancent **le même** `qa`.

Montrer ses propositions : parcours (recommandés et `manuel seulement` marqués), cibles, vidéos, préalables.

## 2. Qui joue, et quoi

Poser en une seule fois, en reprenant ses propositions :

1. **Qui joue** (choix unique, toujours posée, ne jamais supposer) :
   - « qa les joue » : il lance, joue et rapporte avec captures et vidéos ;
   - « Je les joue avec les cas de test » : qa ne lance rien, il rédige les cas, tu joues et tu donnes tes résultats ;
   - « Les deux » : qa joue une partie, tu joues le reste (par défaut, les `manuel seulement` pour toi).
2. **Parcours** (choix multiple) : recommandés d'abord ; au-delà de huit, lister les autres dans le texte, ajoutables par « Autre ». Pour « Les deux » : préciser lesquels joue qa, les autres vont dans les cas de test.
3. **Cibles** (choix multiple) : celles que le ticket touche, recommandées d'abord, au plus quatre options (regrouper si besoin).
4. Si qa joue : **Enregistrement** (« Vidéo des parcours recommandés », « Captures seulement ») et **Autorisations** signalées par qa (créer des données de test, environnement, serveurs déjà lancés à garder).

Ne rien lancer avant la réponse.

## 3. Exécution

- **qa joue** : relancer `qa` en mode « exécution » avec la sélection exacte, les autorisations et ce qui tourne déjà. Il rédige aussi `CAS-TEST.md` pour ce qu'il n'a pas joué.
- **Tu joues** : relancer `qa` en mode « cas manuels » avec les parcours et les cibles. Montrer `CAS-TEST.md` (chemin et résumé), puis attendre tes résultats. Quand tu les donnes (OK / KO / remarques / captures, même partiels, même plus tard), relancer `qa` pour les consigner dans `RAPPORT.md`.
- **Les deux** : lancer d'abord la part de qa en « exécution », puis rédiger tes cas en « cas manuels » dans la même session ; consigner tes résultats quand tu les donnes.

## 4. Restitution

Avant d'annoncer : ouvrir le rapport et quelques preuves citées ; vérifier que `git status --short` est identique à avant la recette et que les fichiers modifiés temporairement sont restaurés.

Rendre : qui a joué quoi, anomalies classées, écarts à la maquette, critères couverts ou non, ce qui n'a pas été joué, chemins de `RAPPORT.md`, des captures et vidéos, et de `CAS-TEST.md` (prêt à transmettre au PO).

Question : « Valider », « Corriger » (une anomalie à corriger : la renvoyer à `/build` ou à l'agent de code de la zone, repasse du `reviewer`, puis rejouer le parcours concerné), « Arrêter », plus « Rejouer d'autres parcours ».
