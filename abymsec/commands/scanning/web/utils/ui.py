"""
# === ABYMSEC 'THE VOID' UI ENGINE v5.2 ===
# Purpose: Extremely scary, dark-themed CLI presentation.
# Features: Blood-red gradients, glitch ASCII, intimidated layout, Dynamic Console Proxy.
"""

from rich.console import Console, Group
from rich.theme import Theme
from rich.panel import Panel
from rich.text import Text
from rich.align import Align
from rich import box
import time
import sys

# === THE DARK THEME ===
scary_theme = Theme({
    "blood": "bold #8B0000",
    "void": "#0a0a0a",
    "ghost": "#3a3a3a",
    "warning": "bold #ff0000",
    "shadow": "italic #1a1a1a",
    "glitch": "bold #ff3333"
})

def get_console():
    """Returns a console instance, ensuring it picks up the latest sys.stdout/encoding."""
    return Console(theme=scary_theme, safe_box=True)

class ConsoleProxy:
    """
    Delegates all calls to the active ui.console.
    This prevents 'stale references' when terminal encoding is stabilized mid-run.
    """
    def __getattr__(self, name):
        # We reach into the 'ui' object created at the end of this module
        return getattr(ui.console, name)
    
    def __repr__(self):
        return repr(ui.console)

class ScaryUI:
    """
    Handles the 'menacing' visual presentation of AbymSec.
    """
    def __init__(self):
        self._console = get_console()

    @property
    def console(self):
        return self._console

    def refresh(self):
        """Forces the UI engine to re-detect terminal and encoding."""
        self._console = get_console()

    BANNER_ASCII = r"""
 [blood]
      █████╗ ██████╗ ██╗   ██╗███╗   ███╗███████╗███████╗ ██████╗
     ██╔══██╗██╔══██╗╚██╗ ██╔╝████╗ ████║██╔════╝██╔════╝██╔════╝
     ███████║██████╔╝ ╚████╔╝ ██╔████╔██║███████╗█████╗  ██║     
     ██╔══██║██╔══██╗  ╚██╔╝  ██║╚██╔╝██║╚════██║██╔══╝  ██║     
     ██║  ██║██████╔╝   ██║   ██║ ╚═╝ ██║███████║███████╗╚██████╗
     ╚═╝  ╚═╝╚═════╝    ╚═╝   ╚═╝     ╚═╝╚══════╝╚══════╝ ╚═════╝
 [/blood]
            [shadow]The shadows are watching. The void is calling.[/shadow]
    """

    def show_banner(self):
        """Displays the intimidating AbymSec banner with a glitch effect."""
        self.console.clear()
        banner_text = Text.from_markup(ScaryUI.BANNER_ASCII)
        self.console.print(Align.center(banner_text))
        self.console.print(Align.center("[blood]v5.0.0-STABLE | INFRASTRUCTURE UNDER CONTROL[/blood]"))
        self.console.print("\n")

    def show_seamless_menu(self, state_data: dict, low_spec: bool, stealth: bool, dry_run: bool, proxy: str, clear_screen: bool = True):
        """Ultra-Pro Menu with Real-Time Intelligence."""
        from rich.table import Table
        
        # 1. State Hub
        target = state_data.get("target", "None")
        status = state_data.get("state", "IDLE")
        uptime = state_data.get("uptime", "00:00:00")
        last_log = state_data.get("last_action", "System Ready")
        findings = state_data.get("latest_findings", [])
        
        header_elements = [
            Text.from_markup(f"[shadow]TARGET:[/shadow] [bold white]{target}[/bold white]"),
            Text.from_markup(f"[shadow]STATUS:[/shadow] [blood]{status}[/blood] | [shadow]UPTIME:[/shadow] {uptime}"),
            Text.from_markup(f"[shadow]LAST LOG: [/shadow] [italic green]{last_log}[/italic green]"),
            Text.from_markup("━" * 50)
        ]
        
        # 2. Findings Summary (PRO TABLE)
        if findings:
            findings_table = Table(title="[bold red]💀 RECENT HARVEST[/bold red]", border_style="blood", box=box.SIMPLE)
            findings_table.add_column("Severity", style="bold red", width=10)
            findings_table.add_column("Finding", style="white")
            for f in findings[:8]:
                if isinstance(f, dict):
                    sev = str(f.get('severity', 'INFO'))
                    desc = str(f.get('description', f.get('url', 'Unknown')))
                else:
                    sev = "INFO"
                    desc = str(f)
                
                sev_color = "red" if "CRIT" in sev or "HIGH" in sev else "yellow" if "MED" in sev else "green"
                findings_table.add_row(f"[{sev_color}]{sev}[/]", desc)
            
            header_elements.append(findings_table)
            header_elements.append(Text.from_markup("━" * 50))

        menu_items = [
            "[blood][1][/blood] 💀  [bold]INFILTRATE TARGET[/bold] [ghost](Full Automated Infiltration)[/ghost]",
            "[blood][2][/blood] 🕸️   [ghost]SHADOW SPIDER[/ghost]",
            "[blood][3][/blood] 🔨  [ghost]OBLITERATE DIRECTORIES[/ghost]",
            "[blood][4][/blood] 🌐  [ghost]API INTELLIGENCE[/ghost]",
            "[blood][5][/blood] 👁️   [ghost]SECRET REAPER[/ghost]",
            "[blood][6][/blood] ☣️   [ghost]VOID FUZZER[/ghost]",
            "[blood][7][/blood] 🔐  [ghost]AUTH & SESSION AUDIT[/ghost]",
            "[blood][8][/blood] 🕵️   [ghost]BUSINESS LOGIC PROBE[/ghost]",
            "[blood][9][/blood] 📊  [ghost]VIEW SOULS (RESULTS)[/ghost]",
            "[blood][10][/blood] [ghost]JS SINK ANALYSIS[/ghost]",
            "",
            "[ghost]━━━ CONFIGURATION ━━━[/ghost]",
            f"[blood][11][/blood] [ghost]LOW-SPEC:[/ghost] {'[green]ON[/green]' if low_spec else 'OFF'}",
            f"[blood][12][/blood] [ghost]STEALTH: [/ghost] {'[green]ON[/green]' if stealth else 'OFF'}",
            f"[blood][13][/blood] [ghost]PROXY:   [/ghost] {proxy if proxy else 'NONE'}",
            f"[blood][14][/blood] [ghost]DRY-RUN: [/ghost] {'[green]ON[/green]' if dry_run else 'OFF'}",
            "[blood][0][/blood] 🚪  [bold]ESCAPE THE VOID[/bold]",
        ]

        # Combine items into a renderable Group
        content_group = Group(*header_elements, *[Text.from_markup(item) for item in menu_items])

        panel = Panel(
            content_group,
            title="[warning] ABYMSEC ELITE INTERFACE [/warning]",
            subtitle="[blood]NO PAUSE - SEAMLESS PROTOCOL[/blood]",
            border_style="blood",
            box=box.DOUBLE,
            padding=(1, 4)
        )
        
        if clear_screen:
            self.show_banner()
        
        self.console.print(Align.center(panel))
        self.console.print("")

    def loading_glitch(self, duration=2):
        """Displays a scary glitching loading bar."""
        with self.console.status("[glitch]INITIALIZING VOID PROTOCOLS...[/glitch]", spinner="bouncingBar", spinner_style="blood"):
            time.sleep(duration)

# CRITICAL: Singleton and Proxy
ui = ScaryUI()
console = ConsoleProxy() # Every file 'from ... import console' now gets this dynamic proxy
