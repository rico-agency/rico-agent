"""What Rico says and asks in the terminal, in English or French."""
import os
import re
import shutil
import sys

from . import core


FR = [
    ("🐧 Rico, the tool!", "🐧 Rico, l'outil !"),
    ("Rico is already installed in this repository: project ", "Rico est déjà installé dans ce dépôt : projet "),
    ("What do you want to do?", "Que veux-tu faire ?"),
    ("Update: keep your choices, rebuild and relink", "Mettre à jour : garder tes choix, reconstruire et relier"),
    ("Change the choices: ask every question again", "Changer les choix : reposer toutes les questions"),
    (" files not installed yet (", " fichiers pas encore installés ("),
    (", a folder that other projects may share.", ", un dossier que d'autres projets peuvent partager."),
    ("Rico can add its own links (rico-*) there, next to your files, without replacing any of them.",
     "Rico peut y ajouter ses propres liens (rico-*), à côté de tes fichiers, sans en remplacer aucun."),
    (" Every project that uses this folder will then see Rico's commands.", " Tous les projets qui utilisent ce dossier verront alors les commandes de Rico."),
    ("Add Rico's links into ", "Ajouter les liens de Rico dans "), (" (the folder ", " (le dossier vers lequel mène "), (" leads to)?", ") ?"),
    ("To install now: ", "À installer maintenant : "),
    ("Without them, Rico's commands are missing from that AI tool. To add them later: `rico install` again.",
     "Sans eux, les commandes de Rico manquent dans cet outil IA. Pour les ajouter plus tard : relance `rico install`."),
    ("To add them: `rico install`, which asks before writing into a shared folder.",
     "Pour les ajouter : `rico install`, qui demande avant d'écrire dans un dossier partagé."),
    (": Rico will ask before adding its links there.", " : Rico demandera avant d'y ajouter ses liens."),
    ("── Ask before a push, a pull request or a public comment", "── Demander avant un push, une pull request ou un commentaire public"),
    ("A model can ignore a written rule; a rule of the AI tool cannot be ignored: the tool itself asks you.",
     "Un modèle peut ignorer une consigne écrite ; une règle de l'outil IA ne peut pas être ignorée : c'est l'outil qui te demande."),
    (": already asks before a push or a pull request (", " : demande déjà avant un push ou une pull request ("),
    (" rules to add to ", " règles à ajouter à "), ("). Add them?", "). Les ajouter ?"), (" rules added", " règles ajoutées"),
    ("asks before a command that changes something, except in autopilot; it has no rule that forces the question", "demande avant une commande qui modifie quelque chose, sauf en autopilot ; il n'a pas de règle qui force la question"),
    ("asks for every command that is not in its allowlist: keep `git push` out of it", "demande pour toute commande absente de sa liste d'autorisations : n'y mets pas `git push`"),
    ("asks before every command by default; it has no rule that forces the question", "demande avant chaque commande par défaut ; il n'a pas de règle qui force la question"),
    ("asks before every shell command by default", "demande avant chaque commande shell par défaut"),
    ("asks before a command unless auto-approve is on; it has no rule that forces the question", "demande avant une commande sauf si l'approbation automatique est activée ; il n'a pas de règle qui force la question"),
    ("does not ask before running a command, and has no rule that forces the question", "ne demande pas avant de lancer une commande, et n'a pas de règle qui force la question"),
    ("has no rule on a command: only its approve mode asks", "n'a pas de règle sur une commande : seul son mode approve demande"),
    ("has no permission system", "n'a pas de système de permissions"),
    ("has such rules (", "a de telles règles ("),
    ("); Rico does not write them yet", ") ; Rico ne les écrit pas encore"),
    (" in its settings", " dans ses réglages"),
    ("` in `~/", "` dans `~/"),
    ("a file of Rico's own", "un fichier propre à Rico"), ("next to your rules, after a backup", "à côté de tes règles, après une sauvegarde"),
    (", for all your projects", ", pour tous tes projets"), (", for this project only, hidden from git", ", pour ce projet seulement, caché à git"),
    (". Rico leaves it alone.", ". Rico n'y touche pas."), ("Rico's rules removed from ", "Règles de Rico retirées de "),
    (" is a link to a folder shared with other projects", " est un lien vers un dossier partagé avec d'autres projets"),
    (" exists and is not Rico's", " existe et n'est pas à Rico"), (" could not be read", " n'a pas pu être lu"),
    (" has comments Rico would lose", " contient des commentaires que Rico perdrait"),
    (" is versioned: a change there would show in git", " est versionné : un changement s'y verrait dans git"),
    ("has no rule that forces the question", "n'a pas de règle qui force la question"),
    ("  ⚠ Agents of the project to check:", "  ⚠ Agents du projet à vérifier :"),
    (": no longer supported. Rico now keeps ", " : plus pris en charge. Rico garde maintenant "),
    (". `rico update` removes what Rico installed for it; `rico tool <tool>` moves the project to another one. To stay on it: ",
     ". `rico update` retire ce que Rico avait installé pour lui ; `rico tool <outil>` passe le projet sur un autre. Pour rester dessus : "),
    ("  ➜ No AI tool left for this project: `rico tool <tool>` installs one (", "  ➜ Ce projet n'a plus d'outil d'IA : `rico tool <outil>` en installe un ("),
    ("has no header with a `description`: left out. Start it with ", "n'a pas d'en-tête avec une `description` : écarté. Commence-le par "),
    ("says `name: ", "indique `name: "), ("replaces Rico's `", "remplace l'agent `"),
    (" but its file is ", " mais son fichier est "), (": the file name is used", " : c'est le nom du fichier qui sert"),
    (" is not one of ", " ne fait pas partie de "), (": the default is used", " : la valeur par défaut est utilisée"),
    (" and will not follow its updates. To keep them, rename it and give it ", " et ne suivra pas ses mises à jour. Pour les garder, renomme-le et donne-lui "),
    (" is not an agent of Rico (", " n'est pas un agent de Rico ("), ("): built without the rules of a role", ") : construit sans les règles d'un rôle"),
    ("has no role: add `role: dev` to its header so that it follows the rules of the workflow", "n'a pas de rôle : ajoute `role: dev` à son en-tête pour qu'il suive les règles du flux de travail"),
    ("is not named in PROJECT.md: no command will call it. Put it in the zones table", "n'est pas nommé dans PROJECT.md : aucune commande ne l'appellera. Mets-le dans le tableau des zones"),
    (" files of Rico were changed by hand since the last build. The rebuild replaces them; your versions are kept in ",
     " fichiers de Rico ont été modifiés à la main depuis la dernière construction. La reconstruction les remplace ; tes versions sont gardées dans "),
    (" (added)", " (ajouté)"),
    ("To keep a change at every update, write it in an extension: `rico extend <agent or skill>`.",
     "Pour garder un changement à chaque mise à jour, écris-le dans une extension : `rico extend <agent ou skill>`."),
    (": rebuilt, ", " : reconstruit, "), (" new links, ", " nouveaux liens, "), (" dead links removed.", " liens morts retirés."),
("── 0. Language", "── 0. Langue"),
    ("↑/↓ move · Space check or uncheck · a all or none · Enter confirm", "↑/↓ se déplacer · Espace cocher ou décocher · a tout ou rien · Entrée valider"),
    ("↑/↓ move · Enter confirm", "↑/↓ se déplacer · Entrée valider"),
    ("Agent|Model|Effort", "Agent|Modèle|Puissance"), ("Check the agents to change. Enter with none checked keeps them all.", "Coche les agents à changer. Entrée sans rien cocher les garde tous."),
    ("all kept", "tous gardés"), ("(session)", "(session)"),
    ("OpenCode has no models of its own: they come from the providers you set up.", "OpenCode n'a pas de modèles à lui : ils viennent des fournisseurs que tu as configurés."),
    ("Which models behind ", "Quels modèles derrière "),
    ("Kilo Code has no models of its own: they come from the Kilo Gateway or from the providers you set up.", "Kilo Code n'a pas de modèles à lui : ils viennent de la Kilo Gateway ou des fournisseurs que tu as configurés."),
    (" (your own key)", " (ta propre clé)"),
    ("GitHub Copilot gives access to models of several makers: choose which ones your agents use.", "GitHub Copilot donne accès aux modèles de plusieurs éditeurs : choisis ceux que tes agents utilisent."),
    (", or \"-\" = the model of your session", ", ou « - » = le modèle de ta session"), ("? One of: ", " ? Un parmi : "),     ("levels, or \"-\" = the model of your session", "levels, ou « - » = le modèle de ta session"),
    ("The names come from the public catalog models.dev. If one is refused, `/models` in ", "Les noms viennent du catalogue public models.dev. Si l'un est refusé, `/models` dans "),
    (" lists yours.", " liste les tiens."), ("GitHub Copilot (Claude, GPT, Gemini, Grok…)", "GitHub Copilot (Claude, GPT, Gemini, Grok…)"),
    ("another provider: I name the models", "un autre fournisseur : je donne les modèles"),
    ("Each agent will run on the model of your session. To choose models later: `rico models choose`.", "Chaque agent tournera sur le modèle de ta session. Pour choisir des modèles plus tard : `rico models choose`."),
    ("GPT (OpenAI, the models of Codex)", "GPT (OpenAI, les modèles de Codex)"),
    ("Model for the hardest work: analysis, architecture, review", "Modèle pour le travail le plus difficile : analyse, architecture, revue"),
    ("Model for everyday code", "Modèle pour le code de tous les jours"), ("Model for simple and quick tasks", "Modèle pour les tâches simples et rapides"),
    ("the model of your session (none set)", "le modèle de ta session (aucun réglé)"), ('"-" = the model of your session', "« - » = le modèle de ta session"), (": which model?", " : quel modèle ?"), (": which effort?", " : quelle puissance ?"), ("  (recommended)", "  (recommandé)"),
    ("another model…", "un autre modèle…"), ("the tool's default", "celle par défaut de l'outil"), ("Model name", "Nom du modèle"),
    ("Numbers of the agents to change, or Enter to keep them all", "Numéros des agents à changer, ou Entrée pour les garder tous"), ("check at least one", "coche au moins une case"),
    ("Run through npx: this copy of Rico is temporary. Later, run its commands as `npx rico-agent <command>`, or install it once with `npm install -g rico-agent` to get `rico`.", "Lancé par npx : cette copie de Rico est temporaire. Ensuite, lance ses commandes avec `npx rico-agent <commande>`, ou installe-le une fois avec `npm install -g rico-agent` pour avoir `rico`."),
    ("written from their documentation, not yet run: check the five points of \"First run in an AI tool\" (docs/ai-tools.md).", "écrits d'après leur documentation, pas encore essayés : vérifie les cinq points de « First run in an AI tool » (README)."),
    ("No .rico here: name the project.", "Pas de .rico ici : donne le nom du projet."),
    ("── 1. Detection", "── 1. Détection"),
    ("── 2. AI tools", "── 2. Outils IA"), ("── 3. Models", "── 3. Modèles"),
    ("── 4. Scope", "── 4. Portée"), ("── 5. Summary", "── 5. Récapitulatif"), ("── 6. Install", "── 6. Installation"),
    ("── 7. Done", "── 7. Fin"),
    (" exists twice and the two differ. The agents read ", " existe en deux exemplaires et ils diffèrent. Les agents lisent "),
    (" and no longer ", " et plus "),
    (". Rico overwrites neither: copy what you want to keep into the one the agents read.", ". Rico n'écrase ni l'un ni l'autre : recopie ce que tu veux garder dans celui que les agents lisent."),
    ("  Spec Driven Development is no longer part of Rico. ", "  Le Spec Driven Development ne fait plus partie de Rico. "),
    (" is left as it is: your specs are in it, and Rico no longer reads them.", " est laissé tel quel : vos specs y sont, et Rico ne les lit plus."),
    (": copied from ", " : copié depuis "), (", the agents read it there now.", ", les agents le lisent là maintenant."),
    ("── Integrations", "── Intégrations"), ("══ Summary", "══ Récapitulatif"), ("── Model and effort: ", "── Modèle et effort : "),
    ("Project name", "Nom du projet"), ("Existing configuration found", "Configuration existante trouvée"),
    ("its choices are the defaults.", "ses choix servent de défauts."), ("Installed AI tools: ", "Outils IA installés : "),
    ("Repo ", "Dépôt "), ("is a link to", "est un lien vers"), ("(outside Rico): Rico will not write into it.", "(hors Rico) : Rico n'écrira pas dedans."),
    ("exists: Rico will add links without replacing anything.", "existe : Rico y ajoutera des liens sans rien remplacer."),
    ("Which AI tool do you use (OpenCode, Claude Code…)?", "Quel outil d'IA utilises-tu (OpenCode, Claude Code…) ?"),         ("generic agents linked in this repo only · global: available in all your projects", "agents génériques liés dans ce dépôt seulement · global : disponibles dans tous tes projets"),
    ("Scope (project/global)", "Portée (project/global)"), ("Install?", "J'installe ?"), ("Nothing installed. Choices saved in", "Rien d'installé. Choix enregistrés dans"),
    ("Link every new worktree automatically (git post-checkout hook)?", "Relier automatiquement chaque nouveau worktree (hook git post-checkout) ?"),
    ("already present", "déjà présent"), (" links · excluded from git", " liens · exclus de git"),
    ("➜ Next, the architecture scan: open ", "➜ Ensuite, le scan d'architecture : ouvre "),
    ("It reads your code, proposes the architecture, the project sheet and the rules,", "Il lit ton code, propose l'architecture, la fiche du projet et les règles,"),
    ("and dev agents specific to your code when the project has distinct parts. Nothing is written without your approval.", "et des agents de dev propres à ton code quand le projet a des parties distinctes. Rien n'est écrit sans ton accord."),
    ("Open ", "Ouvre "), (" in /", " dans /"), (" and run ", " et lance "),
    ("Project folder: ", "Dossier projet : "), ("Backup: ", "Sauvegarde : "), ("Remove: ", "Retrait : "),
    ("Project ", "Projet "), (" — repo ", " — dépôt "), (" — folder ", " — dossier "), ("AI tools: ", "Outils IA : "),
    ("scope of generic agents: ", "portée des agents génériques : "), (" — language: ", " — langue : "), ("none", "aucun"),
    ("To install: ", "À installer : "), (" links", " liens"), ("… and ", "… et "), (" more", " autres"), ("skipped: ", "ignoré : "), ("already exists", "existe déjà"),
            ("(a dash keeps the value, e.g.", "(un tiret garde la valeur, ex."), ("model effort", "modèle effort"),
    ("is not in the known list for", "n'est pas dans la liste connue de"), ("check that your provider has it.", "vérifie qu'il existe chez ton fournisseur."),
    ("unknown effort", "effort inconnu pour"), ("recommendation kept", "recommandation retenue"),
    ("Numbers separated by commas, \"all\", or Enter for the default", "Numéros séparés par des virgules, « tout », ou Entrée pour le défaut"),
    ("(default)", "(défaut)"), ("Code host (PR/MR)?", "Hébergeur de code (PR/MR) ?"), ("Ticket tool?", "Outil de tickets ?"),
    ("Design platform?", "Plateforme de design ?"), ("(desktop app)", "(appli de bureau)"),
    ("not logged in", "non connecté"), ("missing", "manquant"), ("→ run: ", "→ lance : "), (": add ", " : ajouter "), ("Add the ", "Ajouter le MCP "),
    (" MCP to Claude Code", " à Claude Code"),
    ("Rico never edits your AI tools' settings itself. Then sign in once from the AI tool (OAuth) and rerun `rico connect`.",
     "Rico ne modifie jamais lui-même les réglages de tes outils IA. Connecte-toi ensuite une fois depuis l'outil IA (OAuth) et relance `rico connect`."),
    ("Saved: ", "Enregistré : "),
    ("Order: MCP already installed → official MCP of the tool → direct access (CLI or token, information only). Nothing is added without your yes.",
     "Ordre : MCP déjà installé → MCP officiel de l'outil → accès direct (CLI ou jeton). Rien n'est ajouté sans ton oui."),
    ("MCP found: ", "MCP trouvé : "), ("Use the existing MCP ", "Utiliser le MCP existant "), ("No MCP found.", "Aucun MCP trouvé."),
    ("Official MCP: ", "MCP officiel : "), ("Use the official MCP ", "Utiliser le MCP officiel "), ("Then sign in once from the AI tool (OAuth).", "Connecte-toi ensuite une fois depuis l'outil IA (OAuth)."),
    ("Direct access:", "Accès direct :"), ("Add the MCP ", "Ajouter le MCP "), (", backup first)", ", sauvegarde avant)"), (" to ", " à "),

    ("You can go through one of these ways yourself. Once it is set up, tell Rico: ", "Tu peux passer par l'une de ces voies toi-même. Une fois en place, préviens Rico : "),
    ("(shell profile or keychain, never in .rico)", "(profil shell ou trousseau, jamais dans .rico)"), ("token in ", "jeton dans "), (", then ", ", puis "),
    ("No known direct access for this tool.", "Aucun accès direct connu pour cet outil."), ("Other (you name it)", "Autre (tu le nommes)"), ("None", "Aucun"),
    ("Name of the tool", "Nom de l'outil"), ("How can agents reach it? Fill what applies, Enter to skip.", "Comment les agents y accèdent ? Remplis ce qui s'applique, Entrée pour passer."),
    ("MCP name already configured", "Nom du MCP déjà configuré"), ("CLI command", "Commande CLI"), ("API base URL", "URL de base de l'API"),
    ("Environment variable holding the token", "Variable d'environnement qui contient le jeton"),
    ("Not added: once you add it, tell Rico: ", "Non ajouté : une fois ajouté, préviens Rico : "), ("in your shell profile (or the keychain). Never in .rico.", "dans ton profil shell (ou le trousseau). Jamais dans .rico."), ("rebuilt, ", "recompilé, "), (" new links, ", " nouveaux liens, "), (" dead links removed.", " liens morts retirés."),
    ("No tickets.", "Aucun ticket."), (" (target branch: ", " (branche cible : "), ("retro not done", "rétro à faire"), ("retro done", "rétro faite"),
    ("steps, merge unknown", "étapes, fusion inconnue"), ("steps, not merged", "étapes, non fusionné"), ("steps, merged", "étapes, fusionné"), (" steps", " étapes"), ("no plan", "pas de plan"),
    ("To keep what a merged ticket taught you: ", "Pour garder ce qu'un ticket fusionné t'a appris : "), (" in your AI tool. Then ", " dans ton outil IA. Puis "),
    ("To delete from ", "À supprimer dans "), (" files, ", " fichiers, "), ("Kept: the memory, the rules, your agents, and the folders of the pull requests and acceptance tests.", "Gardés : la mémoire, les règles, tes agents, et les dossiers des pull requests et des tests d'acceptation."),
    ("Delete these ticket folders? This cannot be undone.", "Je supprime ces dossiers de tickets ? C'est irréversible."), ("Nothing deleted.", "Rien n'a été supprimé."), ("Deleted: ", "Supprimés : "),
    ("No merged ticket to clean.", "Aucun ticket fusionné à nettoyer."), ("Nothing is deleted without a name.", "Rien n'est supprimé sans nom."),
    ("Not merged: ", "Pas fusionné : "), ("No retro yet: ", "Pas encore de rétro : "), ("No ticket ", "Aucun ticket "),
    ("No project. Run `rico install` in a repo.", "Aucun projet. Lance `rico install` dans un dépôt."), ("dead links: ", "liens morts : "),
    ("own agents", "agents propres"), ("generic agents", "agents génériques"), ("scope ", "portée "), ("To remove: ", "À retirer : "),
    ("Remove? (the project's ~/.rico folder is kept)", "Je retire ? (le dossier ~/.rico du projet est gardé)"), ("Removed. Data kept in", "Retiré. Données gardées dans"),
    ("Which AI tool do you switch to?", "Vers quel outil IA bascules-tu ?"), (": already on ", " : déjà sur "), (". Nothing changed.", ". Rien n'a changé."),
    ("  Backup: ", "  Sauvegarde : "), (" removed, ", " retirés, "), (" links of ", " liens de "), (" links for ", " liens pour "),
    ("  ➜ Your code host, tickets and design tools were set up for ", "  ➜ Ton hébergeur de code, tes tickets et ton outil de design étaient réglés pour "),
    (": run `rico connect` to set them up for ", " : lance `rico connect` pour les régler pour "), ("  ➜ Open ", "  ➜ Ouvre "), (" in /", " dans /"),
    (". To come back: ", ". Pour revenir : "),
    (": its models are its own, there is no provider to choose. `rico model` changes a model; `rico tool` changes the tool.",
     " : ses modèles sont les siens, il n'y a pas de fournisseur à choisir. `rico model` change un modèle ; `rico tool` change d'outil."),
    (": no provider named ", " : aucun fournisseur nommé "), (". One of: ", ". Au choix : "), ("the model of your session", "le modèle de ta session"),
    (" agents had a model of their own: they follow their level again (", " agents avaient leur propre modèle : ils suivent de nouveau leur niveau ("),
    (": neither a level (", " : ni un niveau ("), (") nor an agent (", ") ni un agent ("), ("the default", "la valeur par défaut"),
    ("hook not installed. Link a worktree with", "hook non installé. Relier un worktree avec"),
    ("No hook. To link a worktree yourself:", "Pas de hook. Pour relier un worktree vous-même :"),
    ("Invalid ticket key: ", "Clé de ticket invalide : "), (": outside the repository ", " : hors du dépôt "),
    (": a folder, not a file. Name its files.", " : un dossier, pas un fichier. Donnez ses fichiers."), (": no such file", " : fichier introuvable"),
    ("Name at least one file to lock.", "Donnez au moins un fichier à verrouiller."),
    (", not committed: a change will be shown against the last commit", ", non commité : un changement sera montré par rapport au dernier commit"),
    ("Already locked: ", "Déjà verrouillé : "), (". To change a lock, open it first: ", ". Pour changer un verrou, ouvrez-le d'abord : "),
    ("Unlocked ", "Déverrouillé : "), (" file(s). Lock them again once they are right: ", " fichier(s). Verrouillez-les de nouveau une fois corrigés : "),
    ("✗ The lock is open: ", "✗ Le verrou est ouvert : "), (". Lock the files again with ", ". Verrouillez de nouveau les fichiers avec "),
    ("The files are read-only, and these AI tools are told to refuse to edit them: ", "Les fichiers sont en lecture seule, et ces outils d'IA ont pour règle de refuser de les modifier : "),
    ("The files are read-only.", "Les fichiers sont en lecture seule."),
    ("  ℹ To make ", "  ℹ Pour que "), (" refuse to edit them too, and ask you before an unlock: ", " refuse aussi de les modifier, et vous demande avant un déverrouillage : "),
    ("A selftest of this ticket is running: wait for its end, the code has a fake mistake in it.", "Un selftest de ce ticket est en cours : attendez sa fin, le code contient une fausse erreur."),
    ("⚠ The last selftest was stopped with a fake mistake in the code: ", "⚠ Le dernier selftest a été arrêté avec une fausse erreur dans le code : "), (" is back as it was.", " est revenu comme avant."),
    ("The last selftest was stopped with a fake mistake in the code, and the file changed since: ", "Le dernier selftest a été arrêté avec une fausse erreur dans le code, et le fichier a changé depuis : "),
    (" (the original: ", " (l'original : "), (". Keep the version you want, then delete ", ". Gardez la version voulue, puis supprimez "),
    ("Locked ", "Verrouillé : "), (" file(s) at ", " fichier(s) au commit "), (" file(s)", " fichier(s)"),
    ("No lock for this ticket: ", "Aucun verrou pour ce ticket : "), (" writes it.", " l'écrit."), ("The lock is empty: ", "Le verrou est vide : "),
    (" changed since the lock", " a changé depuis le verrouillage"), (" is missing", " a disparu"),
    ("  Change since the locked version, commit ", "  Changement depuis la version verrouillée, commit "),
    ("  Change since the last commit (the locked version was not committed)", "  Changement depuis le dernier commit (la version verrouillée n'était pas commitée)"),
    (": a fake is `file: <path>`, then `- ` lines, then `+ ` lines", " : une fausse version, c'est `file: <chemin>`, puis des lignes `- `, puis des lignes `+ `"),
    (", line ", ", ligne "), (": no change in it. Write `file: <path>`, then the `- ` lines to replace and the `+ ` lines.",
     " : aucun changement dedans. Écrivez `file: <chemin>`, puis les lignes `- ` à remplacer et les lignes `+ `."),
    (" is outside the repository", " est hors du dépôt"), (" is a locked test: a fake changes the code, never the tests", " est un test verrouillé : une fausse version change le code, jamais les tests"),
    (" does not exist", " n'existe pas"), ("the text to replace is not exactly once in ", "le texte à remplacer n'est pas exactement une fois dans "),
    ("No fake for this ticket in ", "Aucune fausse version pour ce ticket dans "),
    (": one `<name>.fake` file per mistake to put in the code.", " : un fichier `<nom>.fake` par erreur à mettre dans le code."),
    ("Tests on the code as it is: ", "Tests sur le code tel qu'il est : "), ("They do not pass on the code as it is", "Ils ne passent pas sur le code tel qu'il est"),
    (" (out of time)", " (temps dépassé)"), (" (exit ", " (code "),
    (": selftest needs them green, so run it once the code is written.", " : selftest a besoin de tests au vert, lancez-le une fois le code écrit."),
    (": not applicable, ", " : non applicable, "), (": not judged, the tests ran out of time", " : non jugée, les tests ont dépassé le temps"),
    (": caught", " : attrapée"), (": the tests pass with this mistake in the code. A test is missing.", " : les tests passent avec cette erreur dans le code. Il manque un test."),
    ("The repository or the lock changed during the selftest: look at `git status` before going on.", "Le dépôt ou le verrou a changé pendant le selftest : regardez `git status` avant de continuer."),
    ("Fakes caught: ", "Fausses versions attrapées : "),
    (" for this ticket: ", " pour ce ticket : "), (". The plan writes it.", ". Le plan l'écrit."), ("No TRACE.md", "Pas de TRACE.md"), ("No PLAN.md", "Pas de PLAN.md"),
    (": not a line I can read (expected ", " : ligne illisible (attendu "), (", line ", ", ligne "),
    (": twice in TRACE.md (", " : deux fois dans TRACE.md ("), ("). One line per item.", "). Une ligne par règle."),
    (": its plan step is ", " : son étape du plan est "), ("). Write step numbers separated by commas, or `none`.", "). Écrivez des numéros d'étape séparés par des virgules, ou `none`."),
    ("TRACE.md: no item `C-n` in it.", "TRACE.md : aucune règle `C-n` dedans."),
    ("PLAN.md: no table of steps I can read (a table whose lines start with the step number).", "PLAN.md : aucun tableau d'étapes lisible (un tableau dont les lignes commencent par le numéro d'étape)."),
    (": no plan step in TRACE.md. An item without a step is not built.", " : aucune étape du plan dans TRACE.md. Une règle sans étape n'est pas construite."),
    (": TRACE.md puts it at step ", " : TRACE.md la met à l'étape "), (", and PLAN.md has no step ", ", et PLAN.md n'a pas d'étape "),
    (" of PLAN.md does not cite it.", " de PLAN.md ne la cite pas."), (", and step ", ", et l'étape "),
    (": step ", " : l'étape "), (" of PLAN.md cites it, and TRACE.md has no such item.", " de PLAN.md la cite, et TRACE.md n'a pas cette règle."),
    (" of PLAN.md cites it, and TRACE.md does not put it at step ", " de PLAN.md la cite, et TRACE.md ne la met pas à l'étape "),
    (": no scenario in SCENARIOS.md, and no line ", " : aucun scénario dans SCENARIOS.md, et aucune ligne "), (" under what is not covered.", " dans ce qui n'est pas couvert."),
    (": SCENARIOS.md has scenarios for it, and TRACE.md has no such item.", " : SCENARIOS.md a des scénarios pour elle, et TRACE.md n'a pas cette règle."),
    (" problem(s) in the follow-up of this ticket.", " problème(s) dans le suivi de ce ticket."),
    ("The follow-up holds: ", "Le suivi tient : "), (" item(s), each with its plan step", " règle(s), chacune avec son étape du plan"), (" and its scenario or its reason.", " et son scénario ou sa raison."),
    ("  ℹ No SCENARIOS.md: the scenarios are not checked.", "  ℹ Pas de SCENARIOS.md : les scénarios ne sont pas vérifiés."),
    ("No `baseline_revision: <sha>` in PLAN.md: the plan writes it once validated, and the files are compared with it.", "Pas de `baseline_revision: <sha>` dans PLAN.md : le plan l'écrit une fois validé, et les fichiers lui sont comparés."),
    ("git does not know the revision of PLAN.md (", "git ne connaît pas la révision de PLAN.md ("),
    (": changed since the plan was validated, and no step of the plan names it.", " : modifié depuis la validation du plan, et aucune étape du plan ne le nomme."),
    (" file(s) outside the plan.", " fichier(s) hors du plan."), ("In the plan: ", "Dans le plan : "), (" changed file(s), each named by the plan", " fichier(s) modifié(s), chacun nommé par le plan"),
    (" or locked as an expected test.", " ou verrouillé comme test attendu."),
    ("── Let your AI tools write in the project folder", "── Laisser vos outils IA écrire dans le dossier du projet"),
    (". Rico leaves it alone: it will ask before each change in .rico.", ". Rico n'y touche pas : il demandera avant chaque changement dans .rico."),
    (" already writes in the project folder without asking (", " écrit déjà dans le dossier du projet sans demander ("),
    ("  An AI tool asks before each change of a file outside the repository, and .rico is a link out of it:",
     "  Un outil IA demande avant chaque changement d'un fichier hors du dépôt, et .rico est un lien vers l'extérieur :"),
    ("\n  without these rules, it asks for every plan, analysis or note Rico writes.",
     "\n  sans ces règles, il demande pour chaque plan, analyse ou note que Rico écrit."),
    (", to write in ", ", pour écrire dans "), (" only (next to your rules, after a backup, ", " seulement (à côté de vos règles, après une sauvegarde, "),
    ("for this project only, hidden from git). Add them?", "pour ce projet seulement, caché de git). Les ajouter ?"),
    ("in your settings of all projects, for this folder only). Add them?", "dans vos réglages de tous les projets, pour ce dossier seulement). Les ajouter ?"),
    ("  Codex: its sandbox writes in the repository only, and Rico does not change its settings. If it asks or refuses when Rico",
     "  Codex : son bac à sable n'écrit que dans le dépôt, et Rico ne change pas ses réglages. S'il demande ou refuse quand Rico"),
    ("\n  writes its files, start it with `codex --add-dir ", "\n  écrit ses fichiers, lancez-le avec `codex --add-dir "),
    (" is not a backup file of Rico.", " n'est pas un fichier de sauvegarde de Rico."),
    (" is already here. Replace it with the one of the backup? (the one here is saved first)", " est déjà ici. Le remplacer par celui de la sauvegarde ? (celui d'ici est d'abord sauvegardé)"),
    (": kept as it is here", " : gardé tel qu'il est ici"), ("    saved first: ", "    sauvegardé d'abord : "), ("Restored: ", "Restaurés : "),
    ("` links it again in ", "` le relie de nouveau dans "), (": clone its repository (it was in ", " : clonez son dépôt (il était dans "),
    ("), then run `rico install` in it", "), puis lancez `rico install` dedans"),
    (" is already the project of ", " est déjà le projet de "),
    (". Run `rico install` again and give this repository another project name.", ". Relancez `rico install` et donnez un autre nom de projet à ce dépôt."),
    ("  The repository of ", "  Le dépôt de "), (" used to be in ", " était dans "), (": it is here now.", " : il est ici maintenant."),
    (": its repository is not in ", " : son dépôt n'est pas dans "), (". Go to the repository and run `rico install`.", ". Allez dans le dépôt et lancez `rico install`."),
    ("Unchanged: ", "Inchangé : "), (" locked file(s) match their lock.", " fichier(s) verrouillé(s) identique(s) à leur verrou."), ("<folder>", "<dossier>"),
]
FR.sort(key=lambda p: -len(p[0]))


