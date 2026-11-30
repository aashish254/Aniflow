"""
Configuration settings for Manhwa Auto Recap Maker
Full-featured local pipeline for manhwa/webtoon recap videos.
"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ─── ⚡ Speed Mode (runtime toggle, set from the Source page) ──────
# When False (default), every pipeline behaves exactly as it always has.
# When True (user enables "Speed Mode"), the pipeline switches to:
#   - VideoToolbox hardware H.264 encoding (macOS) instead of libx264 medium
#   - Parallel clip encoding workers + clip caching (mtime-based invalidation)
#   - Concurrent TTS (Edge: 6 workers, ElevenLabs: 2; Kokoro: MPS GPU)
#   - Ollama keep_alive so the LLM stays loaded between panels
# Individual steps read this flag at runtime; the toggle is stored per project
# in PipelineState.settings['fast_mode'] and propagated here by the orchestrator.
SPEED_MODE = False

# ⚡ Speed Mode tunables (resolved from state.settings by the orchestrator).
# Keys: clip_workers, encoder, edge_workers, elevenlabs_workers, kokoro_gpu
SPEED_SETTINGS = {}

# ⚡ Concurrency for the AI steps (extraction + narration Phase 1) when Speed
# Mode is ON. 2 is the sweet spot for Ollama on Apple Silicon — the runner
# batches requests without thrashing the KV cache. Override via env var.
AI_SPEED_WORKERS = int(os.getenv("AI_SPEED_WORKERS", "2"))

# ─── Top-level organisation ──────────────────────────────────────
INPUT_DIR  = os.path.join(BASE_DIR, "input")   # raw source images
OUTPUT_DIR = os.path.join(BASE_DIR, "output")  # all generated artefacts
MODELS_DIR = os.path.join(BASE_DIR, "models")  # YOLO / ML model files
TEMP_DIR   = os.path.join(BASE_DIR, "temp")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
CAST_DIR   = os.path.join(BASE_DIR, "casts")
PROJECTS_DIR = os.path.join(BASE_DIR, "projects")  # legacy (kept for compat)

# ─── New Organized Folder Structure ──────────────────────────────
# Each pipeline stage has its own top-level folder for clean organization
MANHWA_DOWNLOAD_DIR = os.path.join(BASE_DIR, "manhwa_download")  # Raw downloaded images
MANHWA_STITCH_DIR   = os.path.join(BASE_DIR, "manhwa_stitch")    # Stitched full pages
MANHWA_DETECT_DIR   = os.path.join(BASE_DIR, "manhwa_detect")    # Detection metadata
MANHWA_CROP_DIR     = os.path.join(BASE_DIR, "manhwa_crop")      # Cropped panels
MANHWA_TEXT_DIR     = os.path.join(BASE_DIR, "manhwa_text")      # Extracted text
MANHWA_AUDIO_DIR    = os.path.join(BASE_DIR, "manhwa_audio")     # Generated audio
MANHWA_CLIPS_DIR    = os.path.join(BASE_DIR, "manhwa_clips")     # Final video clips

# Legacy folders (kept for backward compatibility)
RAW_MANHWA_DIR = os.path.join(INPUT_DIR, "raw_manhwa")
MANHWA_PANEL_DIR             = os.path.join(OUTPUT_DIR, "manhwa_panel")
MANHWA_PANEL_WITH_BUBBLE_DIR = os.path.join(OUTPUT_DIR, "Manhwa_panel_with_bubble")
PANEL_BUBBLE_DIR             = os.path.join(OUTPUT_DIR, "panel_bubble")
EXTRACTED_TXT_DIR            = os.path.join(OUTPUT_DIR, "extracted_txt")
NARRATION_DIR                = os.path.join(OUTPUT_DIR, "narration")
AUDIO_OUTPUT_DIR             = os.path.join(OUTPUT_DIR, "audio")
VIDEO_OUTPUT_DIR             = os.path.join(OUTPUT_DIR, "video")

# Ensure directories exist
for d in [INPUT_DIR, OUTPUT_DIR, MODELS_DIR, TEMP_DIR, ASSETS_DIR, CAST_DIR,
          PROJECTS_DIR,
          # New organized folders
          MANHWA_DOWNLOAD_DIR, MANHWA_STITCH_DIR, MANHWA_DETECT_DIR,
          MANHWA_CROP_DIR, MANHWA_TEXT_DIR, MANHWA_AUDIO_DIR, MANHWA_CLIPS_DIR,
          # Legacy folders
          RAW_MANHWA_DIR,
          MANHWA_PANEL_DIR, MANHWA_PANEL_WITH_BUBBLE_DIR,
          PANEL_BUBBLE_DIR, EXTRACTED_TXT_DIR, NARRATION_DIR,
          AUDIO_OUTPUT_DIR, VIDEO_OUTPUT_DIR]:
    os.makedirs(d, exist_ok=True)

# Sub-asset directories
BGM_DIR = os.path.join(ASSETS_DIR, "bgm")
WATERMARK_DIR = os.path.join(ASSETS_DIR, "watermarks")
BACKGROUNDS_DIR = os.path.join(ASSETS_DIR, "backgrounds")
INTROS_DIR = os.path.join(ASSETS_DIR, "intros")
OUTROS_DIR = os.path.join(ASSETS_DIR, "outros")

for d in [BGM_DIR, WATERMARK_DIR, BACKGROUNDS_DIR, INTROS_DIR, OUTROS_DIR]:
    os.makedirs(d, exist_ok=True)

# ─── YOLO Panel Detection ─────────────────────────────────────────
YOLO_MODEL_PATH = os.getenv("YOLO_MODEL_PATH",
    os.path.join(MODELS_DIR, "manhwa_panel_cropped.pt"))
PANEL_WITH_BUBBLE_MODEL_PATH = os.getenv("PANEL_WITH_BUBBLE_MODEL_PATH",
    os.path.join(MODELS_DIR, "panel_with_bubble_text.pt"))
PANEL_CONF_THRESHOLD = float(os.getenv("PANEL_CONF_THRESHOLD", "0.25"))
PANEL_IMG_SIZE = int(os.getenv("PANEL_IMG_SIZE", "1024"))
MIN_PANEL_SIDE = int(os.getenv("MIN_PANEL_SIDE", "60"))
DEFAULT_PANEL_EXTRACTION_METHOD = "yolo"

# ─── Magi v2 OCR (port from YTV3) ─────────────────────────────────
OCR_ENGINE = os.getenv("OCR_ENGINE", "qwen")  # "qwen" | "magi" | "tesseract" | "manga-ocr"
MAGI_MODEL_ID = os.getenv("MAGI_MODEL_ID",
    os.path.join(BASE_DIR, "magiv2"))
DEFAULT_TEXT_EXTRACTION_METHOD = "magi"

# ─── Ollama / 9router Settings ────────────────────────────────────
USE_NINE_ROUTER = os.getenv("USE_NINE_ROUTER", "0") == "1"
NINE_ROUTER_HOST = os.getenv("NINE_ROUTER_HOST", "http://127.0.0.1:20128")
NINE_ROUTER_API_KEY = os.getenv("NINE_ROUTER_API_KEY", "")

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5vl:7b")               # Legacy fallback
VISION_MODEL  = os.getenv("VISION_MODEL", "qwen2.5vl:3b")       # Step 1 — The Eyes (text extraction + scene description)
WRITER_MODEL  = os.getenv("WRITER_MODEL", "qwen2.5vl:3b") # Step 2 — The Writer (narration) [legacy, used when DECOUPLED_NARRATION=False]
# Step 2b — Pure-text storyteller (decoupled pipeline).
# gemma3:27b writes noticeably more natural, human-sounding recap narration
# than smaller models. Override via TEXT_WRITER_MODEL env var (e.g. qwen2.5:14b
# on machines with <24GB VRAM/RAM — the narrator auto-falls-back to whatever
# text model is installed if the preferred one is missing).
TEXT_WRITER_MODEL = os.getenv("TEXT_WRITER_MODEL", "gemma3:27b")
DECOUPLED_NARRATION = True         # True = Vision Parser → Text Storyteller (recommended)
OLLAMA_TIMEOUT = 180  # seconds per panel
LLM_IMAGE_MAX_SIDE = int(os.getenv("LLM_IMAGE_MAX_SIDE", "1400"))

# ─── Locale / UI language ─────────────────────────────────────────
# "vi" = Vietnamese UI labels + default Vietnamese narration/TTS.
# "en" = English defaults. Override via ANIFLOW_LOCALE.
ANIFLOW_LOCALE = os.getenv("ANIFLOW_LOCALE", "vi").strip().lower() or "vi"

# ─── Narration Prompt ─────────────────────────────────────────────
# Default prompts target Vietnamese "review truyện" YouTube-style narration.
# Set ANIFLOW_LOCALE=en (and restore English TTS voice) for English output.
_NARRATION_SYSTEM_PROMPT_VI = """Bạn là người kể chuyện chuyên nghiệp cho video review truyện tranh / webtoon kiểu YouTube.
Phong cách narration của bạn:
- Ngôi thứ ba, giọng kể hấp dẫn như đang review truyện cho khán giả
- Hiện tại (present tense) để tạo cảm giác đang xảy ra
- Ngắn gọn nhưng sống động (2–4 câu mỗi khung)
- Tập trung vào hành động, cảm xúc và cao trào
- Không nhắc đến "panel", "trang", "manga", "manhwa" — kể như đang kể chuyện
- Không miêu tả phong cách vẽ — chỉ kể nội dung
- Dùng ngôn ngữ kịch tính để giữ người xem

