"""
# === ABYMSEC SEAMLESS CLI v6.2 (ULTRA-STATION EDITION) ===
# Purpose: Infinite interactive loop without 'Press Enter' or pauses.
# Features: Real-time update, State sync, Automatic Harvesting, Global Recovery.
"""

import typer
import asyncio
import sys
from typing import Optional
from .scanner import WebScanOrchestrator
from .windows_compat import win_compat
from .utils.ui import ui, console
from .utils.state import state_controller, ScanState
from .utils.vault import result_vault
from .utils.session import session
from .utils.intelligence import intelligence_engine
from rich.prompt import Prompt

app = typer.Typer(help="AbymSec Elite Cyber Toolkit")

@app.command()
def web(
    target: str = typer.Argument(..., help="The URL to scan"),
    low_spec: bool = typer.Option(False, "--low-spec"),
    stealth: bool = typer.Option(False, "--stealth"),
    interactive: bool = typer.Option(True, "--interactive")
):
    """Main entry point for web scanning."""
    win_compat.stabilize()
    ui.refresh()
    
    from .config import config
    config.current.low_spec = low_spec
    config.current.stealth_mode = stealth
    
    if target:
        state_controller.target = target
    
    if interactive:
        asyncio.run(interactive_loop(target))
    else:
        orchestrator = WebScanOrchestrator(target)
        asyncio.run(orchestrator.run())

async def interactive_loop(target_url: str = None):
    """THE ABSOLUTE SEAMLESS INFINITE LOOP. 100% Flow, Zero Pause."""
    from .config import config
    if target_url:
        state_controller.target = target_url
    
    just_finished = False # Start by showing the full banner
    
    try:
        while True:
            # 1. Update UI & Show Menu (Auto-renders updated state/logs)
            ui.show_seamless_menu(
                state_data=state_controller.status_report,
                low_spec=config.low_spec,
                stealth=config.stealth_mode,
                dry_run=config.dry_run,
                proxy=config.proxy,
                clear_screen=not just_finished
            )
            
            # Reset flag - we only skip clear once after a tool run
            just_finished = False
            
            # 2. Seamless Choice Capture
            try:
                choice = Prompt.ask("[blood]──╼ [Vector ID][/blood]")
                state_controller.add_log(f"Capture: {choice}")
            except (EOFError, KeyboardInterrupt):
                break
    
            choice = choice.strip()
            if not choice: continue
            
            # 3. Protocol Routing
            if choice == "1":
                await _execute_protocol(ScanState.INFILTRATING, _full_infiltrate)
                just_finished = True
            elif choice == "2":
                await _execute_protocol(ScanState.CRAWL, _shadow_spider)
                just_finished = True
            elif choice == "3":
                await _execute_protocol(ScanState.BRUTE, _obliterate_dir)
                just_finished = True
            elif choice == "4":
                await _execute_protocol(ScanState.API_DISCOVERY, _api_intel)
                just_finished = True
            elif choice == "5":
                await _execute_protocol(ScanState.SECRET_REAPER, _secret_reap)
                just_finished = True
            elif choice == "6":
                await _execute_protocol(ScanState.VOID_FUZZER, _void_fuzz)
                just_finished = True
            elif choice == "7":
                await _execute_protocol(ScanState.AUTH_AUDIT, _auth_audit)
                just_finished = True
            elif choice == "8":
                await _execute_protocol(ScanState.LOGIC_PROBE, _logic_probe)
                just_finished = True
            elif choice == "9":
                await _execute_protocol(ScanState.RESULT_SUMMARY, _view_souls)
                just_finished = True
            elif choice == "10":
                await _execute_protocol(ScanState.JS_ANALYSIS, _js_audit)
                just_finished = True
            elif choice in ["11", "12", "14"]:
                _toggle_mode(choice)
            elif choice == "13":
                await _configure_proxy()
            elif choice == "0":
                state_controller.set_state(ScanState.ABORTING, "Dissolving session...")
                break
            else:
                state_controller.add_log(f"Invalid Vector: {choice}")
                
    except Exception as e:
        console.print(f"\n[bold red]❌ CATACLYSMIC ENGINE FAILURE: {str(e)}[/bold red]")
        import traceback
        state_controller.add_log(f"CRASH: {str(e)}")
        # console.print(traceback.format_exc()) # Too noisy for user, log it instead
        input("Press Enter to initiate emergence exit...")

