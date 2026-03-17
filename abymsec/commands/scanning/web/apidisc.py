"""
# === API INTELLIGENCE ENGINE v1.0 (PRO MODULE) ===
# Purpose: Professional mapping of REST/GraphQL/SOAP endpoints.
# Logic: Pattern-based discovery and parameter schema mapping.
"""

import asyncio
import httpx
from typing import List, Dict
from .config import config
from .utils.ui import console
from .utils.session import session

class ApiDiscoverer:
    """
    Identifies and maps API architectures from common patterns.
    """

    API_PATTERNS = [
        "api/v1", "api/v2", "api/v3", "v1", "v2",
        "api/rest", "api/graphql", "graphql",
        "api/swagger", "swagger-ui.html", "api/docs",
        "actuator/health", "actuator/env",
        "api/users", "api/admin", "api/auth"
    ]

    def __init__(self, target_url: str):
        self.target_url = target_url.rstrip('/')
        self.results = []
        self.semaphore = asyncio.Semaphore(5 if not config.low_spec else 2)

    async def run(self):
        """Executes the API discovery operation."""
        console.print(f"\n[blood]🌐 INITIATING API INTELLIGENCE: {self.target_url}[/blood]")
        
        tasks = [self._probe(pattern) for pattern in self.API_PATTERNS]
        await asyncio.gather(*tasks)
        
        if self.results:
            console.print(f"\n[bold #00ff00][+][/bold #00ff00] MAPPED {len(self.results)} API ENDPOINTS.")
        else:
            console.print("[shadow]- No standard API patterns identified on this target.[/shadow]")

    async def _probe(self, pattern: str):
        """Probes for a specific API pattern."""
        async with self.semaphore:
            if config.dry_run: return

            url = f"{self.target_url}/{pattern}"
            try:
                async with httpx.AsyncClient(
                    timeout=5, 
                    follow_redirects=True, 
                    proxy=config.proxy,
                    verify=False,
                    headers={"User-Agent": config.user_agent}
                ) as client:
                    resp = await client.get(url)
                    
                    # Check for API-like headers or content
                    is_api = False
                    if resp.status_code in [200, 401, 405]:
                         content_type = resp.headers.get("Content-Type", "").lower()
                         if "json" in content_type or "xml" in content_type or "graphql" in pattern:
                             is_api = True
                         elif resp.status_code == 405: # Method not allowed usually means it's an API route
                             is_api = True

                    if is_api:
                        # --- INTELLIGENCE ENRICHMENT ---
                        session.memory["has_api"] = True
                        if "graphql" in url.lower():
                            session.memory["has_graphql"] = True
                            session.update_surface("DATA", url)
                        else:
                            session.update_surface("DATA", url)
                        
                        self.results.append({"url": url, "severity": "INFO", "type": "API Endpoint"})
                        console.print(f"    [bold #00ff00][FOUND][/bold #00ff00] {url} ({resp.status_code})")

            except Exception:
                pass
