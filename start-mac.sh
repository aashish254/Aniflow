#!/usr/bin/env bash
# Start AniFlow on this Mac (Vietnamese + VieNeu + optional humor narration).
set -euo pipefail
cd "$(dirname "$0")"

if [[ ! -d venv ]]; then
  echo "Missing venv — create with: python3.11 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
  exit 1
fi

# shellcheck disable=SC1091
source venv/bin/activate

export ANIFLOW_LOCALE="${ANIFLOW_LOCALE:-vi}"
export TTS_ENGINE="${TTS_ENGINE:-vieneu}"
export VIENEU_VOICE="${VIENEU_VOICE:-Thiện Minh}"
export TTS_VOICE="${TTS_VOICE:-$VIENEU_VOICE}"
export NARRATION_STYLE="${NARRATION_STYLE:-humor}"
export VIENEU_PRECISION="${VIENEU_PRECISION:-fp32}"

# Prefer an installed local writer if the heavy defaults aren't pulled yet
export TEXT_WRITER_MODEL="${TEXT_WRITER_MODEL:-qwen-uncensored:latest}"
export WRITER_MODEL="${WRITER_MODEL:-qwen-uncensored:latest}"
export VISION_MODEL="${VISION_MODEL:-qwen2.5vl:3b}"

echo "AniFlow → http://localhost:8080  (locale=$ANIFLOW_LOCALE engine=$TTS_ENGINE style=$NARRATION_STYLE)"
exec python app.py
