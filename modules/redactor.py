"""
redactor.py
Member 3 — Redaction Logic
Supports full redaction and partial masking modes.
"""

import re
from typing import List, Dict


def _partial_mask(value: str, pii_type: str) -> str:
    """
    Return a partially masked version of a PII value.
    Keeps first few chars visible, masks the rest with *.
    """
    if pii_type == "Email":
        parts = value.split("@")
        local = parts[0]
        visible = local[:2] if len(local) > 2 else local[0]
        return visible + "*" * (len(local) - len(visible)) + "@" + parts[1]

    if pii_type in ("Phone",):
        return value[:4] + "*" * (len(value) - 4)

    if pii_type == "Aadhaar":
        digits = re.sub(r"\s", "", value)
        return "**** **** " + digits[-4:]

    if pii_type == "Credit Card":
        digits = re.sub(r"[\s\-]", "", value)
        return "**** **** **** " + digits[-4:]

    if pii_type == "PAN":
        return value[:2] + "***" + value[5:]

    if pii_type == "Passport":
        return value[0] + "******" + value[-1]

    # Default: show first char, mask rest
    if len(value) <= 2:
        return "*" * len(value)
    return value[0] + "*" * (len(value) - 2) + value[-1]


def redact_text(text: str, pii_list: List[Dict], mode: str = "full") -> str:
    """
    Replace all PII in text.

    Args:
        text     : original text
        pii_list : output from detect_all_pii()
        mode     : "full"    → [REDACTED]
                   "partial" → partial mask (e.g. 9876*****)
                   "tag"     → [NAME], [EMAIL], etc.

    Returns:
        Redacted text string.
    """
    # Sort by length descending to avoid partial-match conflicts
    sorted_pii = sorted(pii_list, key=lambda x: len(x["value"]), reverse=True)

    redacted = text
    for item in sorted_pii:
        original = item["value"]
        ptype    = item["type"]

        if mode == "full":
            replacement = "[REDACTED]"
        elif mode == "partial":
            replacement = _partial_mask(original, ptype)
        elif mode == "tag":
            replacement = f"[{ptype.upper().replace(' ', '_')}]"
        elif mode == "blackbar":
            # Classic black bar redaction — █ repeated to match original length
            replacement = "█" * max(len(original), 6)
        else:
            replacement = "[REDACTED]"

        # Escape for regex, replace all occurrences
        redacted = re.sub(re.escape(original), replacement, redacted)

    return redacted


def calculate_risk(pii_list: List[Dict]) -> str:
    """
    Risk score based on PII count.
    0–2  → Low
    3–5  → Medium
    6+   → High
    """
    count = len(pii_list)

    # Boost risk for sensitive types
    sensitive_types = {"Aadhaar", "PAN", "Credit Card", "Passport"}
    sensitive_count = sum(1 for p in pii_list if p["type"] in sensitive_types)

    if sensitive_count >= 2 or count >= 6:
        return "High"
    elif count >= 3:
        return "Medium"
    else:
        return "Low"


RISK_COLORS = {
    "Low":    "#22c55e",   # green
    "Medium": "#f59e0b",   # amber
    "High":   "#ef4444",   # red
}
