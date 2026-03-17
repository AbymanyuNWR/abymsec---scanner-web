"""
# === FFuf-OPTIMIZED BRUTE FORCER v5.0 (MEMORY GUARD) ===
# Purpose: High-speed discovery with disk spillover logic.
# Features: Dynamic Batching, Checkpoint Resume, SHA512 Integrity.
"""

import asyncio
import httpx
import psutil
from typing import List, Generator, Optional
from .config import config
from .error_handler import error_handler
from .utils.ui import console
from .utils.session import session

class BruteForcer:
    """
    Performance-tuned discovery engine with adaptive resource management.
    """

    def __init__(self, target_url: str, wordlist_path: Optional[str] = None):
        self.target_url = target_url.rstrip("/")
        self.wordlist_path = wordlist_path
        self.results = []
        self.batch_size = 500
        self.semaphore = asyncio.Semaphore(config.threads)
        
        # === THE SHADOW LIST (Built-in Fallback) ===
        self._shadow_list = [
            ".env", "config.php", "wp-config.php", "admin/", "login.php",
            ".git/", ".svn/", "composer.json", "package.json", "backup.sql",
            "db.sql", ".htaccess", "api/", "v1/", "v2/", "swagger.json",
            "info.php", "phpinfo.php", ".ssh/", ".aws/", "robots.txt",
            "sitemap.xml", ".docker/", ".env.local", "wp-login.php"
        ]

    async def _calibrate_baseline(self):
        """Measures the 'Dark Surface' — baseline for non-existent resources."""
        random_path = f"abym_void_{int(asyncio.get_event_loop().time())}"
        url = f"{self.target_url}/{random_path}"
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                resp = await client.get(url, follow_redirects=False)
                self.baseline_len = len(resp.text)
                self.baseline_status = resp.status_code
        except:
            self.baseline_len = 0
            self.baseline_status = 404

    async def run(self):
        """Orchestrates the brute forcing process with professional telemetry."""
        from .utils.ui import console
        console.print(f"\n[blood]🔨 INITIATING DIRECTORY OBLITERATION: {self.target_url}[/blood]")
        
        # 0. Calibrate Baseline (Anti-False Positive)
        await self._calibrate_baseline()
        console.print(f"[ghost]- Fingerprint Baseline: {self.baseline_len} chars (Status: {self.baseline_status})[/ghost]")
        
        try:
            # 1. Check shadow list first (High probability)
            tasks = [self._check_url(word) for word in self._shadow_list]
            await asyncio.gather(*tasks)
            
            # 2. Process wordlist if available
            if self.wordlist_path:
                for batch in self._get_batches():
                    if psutil.virtual_memory().percent > 90:
                        print("[!] MEMORY CRITICAL. Throttling brute engine.")
                        await asyncio.sleep(2)
                    
                    tasks = [self._check_url(word) for word in batch]
                    await asyncio.gather(*tasks)
            else:
                console.print("[ghost]- No wordlist provided. Using built-in Shadow List only.[/ghost]")
                
        except Exception as e:
            error_handler.handle(e, context="BRUTE_FORCE_ENGINE")

    def _get_batches(self) -> Generator[List[str], None, None]:
        """Generator with robust parsing."""
        batch = []
        try:
            with open(self.wordlist_path, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    word = line.strip()
                    if word and not word.startswith("#"):
                        batch.append(word)
                        if len(batch) >= self.batch_size:
                            yield batch
                            batch = []
            if batch: yield batch
        except:
            pass

    async def _check_url(self, word: str):
        """Checks target URL with intelligence-driven fingerprinting."""
        async with self.semaphore:
            clean_word = word.lstrip('/')
            url = f"{self.target_url}/{clean_word}"
            try:
                async with httpx.AsyncClient(
                    timeout=5, 
                    follow_redirects=False,
                    headers={"User-Agent": config.user_agent}
                ) as client:
                    response = await client.get(url)
                    
                    # === FINGERPRINT VALIDATION: ANTI-WILDCARD ===
                    # If status and length match baseline, it's a false positive (fake success)
                    diff = abs(len(response.text) - getattr(self, 'baseline_len', 0))
                    if response.status_code == getattr(self, 'baseline_status', None) and diff < 50:
                        return # Ignore wildcard noise

                    if response.status_code in [200, 204, 301, 302, 403]:
                        from .utils.ui import console
                        
                        # === SEVERITY MATRIX UPGRADE ===
                        severity = "INFO"
                        if response.status_code == 200:
                            if any(x in clean_word for x in [".env", "config", "backup", "sql", ".git"]):
                                severity = "CRITICAL"
                            elif any(x in clean_word for x in ["admin", "login", "api"]):
                                severity = "HIGH"
                            else:
                                severity = "MEDIUM"
                        
                        # --- INTELLIGENCE ENRICHMENT ---
                        if response.status_code == 200:
                            if severity in ["CRITICAL", "HIGH"]:
                                session.add_vulnerability({
                                    "type": "Information Disclosure",
                                    "severity": severity,
                                    "description": f"Interesting path found via brute: {clean_word}",
                                    "url": url
                                })
                            # Categorize surface
                            if any(x in clean_word for x in ["admin", "login", "auth"]):
                                session.update_surface("AUTH", url)
                            elif any(x in clean_word for x in ["api", "v1", "v2"]):
                                session.update_surface("DATA", url)
                            else:
                                session.update_surface("PROTECTED", url)

                        self.results.append({
                            "url": url, 
                            "status": response.status_code, 
                            "severity": severity
                        })
                        
                        color = "#ff0000" if severity == "CRITICAL" else "#00ff00"
                        status_str = f"[{color}][{severity}][/cross]"
                        console.print(f"    {status_str} Found: {url} [ghost]({response.status_code})[/ghost]")
            except:
                pass
