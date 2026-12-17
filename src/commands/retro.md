---
name: retro
description: "Bilan d'un ticket livré avec l'agent retro, puis écriture des notes de mémoire choisies."
agent: retro
---

Lance l'agent `retro` comme sous-agent sur le ticket donné. Montre son bilan, puis demande à l'utilisateur quelles notes de mémoire proposées écrire. S'il propose une décision d'architecture, la faire passer par le skill `architecture` (mode « revoir »), validée par l'utilisateur. Écris seulement les notes qu'il choisit dans `.rico/memory/`, et ajoute-les à `.rico/memory/MEMORY.md`.

Arguments : $ARGUMENTS
