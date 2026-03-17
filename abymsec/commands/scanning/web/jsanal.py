"""
# === JS ANALYZER v1.0 (PRO MODULE) ===
# Purpose: Static analysis of JS files for secrets and DOM sinks.
# Logic: Regex-based pattern matching on static assets.
"""

import asyncio
import httpx
import re
from typing import List, Dict
from .config import config
from .utils.ui import console
from .utils.session import session

class JSAnalyzer:
    """
    Analyzes JavaScript files for sensitive information and dangerous DOM sinks.
    """

    SECRET_PATTERNS = {
        "Google API Key": r"AIza[0-9A-Za-z-_]{35}",
        "Firebase URL": r"https://.*\.firebaseio\.com",
        "Slack Webhook": r"https://hooks\.slack\.com/services/T[a-zA-Z0-9_]+/B[a-zA-Z0-9_]+/[a-zA-Z0-9_]+",
        "Generic Secret": r"(?i)(secret|token|key|password|auth|creds)[\s:=]+['\"]([a-zA-Z0-9_\-]{16,})['\"]",
        "Mailgun API Key": r"key-[0-9a-zA-Z]{32}",
    }

    SINK_PATTERNS = {
        "innerHTML": r"\.innerHTML\s*=",
        "eval()": r"eval\(",
        "document.write": r"document\.write\(",
        "setTimeout/setInterval": r"(setTimeout|setInterval)\s*\([^,]+,",
    }

    def __init__(self, target_url: str, js_urls: List[str] = None):
        self.target_url = target_url.rstrip('/')
        self.js_urls = js_urls or []
        self.findings = []
        self.semaphore = asyncio.Semaphore(5)

    async def run(self):
        """Executes the JS analysis battery."""
        if not self.js_urls:
            console.print("[shadow]- No JS files provided for analysis. Scanning landing page...[/shadow]")
            self.js_urls = [self.target_url]

        console.print(f"\n[blood]🗶  INITIATING JS SINK ANALYSIS: {len(self.js_urls)} files[/blood]")
        
        tasks = [self._analyze_file(url) for url in self.js_urls]
        await asyncio.gather(*tasks)
        
        if self.findings:
            console.print(f"\n[bold #00ffff][*][/bold #00ffff] DISCOVERED {len(self.findings)} CLIENT-SIDE FINDINGS.")
        else:
            console.print("[shadow]- No sensitive patterns or dangerous sinks identified in JS assets.[/shadow]")

    async def _analyze_file(self, url: str):
        """Fetches and analyzes a single JS file."""
        async with self.semaphore:
            try:
                async with httpx.AsyncClient(
                    timeout=10, 
                    proxy=config.proxy,
                    verify=False,
                    headers={"User-Agent": config.user_agent}
                ) as client:
                    resp = await client.get(url)
                    if resp.status_code == 200:
                        content = resp.text
                        
                        # 1. Search for Secrets
                        for name, pattern in self.SECRET_PATTERNS.items():
                            matches = re.findall(pattern, content)
                            if matches:
                                for match in matches:
                                    val = match[1] if isinstance(match, tuple) else match
                                    description = f"Hardcoded {name}"
                                    evidence = f"{url} -> {val[:10]}..."
                                    
                                    # --- INTELLIGENCE ENRICHMENT ---
                                    session.add_vulnerability({
                                        "type": "Static Secret",
                                        "severity": "HIGH",
                                        "description": description,
                                        "url": url,
                                        "evidence": val
                                    })
                                    
                                    self.findings.append({
                                        "severity": "HIGH", 
                                        "description": description, 
                                        "evidence": evidence
                                    })
                                    console.print(f"    [bold #ff0000][SECRET][/bold #ff0000] {name} found in {url}")

                        # 2. Search for Sinks
                        for name, pattern in self.SINK_PATTERNS.items():
                            if re.search(pattern, content):
                                self.findings.append({
                                    "severity": "MEDIUM", 
                                    "description": f"Dangerous Sink: {name}", 
                                    "evidence": f"File: {url}"
                                })
                                console.print(f"    [bold #ffff00][SINK][/bold #ffff00] {name} identified in {url}")

            except Exception:
                pass
