---
name: build
description: Construit un ticket de bout en bout — cadrage, plan validé, puis code par l'agent pas à pas (chaque étape et chaque commit validés), par l'agent en autonomie (jusqu'au premier blocage), ou par l'utilisateur lui-même guidé étape par étape, revue automatique et finitions. À utiliser quand l'utilisateur lance /build ou demande de coder, développer ou construire un ticket avec les agents.
argument-hint: "<CLE-TICKET> [pas-a-pas|auto|moi] [lien maquette]"
---

# Build

**Qui code** : `pas-a-pas`, `auto` ou `moi` en argument. Sans précision, le demander au lancement, en une question :

- « L'agent code, pas à pas » : tu valides chaque étape et chaque commit.
- « L'agent code, en autonomie » : tu valides le plan, puis le code s'enchaîne seul.
- « Je code moi-même » : tu es guidé étape par étape et ton travail est vérifié.

Le choix peut changer en cours de route, pour une étape (« celle-là je la code ») ou pour la suite (« passe en auto », « reprends la main », « je code la suite »).

**Arrêts** : chaque arrêt pose une seule question avec toujours les mêmes options de base — « Valider », « Corriger » (l'utilisateur précise quoi), « Arrêter » — au plus une option propre à l'arrêt quand elle est utile (indiquée ci-dessous), et toujours un champ libre « Autre » (l'outil de question l'ajoute souvent de lui-même ; sinon, écrire « ou réponds librement »). Une réponse libre est lue et suivie : changer de mode, poser une question, demander une vérification, etc.

**Architecture** : si `.rico/ARCHITECTURE.md` est encore au modèle (aucune décision `D-n`), le dire au lancement et proposer `/architecture` avant de planifier, sans bloquer.

**Fiche projet** : lire d'abord `.rico/PROJET.md` à la racine du dépôt (`.rico/` est le « dossier projet », un lien vers des fichiers hors git). Elle donne le checkout où coder, la clé et l'outil des tickets, la maquette, les zones avec leur agent de dev et leur ordre, le format de commit, les commandes de vérification, les finitions disponibles et les cas « modèle plus fort ». Sans fiche, le dire à l'utilisateur et lui demander ces informations avant de commencer.

Suivre ces étapes dans la session principale : un agent ne peut ni poser de question à l'utilisateur ni lancer d'autre agent. En pas à pas, ne jamais enchaîner deux étapes sans réponse de l'utilisateur.

La validation de l'aperçu d'une étape vaut autorisation de coder cette étape, et les commits sont faits ici après validation de leur aperçu.

Dossier de travail : `.rico/tickets/<CLE>/` (`REFINEMENT.md`, `ANALYSE.md`, `PLAN.md`).

## 0. Reprise et branche

- Coder là où la fiche projet le dit ; le prompt de chaque agent donne le chemin absolu du checkout.
- Si `REFINEMENT.md` existe : lister les questions encore `ouvertes` ou `reportées`, avec l'hypothèse retenue et l'étape touchée. Si le ticket a été découpé en plusieurs stories, demander laquelle construire et respecter son ordre (`après : …`) : une story séquentielle dont la précédente n'est pas faite se signale avant de continuer.
- Si `REFINEMENT.md` n'existe pas (et pas de `PLAN.md`) : le dire, puis question unique « Pas de refinement pour ce ticket » : « Faire le refinement d'abord » (dérouler le skill `refinement`, étapes 1 à 4, puis revenir ici avec la story choisie), « Analyser directement » (étape 1 ci-dessous), « Arrêter ». Recommander le refinement si le ticket paraît gros, flou ou multi-zones.
- Si `PLAN.md` existe : le montrer et proposer de reprendre à la première étape non faite, sans relancer le cadrage.
- Vérifier la branche et `git status --short`. Mauvaise branche ou arbre sale : le dire et attendre la décision de l'utilisateur.

## 1. Cadrage et plan

Si le ticket entre dans un cas « modèle plus fort » de la fiche, le proposer en une phrase avant de lancer l'analyse.

Lancer `analyste` en mode « build » avec le ticket, la story choisie s'il y a un découpage, et le lien de maquette s'il est donné. Sans refinement, il fait l'analyse complète : ticket, maquette, code, règles de gestion, questions et section « Angles morts » (non couvert, cas limites, effets de bord, pièges de la mémoire, non vérifié), puis le plan. Avec refinement, il part de `REFINEMENT.md` et `ANALYSE-REFINEMENT.md` et ne refait que ce qui manque pour le plan.

- S'il rend une question ou « Lien … absent du ticket » : la poser à l'utilisateur , puis relancer le même agent avec son `sessionID`.
- Contrôler `ANALYSE.md` et `PLAN.md` : chaque règle de gestion couverte par une étape, ordre des zones de la fiche et de l'architecture respecté, décisions `D-n` citées par chaque étape concernée, aucune décision contredite sans question, tests prévus, angles morts renvoyés à une étape ou acceptés.

**Arrêt** : montrer le périmètre, les questions ouvertes, le tableau du plan et ses angles morts. Question « Le plan te va ? » : « Valider », « Corriger » (l'agent corrige `PLAN.md`), « Arrêter ».

**Agents de code** : pour chaque zone du plan, prendre l'agent de dev indiqué dans la table des zones de la fiche, s'il est installé (agent du projet, créé par `/rico-init`). Sinon, utiliser l'agent générique `dev` en lui donnant la zone. Montrer cette correspondance avec le plan (« FRONT → dev-front, BACK → dev (aucun agent propre) ») et proposer `/rico-init` pour créer les agents manquants, sans bloquer.

Après « Valider », écrire en tête de `PLAN.md` `baseline_revision: <sha>` (`git rev-parse HEAD`) s'il n'y est pas déjà : c'est le point de départ de la revue.

## 2. Code

### Mode pas à pas

Aperçu de l'étape : fichiers et ce qui change dans chacun, éléments réutilisés (`chemin:ligne`), tests prévus, critère de fin. Question « Je lance cette étape ? » : « Valider », « Corriger », « Arrêter », plus « Je la code moi-même » (lancer `dev-assistant`). Ne rien coder sans « Valider ».

Après « Valider » : statut `en cours` dans `PLAN.md`, puis lancer l'agent de code de la zone (voir « Agents de code » ; à défaut `dev`) avec la zone, le numéro de l'étape, les chemins de `ANALYSE.md` et `PLAN.md` et la consigne de ne faire que cette étape.

Vérifier ici, sans croire l'agent sur parole (dont les décisions `D-n` de l'étape, par leur « Vérifiable par » quand c'est rapide) :

- `git diff` limité aux fichiers prévus ; tout fichier en plus est signalé.
- Analyse et tests de la zone relancés (commandes de la fiche).
- Étape UI : capture du rendu si un serveur tourne déjà.

**Arrêt** : résumé du diff (`chemin:ligne`), vérifications faites et non faites. « Tu veux voir le code avant / après ? » : sur « Voir le diff », chaque fichier en bloc `diff` avec son contexte et une phrase par morceau.

Puis « Et maintenant ? » : « Valider » (passer au commit), « Corriger » (relancer le même agent avec son `sessionID` et le retour), « Arrêter » (étape laissée `en cours`, aller au bilan), plus « Je la code moi-même » (`dev-assistant`, puis vérifier le travail de l'utilisateur).

Commit : message complet au format de la fiche (titre du plan ajusté au diff) et fichiers inclus, options « Valider » (committer), « Corriger » (le message ou les fichiers), « Arrêter » (ne pas committer). Puis `fait (<sha court>)` dans `PLAN.md`.

Un agent en échec deux fois sur la même étape : proposer le modèle plus fort de la fiche.

### Mode « je code moi-même »

Pour chaque étape :

1. Lancer `dev-assistant` sur l'étape (chemins de `ANALYSE.md` et `PLAN.md`, numéro de l'étape, zone) et montrer son guide : où, quoi, comment (modèle à imiter `chemin:ligne`), piège, vérifier. Statut `en cours` dans `PLAN.md`.
2. Attendre que l'utilisateur dise qu'il a fini. Répondre à ses questions entre-temps, sans écrire de code dans le dépôt sauf s'il le demande explicitement pour un point précis.
3. Vérifier son travail comme celui d'un agent : `git diff` limité aux fichiers prévus, analyse et tests de la zone relancés, critère de fin de l'étape atteint ; relever ce qui manque ou s'écarte des règles de la zone, avec `chemin:ligne`, sans corriger.
4. « Et maintenant ? » : « Valider » (commit, mêmes règles que ci-dessus), « Corriger » (l'utilisateur reprend, retour au point 3), « Arrêter », plus « L'agent corrige » (agent de code de la zone sur les constats). « L'agent code la suite » se dit en réponse libre.

### Mode autonome

Après la validation du plan (toujours demandée) : enchaîner les étapes restantes sans aperçu ni question, avec l'agent de code de la zone pour chacune (à défaut `dev`).

- Mêmes vérifications à chaque étape, un commit local par étape, `fait (<sha court>)` dans `PLAN.md`.
- S'arrêter et revenir à l'utilisateur au premier test rouge après une correction, au premier fichier hors plan, à une question ouverte qui touche l'étape, ou à toute question d'un agent.
- Jamais de push. Rendre la liste des commits, ce qui n'a pas été vérifié et les points douteux.

## 3. Revue automatique, relecture, recette, PR puis finitions

Toutes les étapes faites : lancer d'office l'agent `reviewer` sur `git diff <baseline_revision>..HEAD`, avec `ANALYSE.md` et `PLAN.md`, en lui demandant de vérifier aussi que chaque angle mort du plan est traité ou accepté. Noter le `HEAD` de cette revue. Chaque constat que l'utilisateur veut corriger repasse par l'étape 2.

**Repasse** : dès que des constats ont été corrigés, relancer le **même** `reviewer` (même session) sur `git diff <HEAD de la revue précédente>..HEAD`, avec la liste des constats traités, pour vérifier que chacun est bien corrigé et que les corrections n'ont rien cassé ni ajouté de nouveau problème. Montrer pour chaque constat : corrigé, partiellement, non corrigé ; puis les nouveaux constats. Recommencer tant qu'il reste des constats que l'utilisateur veut corriger ; après deux repasses, demander avant d'en lancer une troisième. Une revue sans constat à corriger, ou des constats que l'utilisateur accepte, clôt la boucle.

**Relecture** : si un agent a codé tout ou partie du ticket (mode pas à pas ou autonome), toujours proposer ensuite une relecture guidée avant les finitions, question « Tu relis le code avant la suite ? » : « Valider » (relire maintenant, recommandé et obligatoirement proposé en autonomie), « Arrêter » (pas de relecture), plus « Plus tard ». En mode « je code moi-même » sans aucune étape codée par un agent, ne pas la proposer.

Sur « Valider », présenter `git diff <baseline_revision>..HEAD` un fichier à la fois, dans l'ordre du flux (zones de la fiche), en commençant par un tableau des fichiers (étape du plan, agent ou utilisateur, lignes ajoutées et retirées) :

- Pour chaque fichier : ce qui a été fait et pourquoi (étape et règle de gestion du plan), le diff avec son contexte, une phrase par morceau, et ce qui mérite l'œil de l'utilisateur (choix non évident, écart aux règles de la zone, constat de la revue sur ce fichier). Fichiers générés : citer seulement.
- Arrêt après chaque fichier : « Valider » (fichier suivant), « Corriger » (l'utilisateur précise ; l'agent de la zone corrige, commit validé comme à l'étape 2, puis on reprend), « Arrêter » (fin de la relecture), plus « Je corrige moi-même ».
- Terminer par la liste des corrections faites pendant la relecture et ce qui reste à voir. « Plus tard » : le rappeler au bilan.

**Recette** : ensuite, toujours proposer la recette, question « On recette ? » : « Valider », « Arrêter » (pas de recette), plus « Plus tard » (rappelée au bilan). Sur « Valider », dérouler le skill `acceptance-testing` : `qa` propose sur quoi faire la recette (parcours, cibles), puis l'utilisateur choisit qui la joue — `qa` lui-même, l'utilisateur avec les cas de test rédigés par `qa`, ou les deux. Une anomalie que l'utilisateur veut corriger repasse par l'étape 2, puis par une repasse du `reviewer`, puis le parcours concerné est rejoué.

**PR** : après la recette, question « On rédige la PR ? » : « Valider » (dérouler le skill `pr` : l'agent `publisher` rédige titre et description à partir du ticket, du plan, du diff, du rendu du `reviewer` et du rapport de recette ; montrée, corrigée, puis push de la branche et création de la PR, chacun seulement sur accord), « Arrêter » (pas de PR maintenant), plus « Plus tard » (rappelée au bilan).

Puis, s'il y en a, une question à choix multiples avec les autres finitions de la fiche projet (CI…), sans rien lancer d'office ; les jouer dans l'ordre et vérifier chaque résultat avant de l'annoncer.

## 4. Bilan

État de `PLAN.md` (étapes faites avec leur commit, restantes), relecture, recette et PR faites, reportées ou refusées (avec les chemins du rapport de recette et de la description, ou le lien de la PR), questions encore ouvertes, ce qui n'a pas été vérifié. Jamais de push sans accord explicite de l'utilisateur. Une fois la MR fusionnée, proposer `/retro <CLE>`.
