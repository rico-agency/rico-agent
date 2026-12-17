"""What Rico says and asks in the terminal, in English or French."""
from . import core


FR = [
    ("🐧 Rico, the tool!", "🐧 Rico, l'outil !"), ("── 0. Language", "── 0. Langue"), ("── 0 bis. Way of working", "── 0 bis. Façon de travailler"),
    ("Agentic workflow: the ticket is the source; /refinement → /plan → /do → review → /pr.", "Agentic workflow : le ticket est la source ; /refinement → /plan → /do → revue → /pr."),
    ("Spec Driven Development: the spec (R-n requirements) is the source of truth and lives on; /spec → /plan → /do → review against the spec → /pr.",
     "Spec Driven Development : la spec (exigences R-n) est la source de vérité et vit dans le temps ; /spec → /plan → /do → revue face à la spec → /pr."),
    ("Which way of working?", "Quelle façon de travailler ?"),
    ("Run through npx: this copy of Rico is temporary. Later, run its commands as `npx rico-agent <command>`, or install it once with `npm install -g rico-agent` to get `rico`.", "Lancé par npx : cette copie de Rico est temporaire. Ensuite, lance ses commandes avec `npx rico-agent <commande>`, ou installe-le une fois avec `npm install -g rico-agent` pour avoir `rico`."),
    ("written from their documentation, not yet run: check the five points of \"First run in an AI tool\" (docs/ai-tools.md).", "écrits d'après leur documentation, pas encore essayés : vérifie les cinq points de « First run in an AI tool » (README)."),
    ("No .rico here: name the project.", "Pas de .rico ici : donne le nom du projet."),
    ("  + new agent: ", "  + nouvel agent : "), (" (remove it with `rico init`)", " (retire-le avec `rico init`)"),
    ("Specs live in the repository, committed with the code, so they follow the branches and reach the team.", "Les specs vivent dans le dépôt, commitées avec le code : elles suivent les branches et arrivent à l'équipe."),
    ('Spec folder in the repository ("-" = keep the specs outside git)', 'Dossier des specs dans le dépôt ("-" = garder les specs hors de git)'),
    ("A folder inside the repository is expected: docs/specs kept.", "Un dossier du dépôt est attendu : docs/specs gardé."),
    ("(outside git)", "(hors de git)"), (" — mode: ", " — mode : "),
    ("── 1. Detection", "── 1. Détection"),
    ("── 2. AI tools", "── 2. Outils IA"), ("── 3. Generic agents", "── 3. Agents génériques"), ("── 4. Names", "── 4. Noms"),
    ("── 5. Scope", "── 5. Portée"), ("── 6. Summary", "── 6. Récapitulatif"), ("── 7. Install", "── 7. Installation"),
    ("── 8 to 11. Scan and project agents", "── 8 à 11. Scan et agents du projet"), ("── 12. Done", "── 12. Fin"),
    ("── Integrations", "── Intégrations"), ("══ Summary", "══ Récapitulatif"), ("── Model and effort: ", "── Modèle et effort : "),
    ("Project name", "Nom du projet"), ("Existing configuration found", "Configuration existante trouvée"),
    ("its choices are the defaults.", "ses choix servent de défauts."), ("Installed AI tools: ", "Outils IA installés : "),
    ("Repo ", "Dépôt "), ("is a link to", "est un lien vers"), ("(outside Rico): Rico will not write into it.", "(hors Rico) : Rico n'écrira pas dedans."),
    ("exists: Rico will add links without replacing anything.", "existe : Rico y ajoutera des liens sans rien remplacer."),
    ("Which AI tools do you use (OpenCode, Claude Code…)?", "Quels outils IA utilises-tu (OpenCode, Claude Code…) ?"), ("Which ones to install?", "Lesquels installer ?"),
    ("Names already taken outside Rico:", "Noms déjà pris hors Rico :"), (" already has /", " a déjà /"),
    (": without a prefix, Rico's commands take these names and the built-in ones stay reachable only through their aliases.",
     " : sans préfixe, les commandes de Rico prennent ces noms et celles de l'outil ne restent joignables que par leurs alias."), ('Name prefix ("-" = none)', "Préfixe des noms (« - » = aucun)"),
    ("generic agents linked in this repo only · global: available in all your projects", "agents génériques liés dans ce dépôt seulement · global : disponibles dans tous tes projets"),
    ("Scope (project/global)", "Portée (project/global)"), ("Install?", "J'installe ?"), ("Nothing installed. Choices saved in", "Rien d'installé. Choix enregistrés dans"),
    ("Link every new worktree automatically (git post-checkout hook)?", "Relier automatiquement chaque nouveau worktree (hook git post-checkout) ?"),
    ("already present", "déjà présent"), (" links · excluded from git", " liens · exclus de git"),
    ("Scan the project to fill the project sheet and rules, and propose code agents?", "Scanner le projet pour remplir la fiche et les règles, et proposer des agents de code ?"),
    ("Open ", "Ouvre "), (" in /", " dans /"), (" and run ", " et lance "),
    ("It scans the project, establishes .rico/ARCHITECTURE.md, fills .rico/PROJECT.md and .rico/rules/, checks MCPs,", "Il scanne le projet, établit .rico/ARCHITECTURE.md, remplit .rico/PROJECT.md et .rico/rules/, vérifie les MCP,"),
    ("proposes code agents with their model and effort, then runs `rico update` to install them.", "propose des agents de code avec leur modèle et leur effort, puis lance `rico update` pour les installer."),
    ("Project folder: ", "Dossier projet : "), ("Backup: ", "Sauvegarde : "), ("Remove: ", "Retrait : "),
    ("Project ", "Projet "), (" — repo ", " — dépôt "), (" — folder ", " — dossier "), ("AI tools: ", "Outils IA : "),
    ("scope of generic agents: ", "portée des agents génériques : "), (" — prefix: ", " — préfixe : "), (" — language: ", " — langue : "), ("none", "aucun"),
    ("To install: ", "À installer : "), (" links", " liens"), ("… and ", "… et "), (" more", " autres"), ("skipped: ", "ignoré : "), ("already exists", "existe déjà"),
    ("known models: ", "modèles connus : "), ("; efforts: ", " ; efforts : "), ("recommended: ", "recommandé : "),
    ("Enter = keep all, otherwise numbers of the agents to change", "Entrée = tout garder, sinon numéros des agents à changer"),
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
    ("No project. Run `rico init` in a repo.", "Aucun projet. Lance `rico init` dans un dépôt."), ("dead links: ", "liens morts : "),
    ("own agents", "agents propres"), ("generic agents", "agents génériques"), ("scope ", "portée "), ("To remove: ", "À retirer : "),
    ("Remove? (the project's ~/.rico folder is kept)", "Je retire ? (le dossier ~/.rico du projet est gardé)"), ("Removed. Data kept in", "Retiré. Données gardées dans"),
    ("hook not installed. Link a worktree with", "hook non installé. Relier un worktree avec"), ("<folder>", "<dossier>"),
]
FR.sort(key=lambda p: -len(p[0]))


def tr(msg):
    if core.LANG != "fr":
        return msg
    for a, b in FR:
        msg = msg.replace(a, b)
    return msg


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


def choose(prompt, options, defaults, raw=False):
    """options: [(key, label)]; returns the chosen keys. raw: labels come from the sources, never translated."""
    say(prompt)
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
