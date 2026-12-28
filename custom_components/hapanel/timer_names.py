"""Timer-Namen, die nur aus einem Artikel oder Possessivwort bestehen, gelten als namenlos (ab 3.2.8b5).

Assist versteht z. B. „den Timer auf 3 Minuten“ als Timer namens „Den“ (Satz ``{timer_name} Timer`` in
home-assistant/intents). Solche Namen zeigt HA Panel wie einen Timer ohne Namen an: laufender Timer,
Ablaufmeldung, Ereignis ``hapanel_timer_finished``. Nur der GANZE Name zählt, „Den Pizza“ bleibt wie er ist.
"""
from __future__ import annotations

# Artikel und Possessivwörter der App-Sprachen (EN/DE/FR/NL/ES/IT, PL/SK haben keine Artikel)
FILLERS = frozenset({
    # de
    "der", "die", "das", "den", "dem", "des", "ein", "eine", "einen", "einem", "einer",
    "mein", "meine", "meinen", "meinem", "meiner", "dein", "deine", "deinen", "unser", "unseren",
    # en
    "the", "a", "an", "my", "your", "our",
    # fr
    "le", "la", "les", "l", "un", "une", "mon", "ma", "mes",
    # nl
    "de", "het", "een", "mijn",
    # es
    "el", "los", "las", "una", "mi",
    # it
    "il", "lo", "gli", "uno", "mio", "mia",
})


def clean(name: str | None) -> str:
    """Name ohne Füllwort-Namen: "Den" → "", "Pizza" → "Pizza", None → ""."""
    text = (name or "").strip()
    key = text.strip(" .,!?:;\"'„“”«»").lower()
    return "" if key in FILLERS else text
