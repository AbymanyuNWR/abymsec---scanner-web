"""
# === STATE CONTROLLER v1.0 (PRO) ===
# Purpose: Orchestrates 20+ seamless states without blocking.
# Features: Non-blocking transitions, real-time log updates, menu sync.
"""

from enum import Enum, auto
from typing import Dict, Any, List
from datetime import datetime

class ScanState(Enum):
    MENU_MAIN = auto()
    PREFLIGHT = auto()
    CRAWL = auto()
    BRUTE = auto()
    API_DISCOVERY = auto()
    SECRET_REAPER = auto()
    VOID_FUZZER = auto()
    AUTH_AUDIT = auto()
    LOGIC_PROBE = auto()
    JS_ANALYSIS = auto()
    RESULT_SUMMARY = auto()
    IDLE_WAIT = auto()
    TRANSITION = auto()
    INFILTRATING = auto()
    EXPORTING = auto()
    ERROR_RECOVERY = auto()
    CLEANUP = auto()
    SUSPENDED = auto()
    UPDATING_CONFIG = auto()
    ABORTING = auto()

class StateController:
    def __init__(self):
        self.current_state = ScanState.MENU_MAIN
        self.target = None
        self.last_action = "System Ready"
        self.latest_findings = []
        self.start_time = datetime.now()
        self.logs = []

    def set_state(self, state: ScanState, log_msg: str = None):
        self.current_state = state
        if log_msg:
            self.add_log(log_msg)

    def add_log(self, msg: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.last_action = msg
        self.logs.append(f"[{timestamp}] {msg}")
        if len(self.logs) > 5:
            self.logs.pop(0)

    @property
    def status_report(self) -> Dict[str, Any]:
        return {
            "state": self.current_state.name,
            "target": self.target or "None",
            "uptime": str(datetime.now() - self.start_time).split('.')[0],
            "last_action": self.last_action,
            "latest_findings": self.latest_findings
        }

state_controller = StateController()
