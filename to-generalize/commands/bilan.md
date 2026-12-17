---
description: "Génère le PDF de bilan de productivité media sur une période donnée (tickets mergés par mois, moyenne par développeur, méthode de calcul). Arguments : dates de début et de fin, ex. 2026-01-01 2026-03-31"
---

Lance le script de bilan avec la commande shell `python3 ~/.config/opencode/media/bilans/bilan.py`, puis rends à Thomas le chemin du PDF et les totaux affichés.

Arguments de Thomas : $ARGUMENTS

Règles :
- Convertis les dates de Thomas en AAAA-MM-JJ et passe-les en `--start` (début) et `--end` (fin). Sans date, lance le script sans argument : la période par défaut va du 6 octobre 2025 à aujourd'hui.
- Si Thomas demande le bilan d'un autre développeur, passe `--author <identifiant GitLab>` et `--name "<nom affiché>"`.
- Si Thomas demande de ne pas compter les absences (« sans absents », « en excluant les absences »), ajoute `--exclure-absents`. Une personne est absente un mois si elle n'a créé ni fusionné aucune MR ce mois-là.
- Ne copie pas le PDF sur le Bureau et n'ouvre rien sans qu'il le demande.
- Ne modifie pas le script. S'il échoue, rends l'erreur telle quelle.
