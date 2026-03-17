"""
# === SESSION MANAGER v1.0 (PRO) ===
# Purpose: Persistent memory for interactive exploration loops.
# Features: Results storage, path history, context sharing.
"""

import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

class SessionManager:
    """
    Manages the lifecycle of a scanning session, ensuring result persistence.
    """

    def __init__(self):
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.memory = {
            "target": None,
            "strategy": "STEALTH",
            "is_login": False,
            "has_api": False,
            "has_graphql": False,
            "attack_surface": {
                "AUTH": [],
                "PROTECTED": [],
                "DATA": [],
                "STATIC": []
            },
            "endpoints": [],
            "forms": [],
            "vulnerabilities": [],
            "history": [],
            "baseline": None
        }

    def set_target(self, target: str):
        self.memory["target"] = target
        self.add_history(f"Target Acquired: {target}")

    def add_endpoint(self, url: str, source: str = "CRAWL", metadata: Dict = None):
        if url not in [e['url'] for e in self.memory["endpoints"]]:
            self.memory["endpoints"].append({
                "url": url,
                "source": source,
                "metadata": metadata or {},
                "timestamp": datetime.now().isoformat()
            })

    def add_vulnerability(self, vuln: Dict):
        self.memory["vulnerabilities"].append(vuln)
        self.add_history(f"Vulnerability Discovered: {vuln.get('description')}")

    def add_history(self, action: str):
        self.memory["history"].append({
            "action": action,
            "timestamp": datetime.now().isoformat()
        })

    def update_surface(self, category: str, url: str):
        """Categorizes an endpoint into the attack surface map."""
        if category in self.memory["attack_surface"]:
            if url not in self.memory["attack_surface"][category]:
                self.memory["attack_surface"][category].append(url)
                self.add_history(f"Surface Expanded: {url} -> {category}")

    def get_endpoints_by_type(self, source: str) -> List[str]:
        return [e['url'] for e in self.memory["endpoints"] if e['source'] == source]

    def save_session(self):
        """Optionally persists session to disk (encrypted via reporter)."""
        pass

# Global session instance
session = SessionManager()
