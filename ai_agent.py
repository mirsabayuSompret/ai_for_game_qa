import threading
import time
import random
import uuid
import datetime
from typing import List, Dict, Any, Optional

from storage import Storage


def _now_iso() -> str:
    return datetime.datetime.utcnow().isoformat() + "Z"


def recommend_fix(title: str, description: str, severity: str) -> str:
    # Simple rule-based recommendations for MVP
    if "crash" in title.lower() or "exception" in description.lower():
        return "Collect stack traces, reproduce with deterministic seed, add null checks and validate resources before use."
    if "visual" in title.lower() or "graphics" in description.lower():
        return "Check LOD/asset streaming, ensure textures are loaded, validate shaders and GPU logs."
    if "physics" in title.lower() or "collision" in description.lower():
        return "Log collision layers and bounds, add regression tests for object interactions, tune physics timestep."
    if severity.lower() in ("high", "critical"):
        return "Prioritize immediate triage: collect repro steps, capture logs and video, assign to engineering for hotfix."
    return "Gather repro steps, attach logs and screenshots, and add a unit/integration test covering the case."


class AIAgent:
    """A tiny simulated AI testing agent for games.

    The agent runs in a background thread and emits events and occasional bug reports to Storage.
    """

    DEFAULT_SCENARIOS = [
        "main_menu_navigation",
        "level_load",
        "npc_interaction",
        "physics_interaction",
        "render_sequence",
    ]

    def __init__(self, storage: Storage, step_delay: float = 1.0):
        self.storage = storage
        self.step_delay = step_delay
        self._thread: Optional[threading.Thread] = None
        self._stop = threading.Event()

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2.0)

    def _emit_event(self, scenario: str, action: str, outcome: str, meta: str = ""):
        evt = {
            "id": str(uuid.uuid4()),
            "ts": _now_iso(),
            "scenario": scenario,
            "action": action,
            "outcome": outcome,
            "meta": meta,
        }
        self.storage.add_event(evt)

    def _emit_bug(self, scenario: str, title: str, description: str, severity: str):
        bug = {
            "id": str(uuid.uuid4()),
            "ts": _now_iso(),
            "title": title,
            "description": description,
            "severity": severity,
            "recommendation": recommend_fix(title, description, severity),
            "scenario": scenario,
        }
        self.storage.add_bug(bug)

    def _run(self):
        while not self._stop.is_set():
            scenario = random.choice(self.DEFAULT_SCENARIOS)
            action = random.choice(["press_button", "move_camera", "spawn_npc", "apply_force", "open_popup"])
            # Simulate outcome
            if random.random() < 0.92:
                outcome = "ok"
                meta = ""
            else:
                # Randomly produce an anomalous outcome
                outcome = random.choice(["warning", "error", "crash"])
                meta = random.choice(["null_ref", "asset_missing", "high_latency", "invalid_transform"])

            self._emit_event(scenario, action, outcome, meta)

            # Decide whether to report a bug
            prob_bug = 0.08
            if outcome == "crash":
                prob_bug = 0.9
            if random.random() < prob_bug:
                title = "Crash during %s" % scenario if outcome == "crash" else "%s anomaly in %s" % (outcome, scenario)
                description = f"Observed {outcome} while performing {action} in scenario {scenario}; meta={meta}"
                severity = random.choices(["low", "medium", "high"], weights=[60, 30, 10])[0]
                if outcome == "crash":
                    severity = "high"
                self._emit_bug(scenario, title, description, severity)

            time.sleep(self.step_delay)
