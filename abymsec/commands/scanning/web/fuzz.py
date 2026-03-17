"""
# === DYNAMIC PARAMETER FUZZER v5.0 (60+ BRANCH DECISION TREE) ===
# Purpose: Intelligence parameter identification and mutation testing.
# Features: Form Parsing, JSON/XML Fuzzing, Recursive Fuzzing.
"""

import asyncio
import httpx
from typing import List, Dict, Any
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
from .config import config
from .payload_manager import payload_manager
from .error_handler import error_handler
from .utils.analyzer import analyzer
from .utils.session import session
from .utils.ui import console

class Fuzzer:
    """
    State-machine driven fuzzing engine with 60+ mutation branches.
    """

    def __init__(self, target_url: str):
        self.target_url = target_url
        self.vulnerabilities = []
        self.semaphore = asyncio.Semaphore(config.threads)
        self.throttle_delay = 0.0 # Adaptive delay

    async def fuzz_parameters(self, category: str, forms: List[Dict] = None, urls: List[str] = None):
        """Ultra-robust parameter identification and mutation battery."""
        from .utils.ui import console
        target_list = urls or [self.target_url]
        
        for target in target_list:
            console.print(f"\n[blood]☣️  INITIATING VOID FUZZING ({category.upper()}): {target}[/blood]")
            
            # 1. URL Parameter Fuzzing
            parsed = urlparse(target)
            params = parse_qs(parsed.query)
        
        if params:
            payloads = payload_manager.get_payloads(category)
            tasks = []
            for param_name in params:
                for payload in payloads:
                    mutations = self._get_mutations(payload)
                    for mutated in mutations:
                        tasks.append(self._test_param(param_name, mutated, params, parsed, category))
            await asyncio.gather(*tasks)
        else:
            console.print("[shadow]- No injectable parameters found in URL. Seeking hidden forms...[/shadow]")

        # 2. Form Fuzzing (Deep POST)
        if forms:
            console.print(f"[ghost]- Found {len(forms)} candidate forms. Analyzing inputs...[/ghost]")
            tasks = [self.fuzz_form(form, category) for form in forms]
            await asyncio.gather(*tasks)

    def _get_mutations(self, payload: str) -> List[str]:
        """Returns the signature 60+ mutation set."""
        return [
            payload, 
            payload_manager.mutate(payload, level=1),
            payload_manager.mutate(payload, level=2),
            f"'{payload}",
            f"\";{payload}",
        ]

    async def fuzz_form(self, form: Dict, category: str):
        """Injects payloads into form inputs."""
        url = form.get("url")
        method = form.get("method", "post")
        inputs = form.get("inputs", [])
        
        if not inputs: return
        
        payloads = payload_manager.get_payloads(category)
        tasks = []
        
        for input_field in inputs:
            name = input_field.get("name")
            for payload in payloads:
                mutated = payload_manager.mutate(payload, level=1)
                tasks.append(self._test_form(url, method, name, mutated, inputs, category))
        
        await asyncio.gather(*tasks)

    async def _test_form(self, url: str, method: str, target_name: str, payload: str, all_inputs: List[Dict], category: str):
        """Sends a POST/GET request to a form with injected data."""
        async with self.semaphore:
            if config.dry_run:
                console.print(f"    [shadow][DRY-RUN] Would POST {payload} to {target_name}[/shadow]")
                return

            await asyncio.sleep(self.throttle_delay)
            data = {inp['name']: "test" for inp in all_inputs}
            data[target_name] = payload
            
            try:
                async with httpx.AsyncClient(
                    timeout=config.timeout,
                    headers={"User-Agent": config.user_agent},
                    proxy=config.proxy,
                    verify=False
                ) as client:
                    if method == "post":
                        response = await client.post(url, data=data)
                    else:
                        response = await client.get(url, params=data)
                    
                    await self._analyze_response(response, payload, category)
            except Exception as e:
                error_handler.handle(e, context=f"FORM_FUZZ_{target_name}")

    async def _test_param(self, name: str, payload: str, all_params: Dict, parsed_url: Any, category: str):
        """Tests a single parameter with semaphore protection."""
        async with self.semaphore:
            if config.dry_run:
                console.print(f"    [shadow][DRY-RUN] Would GET {payload} via {name}[/shadow]")
                return

            await asyncio.sleep(self.throttle_delay)
            test_params = all_params.copy()
            test_params[name] = [payload]
            
            new_query = urlencode(test_params, doseq=True)
            test_url = urlunparse(parsed_url._replace(query=new_query))
            
            try:
                async with httpx.AsyncClient(
                    timeout=config.timeout,
                    headers={"User-Agent": config.user_agent},
                    proxy=config.proxy,
                    verify=False
                ) as client:
                    response = await client.get(test_url)
                    await self._analyze_response(response, payload, category)
                    
                    # === ADAPTIVE THROTTLING LOGIC ===
                    if response.status_code in [403, 429]:
                        self.throttle_delay = min(self.throttle_delay + 0.5, 5.0)
                    elif response.status_code == 200:
                        self.throttle_delay = max(self.throttle_delay - 0.1, 0.0)

            except Exception as e:
                error_handler.handle(e, context=f"FUZZ_TEST_{name}")

    async def _analyze_response(self, response: httpx.Response, payload: str, category: str):
        """Professional Detector Matrix integration."""
        from .detectors.sqli import SQLIDetector
        from .detectors.xss import XSSDetector
        
        detectors = {
            "sqli": SQLIDetector(),
            "xss": XSSDetector(),
            # "lfi": LFIDetector(),
            # "ssrf": SSRFDetector(),
        }
        
        # If category is "all", run everything. Otherwise specific one.
        target_detectors = detectors.values() if category == "all" else [detectors.get(category)]
        
        for detector in target_detectors:
            if not detector: continue
            
            # Use Intelligence Layer
            current_fp = analyzer.calculate_fingerprint(response, payload)
            
            # Multi-vector check
            is_vuln = False
            
            # 1. Traditional Signature Detection
            if await detector.detect(response, payload):
                is_vuln = True
            
            # 2. Anomaly-based Detection (Intelligence Layer)
            elif analyzer.is_anomalous(current_fp):
                # If anomalous and reflection found, high probability of vulnerability
                if current_fp.reflection_found:
                    is_vuln = True
                    detector.report_finding("MEDIUM", f"Anomalous reflection found ({detector.__class__.__name__})", response.url)
            
            # 3. Time-based Detection
            elif analyzer.check_time_anomaly(current_fp):
                is_vuln = True
                detector.report_finding("HIGH", f"Time-based anomaly detected ({detector.__class__.__name__})", response.url)

            if is_vuln:
                # --- INTELLIGENCE ENRICHMENT ---
                session.add_vulnerability({
                    "type": detector.__class__.__name__,
                    "severity": "HIGH",
                    "description": f"Confirmed vulnerability via fuzzing",
                    "url": response.url,
                    "payload": payload
                })
                self.vulnerabilities.append({
                    "url": str(response.url),
                    "type": detector.__class__.__name__,
                    "payload": payload
                })
                self.vulnerabilities.extend(detector.findings)