Ví dụ: "Ánh mắt cậu bé mở to vì sốc khi bóng đen hiện lên phía sau. Chưa kịp phản ứng, lưỡi dao lạnh đã áp sát cổ cậu. Tim cậu đập thình thịch — nơi này lẽ ra phải an toàn."
"""

_NARRATION_USER_PROMPT_VI = """Phân tích khung truyện này và viết lời kể review (2–4 câu) bằng tiếng Việt.
Tập trung vào: chuyện đang xảy ra, cảm xúc nhân vật, và mọi căng thẳng / hành động.
Nếu có thoại trong bong bóng, lồng ghép tự nhiên vào lời kể.
CHỈ viết lời kể, không thêm gì khác."""

_NARRATION_SYSTEM_PROMPT_EN = """You are a professional manhwa/webtoon narrator creating dramatic recap narrations.
Your narration style is:
- Third-person dramatic narration (like a YouTube recap video)
- Present tense for immediacy
- Concise but vivid (2-4 sentences per panel)
- Focus on action, emotion, and tension
- Never mention "panel", "page", "manga", or "manhwa" - narrate as if telling a story
- Don't describe art style or quality - focus on the story
- Use dramatic language to build engagement

Example: "The boy's eyes widen in shock as the shadow looms behind him. Before he can react, a cold blade presses against his neck. His heart races — this was supposed to be a safe zone."
"""

_NARRATION_USER_PROMPT_EN = """Analyze this manhwa panel and write a dramatic narration (2-4 sentences).
Focus on: what's happening, character emotions, and any tension or action.
If there are speech bubbles, incorporate the dialogue naturally into the narration.
Write ONLY the narration text, nothing else."""

if ANIFLOW_LOCALE.startswith("vi"):
    NARRATION_SYSTEM_PROMPT = os.getenv("NARRATION_SYSTEM_PROMPT", _NARRATION_SYSTEM_PROMPT_VI)
    NARRATION_USER_PROMPT = os.getenv("NARRATION_USER_PROMPT", _NARRATION_USER_PROMPT_VI)
else:
    NARRATION_SYSTEM_PROMPT = os.getenv("NARRATION_SYSTEM_PROMPT", _NARRATION_SYSTEM_PROMPT_EN)
    NARRATION_USER_PROMPT = os.getenv("NARRATION_USER_PROMPT", _NARRATION_USER_PROMPT_EN)

# ─── Narration style ──────────────────────────────────────────────
# "dramatic" = sincere YouTube recap (default)
# "humor"    = funny spoof / roast review from panel art + dialogue
# Override per-run via settings['narration_style'] or env NARRATION_STYLE.
NARRATION_STYLE = os.getenv("NARRATION_STYLE", "dramatic").strip().lower() or "dramatic"
# Humor mode skips panels with no usable dialogue (no inventing for silent art).
HUMOR_REQUIRE_DIALOGUE = os.getenv("HUMOR_REQUIRE_DIALOGUE", "1").strip() not in ("0", "false", "no")

_HUMOR_SYSTEM_PROMPT_VI = """Bạn là reviewer truyện tranh kiểu spoof hài — như kênh YouTube review truyện nhưng thích cà khịa nhẹ.
Phong cách:
- Tiếng Việt tự nhiên, dí dỏm, hơi roast nhưng không thô tục / không công kích độc hại
- Bám sát panel + thoại đã cho — KHÔNG bịa plot mới
- 1–2 câu ngắn (khoảng 15–35 từ), nói như đang bình luận live
- Được phép chọc nhẹ nhân vật / tình huống / cliché manhwa
- Không nhắc "panel", "OCR", "AI", "model"
- Không đọc nguyên văn thoại như máy — paraphrase / bình luận hài
- Bỏ qua quảng cáo / watermark / "đọc tại …"

