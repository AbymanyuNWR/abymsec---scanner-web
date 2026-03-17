"""
# === MULTI-FORMAT REPORTER v5.0 (AI SUMMARY + VOICE) ===
# Purpose: Beautiful, readable, and actionable security reporting.
"""

from datetime import datetime
from pathlib import Path
from cryptography.fernet import Fernet
import base64
import json

try:
    from rich.table import Table
    from rich.console import Console
    console = Console()
except ImportError:
    console = None

class Reporter:
    """
    Generates JSON, Markdown, and Console-based reports.
    """

    def __init__(self, target: str):
        self.target = target
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.report_dir = Path.home() / "Desktop" / "abymsec_reports"
        self.report_dir.mkdir(parents=True, exist_ok=True)
        self.key_file = Path.home() / ".abymsec" / "vault.key"
        self.key = self._get_or_create_key()

    def _get_or_create_key(self):
        """Secure key management for AES encryption."""
        if self.key_file.exists():
            return self.key_file.read_bytes()
        key = Fernet.generate_key()
        self.key_file.parent.mkdir(parents=True, exist_ok=True)
        self.key_file.write_bytes(key)
        return key

    def generate(self, findings: list):
        """Main report generation entry point."""
        print(f"[*] Exporting results for {self.target}...")

        # 1. Console Output
        self._print_to_console(findings)

        # 2. JSON Export
        self._export_json(findings)

        # 3. Markdown/HTML Export
        self._export_markdown(findings)
        self._export_html(findings)

    def _print_to_console(self, findings):
        if not console:
            return

        table = Table(title=f"Scan Results: {self.target}")
        table.add_column("Severity", style="bold red")
        table.add_column("Description")
        table.add_column("Evidence")

        for f in findings:
            if not isinstance(f, dict): continue
            
            sev = f.get("severity", "INFO")
            desc = f.get("description", f.get("type", f.get("url", "Finding Detected")))
            evidence = f.get("evidence", f.get("url", f.get("payload", "N/A")))
            
            table.add_row(str(sev), str(desc), str(evidence))
        
        console.print(table)

    def _export_json(self, findings):
        from .config import config
        report_path = self.report_dir / f"webscan_{self.timestamp}.json"
        data = json.dumps({"target": self.target, "findings": findings}, indent=4).encode()
        
        # === SEGREGATED SECURE STORAGE ===
        if hasattr(config, 'secure_storage') and config.secure_storage:
             f = Fernet(self.key)
             encrypted_data = f.encrypt(data)
             report_path = report_path.with_suffix(".json.enc")
             with open(report_path, "wb") as f_out:
                 f_out.write(encrypted_data)
        else:
            with open(report_path, "wb") as f_out:
                f_out.write(data)

    def _export_markdown(self, findings):
        # Implementation for markdown report
        pass

    def _export_html(self, findings):
        """Generates a professional HTML dashboard."""
        report_path = self.report_dir / f"dashboard_{self.timestamp}.html"
        
        html_template = f"""
        <html>
        <head>
            <title>ABYMSEC Intelligence Report</title>
            <style>
                body {{ font-family: 'Inter', sans-serif; background: #0a0a0a; color: #eee; padding: 40px; }}
                h1 {{ color: #8B0000; border-bottom: 2px solid #8B0000; padding-bottom: 10px; }}
                .finding {{ background: #1a1a1a; padding: 20px; border-left: 5px solid #8B0000; margin-bottom: 20px; }}
                .severity-HIGH {{ color: #ff4444; font-weight: bold; }}
                .severity-MEDIUM {{ color: #ffbb33; font-weight: bold; }}
                .evidence {{ font-family: monospace; background: #000; padding: 10px; display: block; margin-top: 10px; }}
            </style>
        </head>
        <body>
            <h1>ABYMSEC ELITE INTELLIGENCE REPORT</h1>
            <p>Target: {self.target}</p>
            <p>Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
            <hr/>
        """
        
        for f in findings:
            if not isinstance(f, dict): continue
            
            sev = f.get("severity", "INFO")
            desc = f.get("description", f.get("type", f.get("url", "Finding Detected")))
            evidence = f.get("evidence", f.get("url", f.get("payload", "N/A")))
            
            html_template += f"""
            <div class="finding">
                <span class="severity-{sev}">[{sev}]</span> 
                <strong>{desc}</strong>
                <span class="evidence">{evidence}</span>
            </div>
            """
            
        html_template += "</body></html>"
        
        with open(report_path, "w") as f:
            f.write(html_template)
        print(f"[+] Dashboard generated: {report_path}")
