"""
# === LFI/PATH TRAVERSAL DETECTOR v5.0 (30+ BYPASSES) ===
# Purpose: Detection of local file inclusion on Linux and Windows.
"""

import httpx
from .detector_base import DetectorBase

class LFIDetector(DetectorBase):
    """
    Detects LFI by looking for common system file patterns in responses.
    """

    async def detect(self, response: httpx.Response, payload: str, **kwargs) -> bool:
        """Analyzes response for sensitive file content."""
        
        # === SYSTEM FILE PATTERNS ===
        linux_patterns = [
            "root:x:0:0:", "/usr/sbin/nologin", "daemon:x:1:1:"
        ]
        windows_patterns = [
            "[extensions]", "for 16-bit app support", "[MCI Extensions.BAK]"
        ]
        
        for pattern in linux_patterns + windows_patterns:
            if pattern in response.text:
                self.report_finding(
                    "CRITICAL", 
                    "Local File Inclusion (LFI) detected", 
                    f"Found system pattern '{pattern}' using payload '{payload}'"
                )
                return True
        
        return False
