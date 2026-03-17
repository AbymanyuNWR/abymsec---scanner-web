"""
# === VULNERABILITY DETECTOR BASE CLASS v5.0 ===
# Purpose: Standardized interface for all detection modules.
"""

from abc import ABC, abstractmethod
import httpx
from typing import Dict, Any, Optional

class DetectorBase(ABC):
    """
    Abstract base class for all vulnerability detectors.
    """

    def __init__(self):
        self.findings = []

    @abstractmethod
    async def detect(self, response: httpx.Response, payload: str, **kwargs) -> bool:
        """Main detection logic."""
        pass

    def report_finding(self, severity: str, desc: str, evidence: str):
        """Adds a finding to the session results."""
        self.findings.append({
            "severity": severity,
            "description": desc,
            "evidence": evidence
        })
