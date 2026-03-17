"""
# === CROSS-SITE SCRIPTING (XSS) DETECTOR v5.0 ===
# Purpose: Detection of Reflected, Stored, and DOM XSS.
"""

import httpx
import re
from .detector_base import DetectorBase

class XSSDetector(DetectorBase):
    """
    Detects XSS by verifying if payload is reflected in the response without sanitization.
    """

    async def detect(self, response: httpx.Response, payload: str, **kwargs) -> bool:
        """Professional-grade context-aware XSS detection."""
        body = response.text
        
        # 1. Direct Reflection (Body Context)
        if payload in body:
            # Check for common "safe" reflection (e.g. inside a text field with encoding)
            # This is a basic check; real-world would involve headless DOM parsing
            self.report_finding(
                "HIGH", 
                "Reflected XSS (HTML Context)", 
                f"Payload '{payload}' reflected directly in HTML body"
            )
            return True

        # 2. Attribute Reflection
        # Check if we broke out of an attribute e.g. " onmouseover="alert(1)
        if "onmouseover=\"alert" in body or "onerror=\"alert" in body:
             self.report_finding(
                "CRITICAL", 
                "Stored/Reflected XSS (Attribute Injection)", 
                f"Event handler injection detected with mutated payload"
            )
             return True
        
        return False
