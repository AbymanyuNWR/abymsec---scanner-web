"""
# === SECRET REAPER v1.0 (PRO MODULE) ===
# Purpose: High-speed sensitive file discovery and leakage detection.
# Logic: Signature-based HEAD/GET probing with WAF avoidance.
"""

import asyncio
import httpx
from typing import List, Dict
from .config import config
from .utils.ui import console
from .utils.session import session

class SecretReaper:
    """
    Scans for sensitive files and directories that often leak credentials or source code.
    """

    SIGNATURES = [
        # Environment & Config
        ".env", ".env.local", ".env.production", "config.php", "web.config",
        "settings.py", "db.php", "database.yml",
        # Version Control
        ".git/config", ".git/HEAD", ".svn/entries",
        # Backups & Temp
        "backup.sql", "db.sql", "config.php.bak", "index.php.old",
        "project.zip", "src.zip", "www.tar.gz",
        # Credentials & Logs
        "error.log", "access.log", "debug.log", "passwd",
        ".aws/credentials", ".ssh/id_rsa"
    ]

    def __init__(self, target_url: str):
        self.target_url = target_url.rstrip('/')
        self.results = []
        self.semaphore = asyncio.Semaphore(10 if not config.low_spec else 3)

    async def run(self):
        """Executes the high-speed reaper scan."""
        console.print(f"\n[blood]👁️  INITIATING SECRET REAPER: {self.target_url}[/blood]")
        
        tasks = [self._probe(sig) for sig in self.SIGNATURES]
        await asyncio.gather(*tasks)
        
        if self.results:
            console.print(f"\n[bold #ff0000][!] HARVESTED {len(self.results)} SENSITIVE LEAKS![/bold #ff0000]")
        else:
            console.print("[shadow]- No high-priority secrets found in standard locations.[/shadow]")

    async def _probe(self, path: str):
        """Probes a single signature path."""
        async with self.semaphore:
            if config.dry_run: return

            url = f"{self.target_url}/{path}"
            try:
                async with httpx.AsyncClient(
                    timeout=5, 
                    follow_redirects=False, 
                    proxy=config.proxy,
                    verify=False,
                    headers={"User-Agent": config.user_agent}
                ) as client:
                    # Use HEAD first for speed
                    resp = await client.head(url)
                    
                    # If 200 or 403 (sometimes 403 means it exists but forbidden, interesting!)
                    if resp.status_code == 200:
                        # --- INTELLIGENCE ENRICHMENT ---
                        session.update_surface("PROTECTED", url)
                        session.add_vulnerability({
                            "type": "Data Leakage",
                            "severity": "HIGH",
                            "description": f"Sensitive file exposed: {path}",
                            "url": url
                        })
                        self.results.append({"url": url, "severity": "HIGH", "type": "Secret Leakage"})
                        console.print(f"    [bold #ff0000][MATCH][/bold #ff0000] Found: {url}")
                    elif resp.status_code == 403 and ".git" in path:
                         # --- INTELLIGENCE ENRICHMENT ---
                         session.update_surface("PROTECTED", url)
                         self.results.append({"url": url, "severity": "MEDIUM", "type": "Possible Leakage"})
                         console.print(f"    [bold #ffff00][LOCKED][/bold #ffff00] Potentially sensitive: {url}")

            except Exception:
                pass
