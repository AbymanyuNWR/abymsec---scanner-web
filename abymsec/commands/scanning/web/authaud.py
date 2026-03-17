"""
# === AUTH AUDITOR v1.0 (PRO MODULE) ===
# Purpose: Deep testing of authentication and session management protocols.
# Logic: Cookie security analysis, session fixation, and common login flaws.
"""

import asyncio
import httpx
from typing import List, Dict
from .config import config
from .utils.ui import console
from .utils.session import session

class AuthAuditor:
    """
    Audits authentication mechanisms and session security tokens.
    """

    def __init__(self, target_url: str):
        self.target_url = target_url.rstrip('/')
        self.findings = []

    async def run(self):
        """Executes the authentication and session audit."""
        console.print(f"\n[blood]🔐 INITIATING AUTH & SESSION AUDIT: {self.target_url}[/blood]")
        
        await self._audit_cookies()
        await self._test_session_fixation()
        
        if self.findings:
            console.print(f"\n[bold #ff0000][!][/bold #ff0000] IDENTIFIED {len(self.findings)} AUTH/SESSION SECURITY FLAWS.")
        else:
            console.print("[shadow]- No immediate session or cookie vulnerabilities detected.[/shadow]")

    async def _audit_cookies(self):
        """Analyzes cookie security flags (Secure, HttpOnly, SameSite)."""
        console.print("[ghost]- Analyzing cookie security flags...[/ghost]")
        try:
            async with httpx.AsyncClient(
                timeout=10, 
                proxy=config.proxy,
                verify=False,
                headers={"User-Agent": config.user_agent}
            ) as client:
                resp = await client.get(self.target_url)
                cookies = resp.cookies
                
                if not cookies:
                    console.print("    [shadow]- No cookies issued by target.[/shadow]")
                    return

                for cookie in cookies:
                    # Note: httpx cookies don't easily expose flags like HttpOnly in the jar 
                    # We might need to check Set-Cookie headers directly
                    raw_header = resp.headers.get("Set-Cookie", "")
                    if raw_header:
                        if "httponly" not in raw_header.lower():
                            self.findings.append({
                                "severity": "MEDIUM", 
                                "description": "Cookie missing HttpOnly flag", 
                                "evidence": f"Cookie: {cookie.name}"
                            })
                            console.print(f"    [bold #ffff00][WARN][/bold #ffff00] Missing HttpOnly: {cookie.name}")
                        
                        if "secure" not in raw_header.lower() and self.target_url.startswith("https"):
                            self.findings.append({
                                "severity": "MEDIUM", 
                                "description": "Cookie missing Secure flag", 
                                "evidence": f"Cookie: {cookie.name}"
                            })
                            console.print(f"    [bold #ffff00][WARN][/bold #ffff00] Missing Secure: {cookie.name}")

        except Exception:
            pass

    async def _test_session_fixation(self):
        """Tests if the application accepts pre-defined session IDs."""
        console.print("[ghost]- Probing for potential Session Fixation...[/ghost]")
        
        # 1. Define common session cookie names
        session_cookie_names = ["session", "sessionid", "sid", "PHPSESSID", "ASPSESSIONID", "jsessionid"]
        dummy_value = "abymsec_fake_session_12345"
        
        try:
            async with httpx.AsyncClient(
                timeout=10, 
                proxy=config.proxy, 
                verify=False,
                headers={"User-Agent": config.user_agent}
            ) as client:
                # Try to inject a fake session cookie
                for name in session_cookie_names:
                    resp = await client.get(self.target_url, cookies={name: dummy_value})
                    
                    # If the server reflects the same cookie back OR doesn't send a new Set-Cookie code 
                    # it MIGHT be vulnerable if it's a login page.
                    # Logic: If Set-Cookie is NOT present in the response, it means it accepted the dummy.
                    if "Set-Cookie" not in resp.headers:
                        # This is a weak indicator but worth flagging as INFO
                        pass 
                    
                    # High confidence: if the server sends the SAME dummy value back in Set-Cookie
                    sc = resp.headers.get("Set-Cookie", "")
                    if dummy_value in sc:
                        # --- INTELLIGENCE ENRICHMENT ---
                        session.add_vulnerability({
                            "type": "Session Fixation",
                            "severity": "HIGH",
                            "description": f"Critical Session Fixation on {name}",
                            "url": self.target_url
                        })
                        self.findings.append({
                            "severity": "HIGH",
                            "description": "Critical Session Fixation Vulnerability",
                            "evidence": f"Server accepted and reflected dummy session: {name}={dummy_value}"
                        })
                        console.print(f"    [bold #ff0000][VULN][/bold #ff0000] Session Fixation detected on {name}!")

        except Exception:
            pass
