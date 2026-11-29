"""Lightweight script-based language hint; use model/context for final choice."""


def detect_language(text: str) -> str:
    if any("\u0980" <= char <= "\u09ff" for char in text):
        return "bangla"
    return "english"
