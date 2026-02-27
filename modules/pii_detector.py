"""
pii_detector.py
Member 1 — PII Detection Specialist
Combines Regex patterns + spaCy NER to detect all major PII types.
"""

import re
from typing import List, Dict

# ── spaCy (graceful fallback if not installed) ──────────────────────────────
try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    SPACY_AVAILABLE = True
except Exception:
    SPACY_AVAILABLE = False

# ── Regex Patterns ───────────────────────────────────────────────────────────
PATTERNS: Dict[str, str] = {
    # Email
    "Email":            r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}",

    # Phone — handles: +1-555-123-4567 / +91-9876543210 / (555) 123-4567 / 9876543210
    "Phone":            r"\b(?:\+?(?:1|91)[\s\-]?)?(?:\(?\d{3}\)?[\s\-]?\d{3}[\s\-]?\d{4}|[6-9]\d{9})\b",

    # Indian IDs
    "PAN":              r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
    "Aadhaar":          r"\b\d{4}\s?\d{4}\s?\d{4}\b",

    # US SSN — 123-45-6789
    "SSN":              r"\b\d{3}[\-\s]\d{2}[\-\s]\d{4}\b",

    # Driver License — DL-98765432 or DL 98765432
    "Driver License":   r"\bDL[\-\s]?\w{6,12}\b",

    # Credit Card
    "Credit Card":      r"\b(?:\d{4}[\s\-]?){3}\d{4}\b",

    # Date of Birth — handles:
    #   15/08/1994  |  15-08-1994  |  March 15, 1993  |  15 March 1993
    "Date of Birth":    r"\b(?:(?:0?[1-9]|[12]\d|3[01])[\/\-\.](?:0?[1-9]|1[0-2])[\/\-\.]\d{2,4}|"
                        r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
                        r"\s+\d{1,2},?\s+\d{4}|"
                        r"\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)"
                        r"\s+\d{4})\b",

    # Passport — Indian (A1234567) and generic
    "Passport":         r"\b[A-Z]{1,2}[0-9]{6,8}\b",

    # Network
    "IPv4 Address":     r"\b(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\b",
    "URL":              r"https?://[^\s]+",

    # Indian-specific
    "Vehicle Number":   r"\b[A-Z]{2}[\s\-]?\d{2}[\s\-]?[A-Z]{1,2}[\s\-]?\d{4}\b",
    "IFSC Code":        r"\b[A-Z]{4}0[A-Z0-9]{6}\b",
}

SPACY_LABEL_MAP = {
    "PERSON": "Name",
    "ORG":    "Organization",
    "GPE":    "Location",
    "LOC":    "Location",
    "FAC":    "Location",
}

# Words that spaCy wrongly flags — ignore these
SPACY_IGNORE = {
    "username", "email", "phone", "address", "ssn", "dob",
    "work", "mobile", "personal", "current", "previous",
    "ca", "ny", "dr", "mr", "ms", "mrs", "st", "ave", "blvd",
}


def detect_regex_pii(text: str) -> List[Dict]:
    results = []
    for pii_type, pattern in PATTERNS.items():
        for match in re.finditer(pattern, text):
            results.append({
                "type":   pii_type,
                "value":  match.group(),
                "start":  match.start(),
                "end":    match.end(),
                "source": "regex",
            })
    return results


def detect_spacy_pii(text: str) -> List[Dict]:
    if not SPACY_AVAILABLE:
        return []
    doc = nlp(text)
    results = []
    for ent in doc.ents:
        friendly = SPACY_LABEL_MAP.get(ent.label_)
        if not friendly:
            continue
        value = ent.text.strip()
        # Skip short tokens, single words for non-PERSON, and known false positives
        if len(value) < 3:
            continue
        if value.lower() in SPACY_IGNORE:
            continue
        # For names: must have at least 2 words (First + Last) to reduce false positives
        if ent.label_ == "PERSON" and len(value.split()) < 2:
            continue
        results.append({
            "type":   friendly,
            "value":  value,
            "start":  ent.start_char,
            "end":    ent.end_char,
            "source": "spacy",
        })
    return results


def deduplicate(pii_list: List[Dict]) -> List[Dict]:
    seen_values = set()
    unique = []
    for item in sorted(pii_list, key=lambda x: x["source"] != "regex"):
        key = item["value"].strip().lower()
        if key not in seen_values:
            seen_values.add(key)
            unique.append(item)
    return unique


def detect_all_pii(text: str) -> List[Dict]:
    """
    Master function — combine regex + spaCy, deduplicate, return final list.
    Returns: [{"type": str, "value": str, "start": int, "end": int, "source": str}]
    """
    combined = detect_regex_pii(text) + detect_spacy_pii(text)
    return deduplicate(combined)


if __name__ == "__main__":
    sample = (
        "Hello, I am Rahul Sharma. "
        "Email: rahul.sharma@gmail.com | Phone: 9876543210 "
        "PAN: ABCDE1234F | Aadhaar: 1234 5678 9012 "
        "DOB: 15/08/1995 | CC: 4111 1111 1111 1111"
    )
    for p in detect_all_pii(sample):
        print(f"[{p['source'].upper():6}] {p['type']:15} → {p['value']}")
