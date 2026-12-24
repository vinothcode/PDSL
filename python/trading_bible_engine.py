"""Source-faithful Trading Bible engine scaffold. No signals are emitted yet."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES_PATH = ROOT / "python" / "book_rules.json"

def load_rule_registry():
    return json.loads(RULES_PATH.read_text(encoding="utf-8"))

def evaluate_setup(*args, **kwargs):
    """Fail closed until each required book rule is implemented and validated.

    This deliberately returns NO TRADE. It must not be replaced by inferred
    indicators, generic SMC logic, or guessed thresholds.
    """
    registry = load_rule_registry()
    pending = [r["id"] for r in registry["rules"] if r["status"] != "implemented_and_validated"]
    return {
        "decision": "NO TRADE",
        "reason": "Book rules are not yet fully implemented and validated.",
        "pending_rule_ids": pending,
        "source_policy": registry["policy"],
    }
