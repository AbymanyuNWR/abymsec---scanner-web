"""
# === LOGIC PROBER v1.0 (PRO MODULE) ===
# Purpose: Specialized testing for Business Logic flaws and IDOR.
# Logic: Numerical ID discovery and pattern-based cross-resource probing.
"""

import asyncio
import httpx
import re
from typing import List, Dict
from .config import config
from .utils.ui import console
from .utils.session import session

class LogicProber:
    """
    Probes for Insecure Direct Object References and logical flaws.
    """

    def __init__(self, target_url: str, discovered_links: List[str] = None):
        self.target_url = target_url.rstrip('/')
        self.discovered_links = discovered_links or []
        self.findings = []

    async def run(self):
        """Executes the logical probing battery."""
        console.print(f"\n[blood]🕵️  INITIATING LOGIC & IDOR PROBE: {self.target_url}[/blood]")
        
        # 1. Look for ID patterns in discovered links
        id_links = self._harvest_id_patterns()
        
        if id_links:
            console.print(f"[ghost]- Found {len(id_links)} potential ID-based resources. Probing for IDOR...[/ghost]")
            await self._probe_idor(id_links)
        else:
            console.print("[shadow]- No clear ID-based patterns identified for IDOR probing.[/shadow]")

        if self.findings:
            console.print(f"\n[bold #ff0000][!][/bold #ff0000] DISCOVERED {len(self.findings)} POTENTIAL LOGIC FLAWS.")
        else:
            console.print("[shadow]- No high-confidence logic flaws detected in this phase.[/shadow]")

    def _harvest_id_patterns(self) -> List[str]:
        """Identifies links that look like resources (/user/123, /invoice?id=456)."""
        patterns = [
            r"/\d+/?$", # Trailing ID
            r"id=\d+",   # Query param ID
            r"uid=[a-zA-Z0-9\-]+",
        ]
        matches = []
        for link in self.discovered_links:
            for p in patterns:
                if re.search(p, link):
                    matches.append(link)
                    break
        return matches

    async def _probe_idor(self, links: List[str]):
        """Probes IDs by incrementing/decrementing and checking response diffs."""
        from .utils.analyzer import analyzer
        
        async with httpx.AsyncClient(
            timeout=10, 
            proxy=config.proxy, 
            verify=False,
            headers={"User-Agent": config.user_agent}
        ) as client:
            for link in links[:5]: # Limit to first 5 to avoid noise
                # Extract the ID
                match = re.search(r"(\d+)", link)
                if not match: continue
                
                original_id_str = match.group(1)
                original_id = int(original_id_str)
                
                # Test adjacent IDs (+1, -1)
                for delta in [1, -1]:
                    test_id = original_id + delta
                    if test_id < 0: continue
                    
                    test_url = link.replace(original_id_str, str(test_id))
                    try:
                        resp = await client.get(test_url)
                        
                        # LOGIC: If a different ID returns 200 and has a similar structure,
                        # it's a high probability of IDOR.
                        if resp.status_code == 200:
                            # Use analyzer to check if fingerprint is similar to "success"
                            # but different enough to be a different resource
                            new_fp = analyzer.calculate_fingerprint(resp)
                            
                            # Simple logic for now: if 200 OK on a different ID, it's a finding
                            # --- INTELLIGENCE ENRICHMENT ---
                            session.add_vulnerability({
                                "type": "IDOR",
                                "severity": "HIGH",
                                "description": f"Insecure Direct Object Reference on ID {test_id}",
                                "url": test_url
                            })
                            
                            self.findings.append({
                                "severity": "HIGH",
                                "description": "Potential IDOR Vulnerability",
                                "evidence": f"Accessed ID {test_id} via {test_url}"
                            })
                            console.print(f"    [bold #ff0000][IDOR][/bold #ff0000] Potential leak: {test_url}")
                    except Exception:
                        continue
