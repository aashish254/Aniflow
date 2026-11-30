"""
Skip ad / QC / blank / no-dialogue panels before narration & TTS.

Combines webtoon-skip-ads heuristics with dialogue emptiness checks so humor
(and normal) review modes don't narrate banners or silent art-only frames.
"""
from __future__ import annotations

import os
import re
from collections import Counter
from typing import Iterable

# Site watermarks / promo spam often OCR'd onto story pages
_WATERMARK_RE = re.compile(
    r"(?i)\b("
    r"baotangtruyenvip\.com|zettruyen|manhuaus|đọc tại|doc tai|"
    r"www\.[a-z0-9.-]+\.(com|net|vip)|scanlation"
    r")\b"
)

_EMPTY_MARKERS = {
    "",
    "(no dialogue)",
    "(none)",
    "empty",
    "n/a",
    "none",
}


def strip_watermarks(text: str) -> str:
    if not text:
        return ""
    cleaned = _WATERMARK_RE.sub("", text)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def is_blank_dialogue(text: str | None) -> bool:
    """True when panel has no usable story dialogue for TTS/humor."""
    if text is None:
        return True
    t = strip_watermarks(str(text)).strip()
    if not t:
        return True
    if t.lower() in _EMPTY_MARKERS:
        return True
    # Bracket-only / SFX-ish markers with no latin/vietnamese letters
    if t.startswith("[") and t.endswith("]") and len(t) < 40:
        return True
    letters = re.findall(r"[A-Za-zÀ-ỹĂăÂâÊêÔôƠơƯưĐđ]", t)
    if len(letters) < 2:
        return True
    return False


def looks_like_ad_text(text: str | None) -> bool:
    if not text:
        return False
    t = text.lower()
    needles = (
        "đọc tại", "doc tai", "subscribe", "theo dõi", "quảng cáo",
        "promotion", "promo", "anti-piracy", "chỉ đọc tại",
    )
    return any(n in t for n in needles) or bool(_WATERMARK_RE.search(text))


def filter_story_page_paths(paths: Iterable[str], min_height: int = 700, width_tol: int = 40):
    """Drop short banners / non-dominant-width promo pages before stitch."""
    paths = [p for p in paths if p and os.path.isfile(p)]
    if not paths:
        return [], []
    try:
        from PIL import Image
    except ImportError:
        return list(paths), []

    sizes = []
    for p in paths:
        try:
            w, h = Image.open(p).size
            sizes.append((p, w, h))
        except Exception:
            sizes.append((p, 0, 0))

    widths = Counter(w for _, w, _ in sizes if w > 0)
    story_w = widths.most_common(1)[0][0] if widths else 0
    kept, skipped = [], []
    for p, w, h in sizes:
        reasons = []
        if h and h < min_height:
            reasons.append("short-banner")
        if story_w and w and abs(w - story_w) > width_tol:
            reasons.append("non-story-width")
        if reasons:
            skipped.append((p, reasons))
        else:
            kept.append(p)
    return kept, skipped


def should_skip_panel_for_narration(panel: dict, dialogue: str | None = None,
                                    require_dialogue: bool = False) -> tuple[bool, str]:
    """
    Return (skip?, reason).
    require_dialogue=True for humor / text-anchored modes: silent panels are omitted.
    """
    text = dialogue if dialogue is not None else panel.get("text") or panel.get("dialogue") or ""
    text = strip_watermarks(text)

    if looks_like_ad_text(text):
        return True, "ad-or-promo-text"

    path = panel.get("path") or panel.get("art_panel_path") or ""
    if path and os.path.isfile(path):
        try:
            from PIL import Image
            w, h = Image.open(path).size
            if h < 200 or (w > 0 and h > 0 and h / max(w, 1) < 0.15):
                return True, "thin-banner-panel"
        except Exception:
            pass

    if require_dialogue and is_blank_dialogue(text):
        return True, "no-dialogue"

    return False, ""