def tr(msg):
    if core.LANG != "fr":
        return msg
    for a, b in FR:
        msg = msg.replace(a, b)
    return re.sub(r" in ([A-Za-z]:[\\/])", r" dans \1", msg)  # " in /…" above covers macOS and Linux paths; this one, C:\… on Windows


def say(msg=""):
    print(tr(msg))


def ask(prompt, default=""):
    if core.YES:
        return default
    hint = f" [{default}]" if default else ""
    try:
        answer = input(f"{tr(prompt)}{hint} : ").strip()
    except EOFError:
        answer = ""
        print()
    return answer or default


def confirm(prompt, default=True):
    yes = "o" if core.LANG == "fr" else "y"
    answer = ask(f"{prompt} ({yes}/n)", yes if default else "n").lower()
    return answer.startswith(("y", "o"))


def interactive():
    """A real terminal on both sides: the list with checkboxes can be drawn and keys read one by one."""
    if core.YES or not (sys.stdin.isatty() and sys.stdout.isatty()) or os.environ.get("TERM") in (None, "", "dumb"):
        return False
    try:
        import termios  # noqa: F401  (absent outside macOS and Linux)
        import tty  # noqa: F401
    except ImportError:
        return False
    return True


def read_key(fd):
    """One key press, as a word: up, down, space, enter, all, or the character typed."""
    ch = os.read(fd, 1)
    if ch == b"\x1b":
        seq = os.read(fd, 2)
        return {b"[A": "up", b"[B": "down", b"OA": "up", b"OB": "down"}.get(seq, "")
    return {b" ": "space", b"\r": "enter", b"\n": "enter", b"k": "up", b"j": "down", b"a": "all", b"\x03": "stop", b"\x04": "enter"}.get(ch, "")


