"""Shared application state and input validation helpers."""

import os
import sqlite3
import threading
from dataclasses import dataclass

from backend.clients.param_client import ParamClient
from backend.core.index import VectorIndex
from backend.core.matcher import ClaimMatcher
from backend.core.thresholds import ThresholdStore
from backend.db.repo import norm


class BadInputError(ValueError):
    """Raised when user input is empty or exceeds the character limit."""


@dataclass
class AppState:
    db: sqlite3.Connection
    client: ParamClient
    index: VectorIndex
    thresholds: ThresholdStore
    matcher: ClaimMatcher
    lock: threading.Lock


def validate_text(raw_text: str) -> str:
    """Normalize and validate query text length."""
    cleaned = norm(raw_text)
    max_chars = int(os.getenv("MAX_INPUT_CHARS", "1000"))
    if not cleaned:
        raise BadInputError("Please enter a non-empty message.")
    if len(cleaned) > max_chars:
        raise BadInputError(f"Message exceeds maximum length of {max_chars} characters.")
    return cleaned
