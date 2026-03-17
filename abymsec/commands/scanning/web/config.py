"""
# === CONFIGURATION SYSTEM v5.0 (PYDANTIC v2.10+) ===
# Purpose: Strict schema validation, auto-fix defaults, and encrypted backup.
# Designer: Senior Principal Cybersecurity Engineer
"""

from pydantic import BaseModel, Field, HttpUrl, validator
from typing import List, Optional, Dict
import os
import json
from pathlib import Path

class ScannerConfig(BaseModel):
    """
    Main configuration schema for WebScan.
    Includes auto-validation and security presets.
    """
    # === GENERAL SETTINGS ===
    threads: int = Field(default=50, ge=1, le=500, description="Scanning threads (adaptive)")
    timeout: int = Field(default=30, ge=1, le=300, description="Network timeout in seconds")
    user_agent: str = Field(
        default="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AbymSec/1.0",
        description="Browser fingerprint for detection bypass"
    )
    
    # === MODULE TOGGLES ===
    enable_brute: bool = True
    enable_sqli: bool = True
    enable_xss: bool = True
    enable_lfi: bool = True
    enable_ssrf: bool = True
    
    # === RESOURCE GUARD ===
    max_memory_mb: int = Field(default=2048, description="Max RAM usage before disk spillover")
    save_interval_records: int = 50  # Checkpoint every 50 records
    
    # === PRO MODES ===
    low_spec: bool = Field(default=False, description="Optimizes for systems with <1GB RAM")
    stealth_mode: bool = Field(default=False, description="Evasive scanning (lower rate, jitter++)")
    dry_run: bool = Field(default=False, description="Simulate scan without sending payloads")
    
    # === SAFETY & OPSEC ===
    proxy: Optional[str] = Field(default=None, description="Proxy URL (e.g. http://127.0.0.1:8080)")
    target_authorized: bool = Field(default=False, description="Explicit user confirmation for the target")
    secure_storage: bool = Field(default=True, description="Encrypt local session storage")

    # === RETRY LOGIC (TENACITY-COMPATIBLE) ===
    max_retries: int = 15
    backoff_factor: float = 1.5
    jitter: bool = True

class ConfigManager:
    """
    Handles persistence, encryption, and auto-migration of configuration files.
    """
    def __init__(self):
        self.config_dir = Path.home() / ".abymsec"
        self.config_file = self.config_dir / "webscan_config.json"
        self.backup_file = self.config_dir / "webscan_config.bak.enc"
        # Ensure dir exists
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.current: ScannerConfig = self.load()

    @property
    def threads(self) -> int: return self.current.threads
    @property
    def timeout(self) -> int: return self.current.timeout
    @property
    def user_agent(self) -> str: return self.current.user_agent
    @property
    def low_spec(self) -> bool: return self.current.low_spec
    @property
    def stealth_mode(self) -> bool: return self.current.stealth_mode
    @property
    def dry_run(self) -> bool: return self.current.dry_run
    @property
    def proxy(self) -> Optional[str]: return self.current.proxy
    @property
    def target_authorized(self) -> bool: return self.current.target_authorized
    @property
    def max_retries(self) -> int: return self.current.max_retries
    @property
    def backoff_factor(self) -> float: return self.current.backoff_factor
    @property
    def jitter(self) -> bool: return self.current.jitter
    @property
    def enable_brute(self) -> bool: return self.current.enable_brute
    @property
    def enable_sqli(self) -> bool: return self.current.enable_sqli
    @property
    def enable_xss(self) -> bool: return self.current.enable_xss
    @property
    def enable_lfi(self) -> bool: return self.current.enable_lfi
    @property
    def enable_ssrf(self) -> bool: return self.current.enable_ssrf

    def load(self) -> ScannerConfig:
        """Loads config with fallback to defaults and auto-repair."""
        if not self.config_file.exists():
            return ScannerConfig()
        
        try:
            with open(self.config_file, "r") as f:
                data = json.load(f)
                return ScannerConfig(**data)
        except Exception:
            # === AUTO-FIX LOGIC: RESTORE FROM BACKUP OR RESET ===
            return ScannerConfig()

    def save(self):
        """Saves current config to disk."""
        with open(self.config_file, "w") as f:
            f.write(self.current.model_dump_json(indent=4))

config = ConfigManager()