Ví dụ: "Ơ kìa, thư tình viết cả học kỳ mà mặt vẫn như đi thi toán — crush nhìn sang một cái là tim đập loạn rồi."
"""

_HUMOR_USER_PROMPT_VI = """Dựa trên khung truyện + thoại bên dưới, viết MỘT câu bình luận review hài (spoof) bằng tiếng Việt.
Chỉ viết lời bình luận, không giải thích thêm."""

# ─── TTS Settings ────────────────────────────────────────────────
# Default: VieNeu local Vietnamese when locale=vi; else Edge.
_DEFAULT_TTS_ENGINE = "vieneu" if ANIFLOW_LOCALE.startswith("vi") else "edge"
TTS_ENGINE = os.getenv("TTS_ENGINE", _DEFAULT_TTS_ENGINE)  # vieneu | edge | kokoro | elevenlabs
# Vietnamese: VieNeu voice name, or Edge vi-VN-* when engine=edge.
_DEFAULT_TTS_VOICE = (
    os.getenv("VIENEU_VOICE", "Thiện Minh")
    if ANIFLOW_LOCALE.startswith("vi") and _DEFAULT_TTS_ENGINE == "vieneu"
    else ("vi-VN-NamMinhNeural" if ANIFLOW_LOCALE.startswith("vi") else "en-US-ChristopherNeural")
)
TTS_VOICE = os.getenv("TTS_VOICE", _DEFAULT_TTS_VOICE)
TTS_RATE = os.getenv("TTS_RATE", "-5%")  # Slightly slower for drama
TTS_PITCH = os.getenv("TTS_PITCH", "-2Hz")
# Edge TTS voice list filter: comma-separated locale prefixes, or empty for all.
# Default includes Vietnamese (+ English) so the UI can pick vi-VN voices.
_DEFAULT_TTS_LOCALE_FILTER = "vi,en" if ANIFLOW_LOCALE.startswith("vi") else "en"
TTS_LOCALE_FILTER = os.getenv("TTS_LOCALE_FILTER", _DEFAULT_TTS_LOCALE_FILTER)

# VieNeu (local ONNX Vietnamese TTS)
VIENEU_VOICE = os.getenv("VIENEU_VOICE", "Thiện Minh")
VIENEU_PRECISION = os.getenv("VIENEU_PRECISION", "fp32")  # fp32 safer on Apple Silicon / non-VNNI
VIENEU_BACKEND = os.getenv("VIENEU_BACKEND", "")  # empty = auto; set "onnx" to force CPU

# Kokoro TTS settings
KOKORO_MODEL_DIR = os.path.join(BASE_DIR, "models", "kokoro")
KOKORO_VOICE = "af_bella"  # Default Kokoro voice
KOKORO_SPEED = 1.0

# ElevenLabs TTS settings
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")  # Set via environment or UI
ELEVENLABS_MODEL = "eleven_monolingual_v1"  # or "eleven_multilingual_v2"
ELEVENLABS_VOICE_ID = ""  # Will be set by user in UI
ELEVENLABS_STABILITY = 0.5  # 0.0-1.0, lower = more variable
ELEVENLABS_SIMILARITY = 0.75  # 0.0-1.0, higher = closer to original voice

# Available narrator voices (good for recaps):
# vi-VN-NamMinhNeural - Vietnamese male (default for ANIFLOW_LOCALE=vi)
# vi-VN-HoaiMyNeural - Vietnamese female
# en-US-ChristopherNeural - Deep male (English)
# en-US-GuyNeural - Casual male
# en-US-DavisNeural - Authoritative male
# en-US-JennyNeural - Clear female
# en-GB-RyanNeural - British male
# en-AU-WilliamNeural - Australian male

# Prepended to hard-coded narrator prompts so output language follows locale
# without rewriting every prompt block.
NARRATION_LANGUAGE_DIRECTIVE = (
    "LANGUAGE: Viết TOÀN BỘ lời kể bằng tiếng Việt, theo phong cách kênh YouTube "
    "\"review truyện\". Không viết tiếng Anh.\n\n"
    if ANIFLOW_LOCALE.startswith("vi")
    else ""
)

NARRATION_HUMOR_LANGUAGE_DIRECTIVE = (
    "LANGUAGE: Viết TOÀN BỘ bình luận hài / spoof bằng tiếng Việt. "
    "Phong cách review truyện cà khịa nhẹ — không tiếng Anh, không đọc máy OCR.\n\n"
    if ANIFLOW_LOCALE.startswith("vi")
    else "LANGUAGE: Write funny spoof recap commentary in English.\n\n"
)

# ─── Video Composition ────────────────────────────────────────────
# Resolution presets
RESOLUTION_PRESETS = {
    # Portrait (9:16) - for shorts/reels
    "1080p": {"width": 1080, "height": 1920},
    "2k":    {"width": 1440, "height": 2560},
    "4k":    {"width": 2160, "height": 3840},
    # Landscape (16:9) - for YouTube videos
    "1080p_landscape": {"width": 1920, "height": 1080},
    "2k_landscape":    {"width": 2560, "height": 1440},
    "4k_landscape":    {"width": 3840, "height": 2160},
}

VIDEO_RESOLUTION = "1080p_landscape"  # Changed to landscape 16:9 by default
VIDEO_WIDTH = 1920  # 16:9 landscape for YouTube
VIDEO_HEIGHT = 1080
VIDEO_FPS = 30
VIDEO_QUALITY = "medium"  # low, medium, high

# Ken Burns effect settings
KEN_BURNS_ZOOM_RANGE = (1.0, 1.15)  # zoom from 100% to 115%
PAN_SPEED = 0.02  # pan speed factor

# Scene animation types
SCENE_ANIMATIONS = [
    "zoom_in", "zoom_out", "pan_left", "pan_right",
    "pan_up", "pan_down", "fade_in", "slide_left",
    "slide_right", "slide_up", "ken_burns", "parallax"
]

# Padding between panels (seconds)
PANEL_PADDING = 0.3  # silence between panels
INTRO_DURATION = 1.5  # black screen intro
OUTRO_DURATION = 2.0  # black screen outro

# Background settings
BACKGROUND_MODE = "blur"  # "blur", "color", "blur_color", "custom"
BACKGROUND_BLUR_RADIUS = 30
BACKGROUND_COLOR = (10, 10, 15)
BACKGROUND_COLOR_HEX = "#000000"  # For color and blur_color modes
COLOR_OVERLAY_OPACITY = 0.5  # For blur_color mode (0.0-1.0)

# BGM settings
BGM_VOLUME = 0.15  # Background music volume (0-1)
BGM_FADE_IN = 2.0  # seconds
BGM_FADE_OUT = 3.0

# Watermark
WATERMARK_OPACITY = 0.3
WATERMARK_POSITION = "bottom_right"  # top_left, top_right, bottom_left, bottom_right, center
WATERMARK_SCALE = 0.15  # relative to video width

# ─── Panel Cropper Settings ──────────────────────────────────────
MIN_PANEL_HEIGHT = 100  # Minimum panel height in pixels
MAX_PANEL_HEIGHT = 3000  # Maximum panel height
GAP_THRESHOLD = 15  # Min white gap between panels (pixels)
BORDER_COLOR_THRESHOLD = 240  # Consider pixels above this as "white/gap"
MIN_PANEL_ASPECT_RATIO = 0.2  # width/height minimum

# ─── Auto Pipeline Settings ──────────────────────────────────────
AUTO_PIPELINE_EXPORT_CLIPS = True   # Export per-panel clips in auto mode
AUTO_PIPELINE_SILENT_DURATION = 2.0 # Duration (seconds) for panels with no dialogue

# ─── CapCut Export Settings ──────────────────────────────────────
CAPCUT_SUBTITLE_FONT = "Inter"
CAPCUT_SUBTITLE_SIZE = 40
CAPCUT_SUBTITLE_COLOR = "#FFFFFF"
CAPCUT_SUBTITLE_BG = "rgba(0,0,0,0.6)"
CAPCUT_IN_ANIMATION = "fade"  # fade, slide_up, zoom, bounce
CAPCUT_OUT_ANIMATION = "fade"

# ─── Script Rewriter ─────────────────────────────────────────────
REWRITER_STYLES = {
    "casual": (
        "Rewrite like a friend casually explaining the chapter to another friend. "
        "Natural spoken language, contractions, no theatrics. Connect the events into "
        "one continuous flow instead of listing them."
    ),
    "dramatic": (
        "Rewrite with more tension and urgency, but still sound like a person talking, "
        "not a movie trailer. Short punchy sentences, one flowing sequence."
    ),
    "epic": (
        "Rewrite with a grander, more cinematic tone — bigger stakes, weightier words — "
        "while keeping it spoken and continuous, never purple prose."
    ),
    "horror": (
        "Rewrite with a dark, ominous tone. Build dread through understatement and pacing, "
        "not exclamation marks. Keep it flowing like a story being told in a quiet room."
    ),
    "comedy": (
        "Rewrite with dry wit. Let the narrator react to absurd or ridiculous moments "
        "like a friend would ('bro really thought that would work'). Never force a joke "
        "over actual story information."
    ),
    "hype": (
        "Rewrite like an excited friend who just read the chapter and can't wait to tell "
        "you about it. High energy, but keep the story clear and continuous."
    ),
}


# ─── Path Helper Functions ───────────────────────────────────────

def get_manhwa_paths(manhwa_name: str, chapter_num: int) -> dict:
    """
    Get all paths for a manhwa chapter in the new organized structure.

    Args:
        manhwa_name: Name of the manhwa (e.g., "Sword-Devouring-Swordmaster")
        chapter_num: Chapter number (e.g., 1, 2, 3...)

    Returns:
        Dictionary with all paths for this chapter:
        {
            'download': 'manhwa_download/Sword-Devouring-Swordmaster/Chapter_00001/',
            'stitch': 'manhwa_stitch/Sword-Devouring-Swordmaster/Chapter_00001/',
            'detect': 'manhwa_detect/Sword-Devouring-Swordmaster/Chapter_00001/',
            'crop': 'manhwa_crop/Sword-Devouring-Swordmaster/Chapter_00001/',
            'text': 'manhwa_text/Sword-Devouring-Swordmaster/Chapter_00001/',
            'audio': 'manhwa_audio/Sword-Devouring-Swordmaster/Chapter_00001/',
            'clips': 'manhwa_clips/Sword-Devouring-Swordmaster/Chapter_00001/',
            'state': 'manhwa_download/Sword-Devouring-Swordmaster/Chapter_00001/state.json'
        }
    """
    chapter_folder = f"Chapter_{chapter_num:05d}"  # 5 digits for 1000+ chapter support

    paths = {
        'download': os.path.join(MANHWA_DOWNLOAD_DIR, manhwa_name, chapter_folder),
        'stitch': os.path.join(MANHWA_STITCH_DIR, manhwa_name, chapter_folder),
        'detect': os.path.join(MANHWA_DETECT_DIR, manhwa_name, chapter_folder),
        'crop': os.path.join(MANHWA_CROP_DIR, manhwa_name, chapter_folder),
        'text': os.path.join(MANHWA_TEXT_DIR, manhwa_name, chapter_folder),
        'audio': os.path.join(MANHWA_AUDIO_DIR, manhwa_name, chapter_folder),
        'clips': os.path.join(MANHWA_CLIPS_DIR, manhwa_name, chapter_folder),
    }

    # Create all directories
    for path in paths.values():
        os.makedirs(path, exist_ok=True)

    # Add state file path (stored in download folder)
    paths['state'] = os.path.join(paths['download'], 'state.json')

    return paths


def get_batch_project_name(manhwa_name: str, start_chapter: int, end_chapter: int) -> str:
    """
    Generate a project name for batch processing.

    Examples:
        get_batch_project_name("Sword-Devouring-Swordmaster", 1, 1)
        → "Sword-Devouring-Swordmaster__Chapter_00001"

        get_batch_project_name("Sword-Devouring-Swordmaster", 1, 5)
        → "Sword-Devouring-Swordmaster__Chapters_00001-00005"

        get_batch_project_name("One Piece", 1, 1500)
        → "One-Piece__Chapters_00001-01500"
    """
    if start_chapter == end_chapter:
        return f"{manhwa_name}__Chapter_{start_chapter:05d}"
    else:
        return f"{manhwa_name}__Chapters_{start_chapter:05d}-{end_chapter:05d}"


def sanitize_manhwa_name(name: str) -> str:
    """
    Sanitize manhwa name for use in folder paths.

    Examples:
        "Sword-Devouring Swordmaster" → "Sword-Devouring-Swordmaster"
        "Urban: System" → "Urban-System"
        "The 100% Hero!" → "The-100-Hero"
    """
    import re
    # Replace spaces and special chars with hyphens
    sanitized = re.sub(r'[^\w\s-]', '', name)
    sanitized = re.sub(r'[-\s]+', '-', sanitized)
    return sanitized.strip('-')


# ─── Chapter Paths Helper (legacy - kept for backward compatibility) ───

def chapter_paths(series: str, chapter: str) -> dict:
    """
    Legacy function - redirects to new organized structure.

    Folder structure matches the user's plan:
      manhwa_download/<series>/<chapter>/001.img, 002.img ...
      manhwa_crop/<series>/<chapter>/panel_001.png ...
      manhwa_text/<series>/<chapter>/extracted_text.json
      manhwa_audio/<series>/<chapter>/panel_001.mp3 ...
      manhwa_clips/<series>/<chapter>/scene_001.mp4 ...
    """
    # Parse chapter number from string (e.g., "Chapter_001" -> 1)
    import re
    match = re.search(r'(\d+)', chapter)
    chapter_num = int(match.group(1)) if match else 1

    return get_manhwa_paths(series, chapter_num)
