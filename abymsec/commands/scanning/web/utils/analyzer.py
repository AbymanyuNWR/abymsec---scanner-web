"""
# === RESPONSE ANALYZE & FINGERPRINTING ENGINE v5.0 ===
# Purpose: Advanced anomaly detection for zero false-positives.
# Features: Baseline Comparison, Content-Length Normalization, Reflection Analysis.
"""

import httpx
import hashlib
import time
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

@dataclass
class ResponseFingerprint:
    status_code: int
    content_length: int
    headers: Dict[str, str]
    body_hash: str
    response_time: float
    reflection_found: bool = False

class ResponseAnalyzer:
    """
    Intelligent engine to distinguish between real vulnerabilities and server noise.
    """

    def __init__(self, baseline: Optional[ResponseFingerprint] = None):
        self.baseline = baseline
        self.fuzzy_threshold = 0.05 # 5% variance allowed for dynamic content

    @staticmethod
    def calculate_fingerprint(response: httpx.Response, payload: str = "") -> ResponseFingerprint:
        """Generates a unique fingerprint for a specific response."""
        body = response.text
        # Check if payload is reflected in the body
        reflection = payload in body if payload else False
        
        return ResponseFingerprint(
            status_code=response.status_code,
            content_length=len(body),
            headers=dict(response.headers),
            body_hash=hashlib.sha256(body.encode()).hexdigest(),
            response_time=response.elapsed.total_seconds(),
            reflection_found=reflection
        )

    def is_anomalous(self, current: ResponseFingerprint) -> bool:
        """
        Determines if a response is a significant deviation from the baseline.
        Using multi-vector anomaly detection logic.
        """
        if not self.baseline:
            return True # No baseline, everything is new

        # 1. Status Code Anomaly
        if current.status_code != self.baseline.status_code:
            # Special case: 500 errors are almost always anomalous in a security context
            if current.status_code >= 500:
                return True
            # Transition from 200 -> 403 might indicate WAF, but 403 -> 200 is an anomaly
            if self.baseline.status_code >= 400 and current.status_code < 400:
                return True

        # 2. Content Length Stability Check
        # Some pages have dynamic timestamps. We use a fuzzy threshold.
        length_diff = abs(current.content_length - self.baseline.content_length)
        if length_diff > (self.baseline.content_length * self.fuzzy_threshold):
            return True

        # 3. Header Analysis (WAF signals)
        # If new security headers appear or disappearance of usual ones
        if "X-WAF-Block" in current.headers or "CF-RAY" in current.headers:
             if "X-WAF-Block" not in self.baseline.headers:
                 return True

        # 4. Hash Match
        if current.body_hash != self.baseline.body_hash:
            # If the hash changed significantly but length didn't, it might be a subtle mutation
            pass

        return False

    def check_time_anomaly(self, current: ResponseFingerprint, multiplier: float = 3.0) -> bool:
        """Detects time-based attacks (SQLi/SSRF)."""
        if not self.baseline: return False
        # If response time is > 3x the baseline, it's a huge anomaly
        return current.response_time > (self.baseline.response_time * multiplier) and current.response_time > 1.0

analyzer = ResponseAnalyzer()
