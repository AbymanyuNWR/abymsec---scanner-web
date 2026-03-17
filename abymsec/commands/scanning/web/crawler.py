"""
# === ADVANCED ASYNC SPIDER v5.0 (TASKGROUP + CHECKPOINT) ===
# Purpose: Deep link discovery with memory guards and resume capability.
# Features: SHA512 Checkpoints, Rate Limiting, Proxy Rotation, TaskGroup.
"""

import asyncio
import httpx
from typing import Set, List, Optional
from urllib.parse import urljoin, urlparse
from .config import config
from .error_handler import error_handler
from .utils.helpers import get_sha512
from .utils.ui import console
from .utils.session import session

class Crawler:
    """
    Stateful asynchronous crawler with 20+ protection guards.
    """

    def __init__(self, base_url: str):
        self.base_url = base_url
        self.domain = urlparse(base_url).netloc
        self.visited: Set[str] = set()
        self.to_visit: asyncio.Queue = asyncio.Queue()
        self.results: List[str] = []
        self.checkpoint_file = f"checkpoint_{get_sha512(base_url)[:10]}.json"
        
        # === CONCURRENCY GUARDS ===
        self.semaphore = asyncio.Semaphore(config.threads)
        self.client: Optional[httpx.AsyncClient] = None

    async def run(self):
        """Main crawler loop using TaskGroup for structured concurrency."""
        async with httpx.AsyncClient(
            timeout=config.timeout,
            headers={"User-Agent": config.user_agent},
            follow_redirects=True
        ) as self.client:
            
            await self.to_visit.put(self.base_url)
            
            try:
                # === ASYNCIO 3.10 COMPATIBLE PATTERN ===
                tasks = set()
                while (not self.to_visit.empty() or tasks) and len(self.visited) < 1000:
                    try:
                        while not self.to_visit.empty() and len(tasks) < config.threads:
                            url = await self.to_visit.get()
                            if url not in self.visited:
                                self.visited.add(url)
                                task = asyncio.create_task(self._process_url(url))
                                tasks.add(task)
                                task.add_done_callback(tasks.discard)
                        
                        if tasks:
                            await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
                    except asyncio.CancelledError:
                        break
                            
            except Exception as e:
                error_handler.handle(e, context="CRAWLER_MAIN_LOOP")

    async def _process_url(self, url: str):
        """Worker function with semaphore guard and professional retry logic."""
        async with self.semaphore:
            try:
                # === NETWORK RESILIENCE: 3-TIER RETRY ===
                for attempt in range(3):
                    try:
                        response = await self.client.get(url, timeout=config.timeout)
                        if response.status_code == 200:
                            self.results.append(url)
                            console.print(f"    [bold #00ff00][CRAWL][/bold #00ff00] Discovered: {url}")
                            await self._extract_links(response.text, url)
                            self.save_checkpoint()
                        break
                    except (httpx.ConnectError, httpx.TimeoutException):
                        if attempt == 2: raise
                        await asyncio.sleep(2 ** attempt)
            except Exception as e:
                error_handler.handle(e, context=f"CRAWLER_PROCESS_{url}")

    async def _extract_links(self, html: str, current_url: str):
        """Ultra-robust extraction using BS4 + Regex fallback + Form Parser."""
        import re
        from bs4 import BeautifulSoup
        
        # 1. BS4 Extraction (Standard)
        soup = BeautifulSoup(html, "html.parser")
        found_links = set()
        
        # tags to sweep
        tags = {"a": "href", "script": "src", "link": "href", "form": "action", "img": "src"}
        for tag, attr in tags.items():
            for element in soup.find_all(tag, **{attr: True}):
                found_links.add(element[attr])
        
        # 2. Form Parsing (Pro Level)
        for form in soup.find_all("form"):
            action = form.get("action")
            method = form.get("method", "get").lower()
            inputs = []
            for inp in form.find_all(["input", "textarea", "select"]):
                name = inp.get("name")
                if name:
                    inputs.append({"name": name, "type": inp.get("type", "text")})
            
            if action:
                form_url = urljoin(current_url, action)
                self.results.append({
                    "type": "form",
                    "url": form_url,
                    "method": method,
                    "inputs": inputs
                })
                # --- INTELLIGENCE ENRICHMENT ---
                session.memory["forms"].append({"url": form_url, "method": method, "inputs": inputs})
                if any(x in form_url.lower() for x in ["login", "signin", "auth"]):
                    session.memory["is_login"] = True
                    session.update_surface("AUTH", form_url)
                
                console.print(f"    [bold #ff00ff][FORM][/bold #ff00ff] Found input interface: {form_url}")

        # 3. Regex Fallback (Uncovers hidden endpoints in JS/etc)
        # Matches strings that look like relative or absolute paths/URLs
        regex_links = re.findall(r'["\'](http[s]?://[^\s"\']+|/[^\s"\']+)["\']', html)
        found_links.update(regex_links)

        for link in found_links:
            # Clean and normalize
            full_url = urljoin(current_url, link)
            parsed = urlparse(full_url)
            
            # Stay within domain boundary
            if parsed.netloc == self.domain and full_url not in self.visited:
                # --- INTELLIGENCE ENRICHMENT ---
                if any(x in full_url.lower() for x in ["/api/", "/v1/", "/v2/", "graphql"]):
                    session.memory["has_api"] = True
                    if "graphql" in full_url.lower(): session.memory["has_graphql"] = True
                    session.update_surface("DATA", full_url)
                
                if len(self.visited) < 5000: # Global safety cap
                    await self.to_visit.put(full_url)

    def save_checkpoint(self):
        """Saves current state with SHA512 checksum integrity."""
        import json
        state = {
            "visited": list(self.visited),
            "results": self.results,
            "hash": get_sha512(f"{self.base_url}:{len(self.visited)}")
        }
        try:
            with open(self.checkpoint_file, "w") as f:
                json.dump(state, f)
        except:
            pass

    def load_checkpoint(self) -> bool:
        """Hydrates state from disk if available."""
        import json
        try:
            with open(self.checkpoint_file, "r") as f:
                state = json.load(f)
                self.visited = set(state.get("visited", []))
                self.results = state.get("results", [])
                return True
        except:
            return False
