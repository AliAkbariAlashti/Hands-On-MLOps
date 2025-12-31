"""Simple in-memory model configuration for OCR language.

This module stores the currently selected language (for visibility and potential use
by other parts of the system). It's intentionally tiny and synchronous.
"""

DEFAULT_LANG = "eng"
MODEL_LANG = DEFAULT_LANG


def set_lang(lang: str):
    """Set the global/model language."""
    global MODEL_LANG
    MODEL_LANG = lang


def get_lang() -> str:
    """Get the current model language."""
    return MODEL_LANG