def pick(labels, checked, multi, required=True, summary=None, empty=""):
    """Checkboxes (multi) or a single choice, moved with the arrows. Returns the indexes kept.
    required: at least one box; summary: shorter labels for the line that replaces the list; empty: that line when no box is checked."""
    import termios
    import tty
    fd, out = sys.stdin.fileno(), sys.stdout
    checked, cursor = set(checked), min(checked) if checked else 0
    height = min(len(labels), max(3, shutil.get_terminal_size((80, 24)).lines - 4))  # a window on a long list
    hint = tr("↑/↓ move · Space check or uncheck · a all or none · Enter confirm" if multi else "↑/↓ move · Enter confirm")
    warn, drawn = "", 0

    def draw():
        nonlocal drawn
        top = max(0, min(cursor - height // 2, len(labels) - height))
        lines = []
        for i in range(top, top + height):
            box = ("[x]" if i in checked else "[ ]") if multi else ("(•)" if i == cursor else "( )")
            lines.append(f"  {'❯' if i == cursor else ' '} {box} {labels[i]}")
        more = f"  … {top + height + 1}-{len(labels)}" if top + height < len(labels) else ""
        lines.append(f"  {hint}{more}{'  — ' + warn if warn else ''}")
        out.write((f"\x1b[{drawn}A" if drawn else "") + "".join(f"\r\x1b[2K{line}\n" for line in lines))
        out.flush()
        drawn = len(lines)

    saved = termios.tcgetattr(fd)
    out.write("\x1b[?25l")
    try:
        tty.setcbreak(fd)
        while True:
            draw()
            key = read_key(fd)
            warn = ""
            if key == "up":
                cursor = (cursor - 1) % len(labels)
            elif key == "down":
                cursor = (cursor + 1) % len(labels)
            elif key == "space" and multi:
                checked ^= {cursor}
            elif key == "all" and multi:
                checked = set() if len(checked) == len(labels) else set(range(len(labels)))
            elif key == "stop":
                raise KeyboardInterrupt
            elif key == "enter":
                if not multi:
                    checked = {cursor}
                if checked or not required:
                    break
                warn = tr("check at least one")
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)
        out.write("\x1b[?25h")
        out.flush()
    kept = sorted(checked)
    out.write(f"\x1b[{drawn}A\x1b[J  ✓ {', '.join((summary or labels)[i] for i in kept) or empty}\n")  # replace the list by what was kept
    out.flush()
    return kept


def choose(prompt, options, defaults, raw=False, multi=True, required=True, header="", summary=None, empty=""):
    """options: [(key, label)]; returns the chosen keys. raw: labels come from the sources, never translated.
    In a terminal: checkboxes (multi) or a single choice, preselected with the defaults. Otherwise: numbers typed on a line."""
    say(prompt)
    if interactive():
        keys = [k for k, _ in options]
        if header:
            print(f"        {header}")  # above the labels, after the cursor and the box
        kept = pick([label if raw else tr(label) for _, label in options], [keys.index(k) for k in defaults if k in keys], multi,
                    required, summary, tr(empty))
        return [keys[i] for i in kept]
    for i, (key, label) in enumerate(options, 1):
        print(f"  {i}. {label if raw else tr(label)}{tr('  (default)') if key in defaults else ''}")
    raw = ask("Numbers separated by commas, \"all\", or Enter for the default", "")
    if not raw:
        return list(defaults)
    if raw.lower() in ("all", "tout", "*"):
        return [k for k, _ in options]
    picked = []
    for part in raw.split(","):
        part = part.strip()
        if part.isdigit() and 1 <= int(part) <= len(options):
            picked.append(options[int(part) - 1][0])
    return picked or list(defaults)
