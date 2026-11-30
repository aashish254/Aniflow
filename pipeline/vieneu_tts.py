"""
VieNeu TTS — local on-device Vietnamese speech (ONNX/CPU by default).
Lazy singleton so first synth pays the model-load cost once per process.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
from typing import Optional

import config

VIENEU_AVAILABLE = False
_import_error: Optional[str] = None

try:
    from vieneu import Vieneu  # type: ignore

    VIENEU_AVAILABLE = True
except Exception as exc:  # pragma: no cover - optional dependency
    _import_error = str(exc)
    Vieneu = None  # type: ignore


# Built-in fallback list when SDK isn't importable yet (UI still shows names).
_FALLBACK_VOICES = [
    "Thiện Minh",
    "Minh Quân",
    "Hải Đăng",
    "Lan Anh",
    "Ngọc Hà",
]


class VieNeuTTS:
    """Thin wrapper: text → mp3 via VieNeu wav + ffmpeg."""

    def __init__(self):
        self._engine = None
        self._precision = getattr(config, "VIENEU_PRECISION", "fp32")
        self._backend = getattr(config, "VIENEU_BACKEND", "") or None

    @property
    def available(self) -> bool:
        return VIENEU_AVAILABLE

    def _ensure(self):
        if not VIENEU_AVAILABLE:
            raise RuntimeError(
                f"VieNeu not installed ({_import_error or 'import failed'}). "
                "Run: pip install vieneu"
            )
        if self._engine is None:
            kwargs = {}
            if self._precision:
                kwargs["precision"] = self._precision
            if self._backend:
                kwargs["backend"] = self._backend
            print(f"[VieNeu] Loading engine precision={self._precision!r} backend={self._backend!r}")
            self._engine = Vieneu(**kwargs) if kwargs else Vieneu()
        return self._engine

    def list_voices(self) -> list[dict]:
        voices: list[dict] = []
        names: list[str] = []
        try:
            eng = self._ensure()
            raw = eng.list_preset_voices()
            for item in raw or []:
                if isinstance(item, (list, tuple)) and item:
                    names.append(str(item[0]))
                elif isinstance(item, str):
                    names.append(item)
                elif isinstance(item, dict):
                    names.append(str(item.get("name") or item.get("label") or item.get("id")))
        except Exception as e:
            print(f"[VieNeu] list_preset_voices failed ({e}); using fallback list")
            names = list(_FALLBACK_VOICES)

        if not names:
            names = list(_FALLBACK_VOICES)

        default = getattr(config, "VIENEU_VOICE", "Thiện Minh")
        for name in names:
            voices.append({
                "name": name,
                "display_name": name,
                "gender": "",
                "locale": "vi-VN",
                "engine": "vieneu",
                "available": VIENEU_AVAILABLE,
                "default": name == default,
            })
        return voices

    def generate_speech(self, text: str, output_path: str, voice: str = None) -> dict:
        eng = self._ensure()
        voice = voice or getattr(config, "VIENEU_VOICE", None) or getattr(config, "TTS_VOICE", "Thiện Minh")
        text = (text or "").strip()
        if not text:
            raise ValueError("VieNeu: empty text")

        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        wav_path = None
        try:
            audio = eng.infer(text, voice=voice)
            fd, wav_path = tempfile.mkstemp(suffix=".wav", prefix="vieneu_")
            os.close(fd)
            eng.save(audio, wav_path)
            self._wav_to_mp3(wav_path, output_path)
        finally:
            if wav_path and os.path.exists(wav_path):
                try:
                    os.remove(wav_path)
                except OSError:
                    pass

        duration = self._duration(output_path)
        return {
            "audio_path": output_path,
            "subtitle_path": None,
            "duration": duration,
            "engine": "vieneu",
            "voice": voice,
        }

    @staticmethod
    def _wav_to_mp3(wav_path: str, mp3_path: str):
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", wav_path, "-codec:a", "libmp3lame", "-qscale:a", "2", mp3_path,
        ]
        subprocess.run(cmd, check=True)

    @staticmethod
    def _duration(path: str) -> float:
        try:
            from moviepy import AudioFileClip
            clip = AudioFileClip(path)
            d = float(clip.duration or 0)
            clip.close()
            return d if d > 0 else 2.0
        except Exception:
            try:
                return max(1.0, os.path.getsize(path) / 16000)
            except Exception:
                return 2.0


_singleton: Optional[VieNeuTTS] = None


def get_vieneu_tts() -> VieNeuTTS:
    global _singleton
    if _singleton is None:
        _singleton = VieNeuTTS()
    return _singleton
