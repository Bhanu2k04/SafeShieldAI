"""
image_redactor.py — SafeShield AI
Draws black bars over detected PII regions in an image.

Strategy:
  1. Run Tesseract at word level to get every word + its bounding box.
  2. Reconstruct lines by grouping words with the same block/line number.
  3. For each PII value, find which words on which line it spans (exact match
     on the reconstructed line text), then black-out exactly those word boxes.
  4. No loose substring / token matching — only exact PII values are redacted.
"""

import io
import re
import unicodedata
from typing import List, Dict, Tuple

from PIL import Image, ImageDraw
import pytesseract


# ── helpers ──────────────────────────────────────────────────────────────────

def _normalize(text: str) -> str:
    """Lower-case, strip accents, collapse whitespace."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", text).strip().lower()


def _build_lines(data: dict) -> List[Dict]:
    """
    Group Tesseract word-boxes into logical lines.

    Returns a list of dicts:
        {
          "text":  str,           # full line text (space-joined)
          "norm":  str,           # normalised version for matching
          "words": [              # individual word entries
              {"text": str, "left": int, "top": int,
               "width": int, "height": int}
          ]
        }
    """
    lines: Dict[Tuple, List] = {}
    n = len(data["text"])
    for i in range(n):
        word = data["text"][i].strip()
        if not word or int(data["conf"][i]) < 0:
            continue
        key = (data["block_num"][i], data["par_num"][i], data["line_num"][i])
        lines.setdefault(key, []).append({
            "text":   word,
            "left":   data["left"][i],
            "top":    data["top"][i],
            "width":  data["width"][i],
            "height": data["height"][i],
        })

    result = []
    for key in sorted(lines):
        words = lines[key]
        # sort words left→right
        words.sort(key=lambda w: w["left"])
        line_text = " ".join(w["text"] for w in words)
        result.append({
            "text":  line_text,
            "norm":  _normalize(line_text),
            "words": words,
        })
    return result


def _find_word_boxes_for_value(pii_norm: str, lines: List[Dict]) -> List[Tuple]:
    """
    Search every reconstructed line for the normalised PII value.
    When found, return the bounding boxes of the exact words that make it up.

    Returns list of (left, top, right, bottom) tuples (one per matched span).
    """
    boxes = []
    for line in lines:
        line_norm = line["norm"]
        if pii_norm not in line_norm:
            continue

        words = line["words"]
        # Try every contiguous sub-sequence of words
        for start in range(len(words)):
            for end in range(start + 1, len(words) + 1):
                span_text = _normalize(" ".join(w["text"] for w in words[start:end]))
                if span_text == pii_norm:
                    # Compute bounding box for the span
                    span_words = words[start:end]
                    left   = min(w["left"] for w in span_words)
                    top    = min(w["top"]  for w in span_words)
                    right  = max(w["left"] + w["width"]  for w in span_words)
                    bottom = max(w["top"]  + w["height"] for w in span_words)
                    boxes.append((left, top, right, bottom))
                    # Don't break — the value might appear more than once

    return boxes


# ── public API ────────────────────────────────────────────────────────────────

def redact_image(image: Image.Image, pii_list: List[Dict]) -> Image.Image:
    """
    Draw solid black rectangles over every detected PII value in the image.

    Args:
        image    : PIL Image (RGB or RGBA)
        pii_list : list of dicts from detect_all_pii(), each with a "value" key

    Returns:
        New PIL Image with PII regions blacked out.
    """
    if not pii_list:
        return image.copy()

    img = image.convert("RGB")

    # Run Tesseract
    try:
        data = pytesseract.image_to_data(
            img,
            output_type=pytesseract.Output.DICT,
            config="--psm 3",          # auto page segmentation — works well for docs
        )
    except Exception:
        return img.copy()   # Tesseract not available

    lines = _build_lines(data)
    draw  = ImageDraw.Draw(img)
    pad   = 3   # pixels of padding around each redaction box

    # Deduplicate PII values so we don't search twice for the same thing
    seen_vals = set()
    for item in pii_list:
        raw_val  = item["value"].strip()
        pii_norm = _normalize(raw_val)
        if not pii_norm or pii_norm in seen_vals:
            continue
        seen_vals.add(pii_norm)

        boxes = _find_word_boxes_for_value(pii_norm, lines)
        for (left, top, right, bottom) in boxes:
            draw.rectangle(
                [left - pad, top - pad, right + pad, bottom + pad],
                fill="black",
            )

    return img


def image_to_bytes(img: Image.Image, fmt: str = "PNG") -> bytes:
    """Convert a PIL Image to raw bytes (for st.download_button)."""
    buf = io.BytesIO()
    img.save(buf, format=fmt.upper())
    return buf.getvalue()