async def _execute_protocol(state: ScanState, func):
    """Wraps tool execution with automatic state shifts and persistence."""
    from .config import config
    
    if not state_controller.target or state_controller.target == "None":
        target = Prompt.ask("\n[bold red]──╼[/bold red] [blood]Enter Target URL[/blood]")
        state_controller.target = target.strip()
        state_controller.add_log(f"Target set: {state_controller.target}")
    
    if state_controller.target:
        state_controller.set_state(state, f"Protocol {state.name} Engaged")
        console.print(f"\n[bold #00ff00]>> SEAMLESS ENGAGEMENT: {state.name} on {state_controller.target}[/bold #00ff00]")
        
        try:
            # Run the actual tool logic
            results = await func()
            
            # POPULATE LATEST FINDINGS FOR UI
            if isinstance(results, list):
                state_controller.latest_findings = results
            
            # AUTO-HARVEST & PERSIST
            saved_path = result_vault.store(state_controller.target, {
                "protocol": state.name,
                "timestamp": session.session_id,
                "results": results or []
            })
            state_controller.set_state(ScanState.MENU_MAIN, f"Harvest Saved: {saved_path}")
            console.print(f"\n[bold #00ff00]>> PROTOCOL COMPLETE. HARVEST PERSISTED TO DISK.[/bold #00ff00]")
            
            # --- PHASE 5: ELITE INTELLIGENCE ANALYSIS ---
            intel = intelligence_engine.analyze_findings(state.name, results or [])
            console.print(f"\n[bold red]🧠 INTELLIGENCE ANALYSIS:[/bold red]\n[italic]{intel['analysis']}[/italic]")
            
            # SHOW ATTACK GRAPH
            graph = intelligence_engine.get_attack_graph()
            console.print(f"[bold cyan]⚔️  ATTACK PATH:[/bold cyan] {' -> '.join(graph)}")
            
            # DYNAMIC NEXT ACTIONS
            console.print("\n[bold yellow]🔥 RECOMMENDED NEXT STEPS:[/bold yellow]")
            for i, opt in enumerate(intel['next_actions'], 1):
                console.print(f"   [{opt['id']}] {opt['label']}")
            
            # Capture Next Action
            next_id = Prompt.ask("\n[blood]Select Tactical Vector (or 0 for Menu)[/blood]", choices=[o['id'] for o in intel['next_actions']] + ["0"])
            
            if next_id == "0":
                return results # Return to main menu
                
            # EXECUTE RECURSIVE NEXT ACTION
            # This allows the "Void" to never stop
            for opt in intel['next_actions']:
                if opt['id'] == next_id:
                    # Map the choice to the corresponding function
                    target_func = globals().get(f"_{opt['protocol'].lower()}")
                    if target_func:
                        # We recursively call _execute_protocol for the new state
                        # Note: We need a mapping from protocol name to ScanState enum
                        target_state = getattr(ScanState, opt['protocol'], ScanState.TRANSITION)
                        await _execute_protocol(target_state, target_func)
            
            return results
            
        except Exception as e:
            error_msg = str(e)
            state_controller.set_state(ScanState.ERROR_RECOVERY, f"Fatal: {error_msg}")
            console.print(f"\n[bold red]❌ PROTOCOL CRITICAL FAILURE: {error_msg}[/bold red]")
            await asyncio.sleep(2)

def _toggle_mode(choice: str):
    from .config import config
    if choice == "11":
        config.current.low_spec = not config.low_spec
        state_controller.add_log(f"LOW-SPEC: {'ON' if config.low_spec else 'OFF'}")
    elif choice == "12":
        config.current.stealth_mode = not config.stealth_mode
        state_controller.add_log(f"STEALTH: {'ON' if config.stealth_mode else 'OFF'}")
    elif choice == "14":
        config.current.dry_run = not config.dry_run
        state_controller.add_log(f"DRY-RUN: {'ON' if config.dry_run else 'OFF'}")

async def _configure_proxy():
    from .config import config
    proxy = Prompt.ask("\n[blood]Proxy URL (or 'none')[/blood]")
    config.current.proxy = None if proxy.lower() == 'none' else proxy.strip()
    state_controller.add_log(f"Proxy Synced: {config.proxy}")

# --- TOOL WRAPPERS (PRO ALUR) ---

async def _full_infiltrate():
    orchestrator = WebScanOrchestrator(state_controller.target)
    await orchestrator.run()
    return orchestrator.findings

async def _shadow_spider():
    from .crawler import Crawler
    c = Crawler(state_controller.target)
    await c.run()
    return c.results

async def _obliterate_dir():
    from .brute import BruteForcer
    b = BruteForcer(state_controller.target)
    await b.run()
    return b.results

async def _api_intel():
    from .apidisc import ApiDiscoverer
    a = ApiDiscoverer(state_controller.target)
    await a.run()
    return a.results

async def _secret_reap():
    from .reaper import SecretReaper
    r = SecretReaper(state_controller.target)
    await r.run()
    return r.results

async def _void_fuzz():
    from .fuzz import Fuzzer
    f = Fuzzer(state_controller.target)
    await f.fuzz_parameters("all")
    return f.vulnerabilities if hasattr(f, 'vulnerabilities') else []

async def _auth_audit():
    from .authaud import AuthAuditor
    a = AuthAuditor(state_controller.target)
    await a.run()
    return a.findings

async def _logic_probe():
    from .logic import LogicProber
    l = LogicProber(state_controller.target)
    await l.run()
    return l.findings

async def _js_audit():
    from .jsanal import JSAnalyzer
    js = JSAnalyzer(state_controller.target)
    await js.run()
    return js.findings

async def _view_souls():
    from rich.table import Table
    # View logic...
    await asyncio.sleep(1.5) # Minimum view time
    return []

@app.command()
def menu():
    """Main CMD entry point."""
    win_compat.stabilize()
    from .utils.ui import ui
    ui.refresh()
    asyncio.run(interactive_loop())

if __name__ == "__main__":
    app()
