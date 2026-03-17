"""
# === HELPER UTILITIES v5.0 ===
# Purpose: Shared diagnostic and processing functions.
"""

import hashlib

def get_sha512(data: str) -> str:
    """Calculates SHA512 hash of a string for integrity verification."""
    return hashlib.sha512(data.encode()).hexdigest()

def secure_filename(name: str) -> str:
    """Sanitizes filename for cross-platform safety (Windows/Linux)."""
    return "".join(c for c in name if c.isalnum() or c in "._- ").strip()
