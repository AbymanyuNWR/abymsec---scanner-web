"""
# === ABYMSEC INTELLIGENCE ENGINE v1.0 (PRO) ===
# Purpose: Real-time decision making and attack strategy generation.
# Logic: Analyzes session context + findings to suggest tactical next steps.
"""

from typing import List, Dict, Any
from .session import session

class IntelligenceEngine:
    """
    The 'Brain' of ABYMSEC. Analyzes the void and finds the path to domination.
    """

    @staticmethod
    def analyze_findings(protocol: str, findings: List[Any]) -> Dict[str, Any]:
        """
        Interprets raw tool output and generates a tactical summary + next actions.
        """
        analysis = "Analysis Complete: Superficial surface mapped."
        next_actions = [
            {"id": "9", "label": "View All Results", "protocol": "REPORT"},
            {"id": "0", "label": "Return to Main Menu", "protocol": "MENU"}
        ]

        # --- LOGIC LAYER: CONTEXTUAL ENRICHMENT ---
        if protocol == "CRAWL":
            # Shadow Spider Analysis
            auth_found = any("/login" in str(f) or "auth" in str(f) for f in findings)
            api_found = any("/api" in str(f) or "v1" in str(f) for f in findings)
            
            if auth_found:
                session.memory["is_login"] = True
                analysis = "CRITICAL: Authentication surface detected. Entry point identified."
                next_actions.insert(0, {"id": "7", "label": "Audit Authentication Flow", "protocol": "AUTH_AUDIT"})
            
            if api_found:
                session.memory["has_api"] = True
                analysis = "INTEL: API architecture discovered. Potential for backend exposure."
                next_actions.insert(1, {"id": "4", "label": "Map API Intelligence", "protocol": "API_DISCOVERY"})

        elif protocol == "API_DISCOVERY":
            # API Intel Analysis
            graphql_found = any("graphql" in str(f).lower() for f in findings)
            if graphql_found:
                session.memory["has_graphql"] = True
                analysis = "HIGH RISK: GraphQL endpoint identified. Complex data structure exposure possible."
                next_actions.insert(0, {"id": "6", "label": "Introspect & Fuzz GraphQL", "protocol": "VOID_FUZZER"})
            else:
                analysis = "INTEL: Standard REST API detected. Mapping parameters..."
                next_actions.insert(0, {"id": "8", "label": "Probe Business Logic (REST)", "protocol": "LOGIC_PROBE"})

        elif protocol == "BRUTE":
            # Obliterate Directories Analysis
            forbidden_admin = any("/admin" in str(f) and "403" in str(f) for f in findings)
            if forbidden_admin:
                analysis = "OPPORTUNITY: Hidden Admin area detected (403). Potential for Header Injection or Bypass."
                next_actions.insert(0, {"id": "6", "label": "Fuzz Admin Bypass Vectors", "protocol": "VOID_FUZZER"})

        elif protocol == "SECRET_REAPER":
            # Reaper Analysis
            if not findings:
                analysis = "NO SURFACE LEAKS: Escalating depth. Switching to recursive memory scan."
                next_actions.insert(0, {"id": "10", "label": "Analyze JS Sinks & Deps", "protocol": "JS_ANALYSIS"})
            else:
                analysis = f"HARVEST: {len(findings)} sensitive leaks found. Source code exposure likely."
                next_actions.insert(0, {"id": "2", "label": "Crawl Discovery from Leaks", "protocol": "CRAWL"})

        return {
            "analysis": analysis,
            "next_actions": next_actions
        }

    @staticmethod
    def get_attack_graph() -> List[str]:
        """Builds a human-readable attack path summary."""
        path = ["START"]
        if session.memory["is_login"]: path.append("AUTH_SURFACE")
        if session.memory["has_api"]: path.append("API_LAYER")
        if session.memory["has_graphql"]: path.append("GRAPHQL_DATA_CORE")
        
        # Add findings count as weight
        path.append(f"FINDINGS({len(session.memory.get('vulnerabilities', []))})")
        return path

intelligence_engine = IntelligenceEngine()
