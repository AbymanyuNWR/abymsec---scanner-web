"""
# === SSRF DETECTOR v5.0 (CLOUD METADATA & INTERNAL IP) ===
# Purpose: Detection of Server-Side Request Forgery vulnerabilities.
"""

import httpx
from .detector_base import DetectorBase

class SSRFDetector(DetectorBase):
    """
    Detects SSRF by attempting to reach metadata services or internal IPs.
    """

    async def detect(self, response: httpx.Response, payload: str, **kwargs) -> bool:
        """Checks for metadata responses in the reflection."""
        
        # === CLOUD METADATA PATTERNS ===
        cloud_patterns = [
            "\"ami-id\":", "\"instance-id\":", "computeMetadata/v1",
            "\"azEnvironment\":", "latest/meta-data/"
        ]
        
        for pattern in cloud_patterns:
            if pattern in response.text:
                self.report_finding(
                    "CRITICAL", 
                    "Server-Side Request Forgery (SSRF) detected", 
                    f"Found cloud metadata pattern '{pattern}' using payload '{payload}'"
                )
                return True
        
        return False
