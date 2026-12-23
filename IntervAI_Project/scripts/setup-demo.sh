#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "Preparing IntervAI on-demand demo (Python 3.12 and Node 22 recommended)..."
if ! command -v ffmpeg >/dev/null || ! command -v tesseract >/dev/null; then
  echo "For audio conversion and OCR, install ffmpeg and tesseract-ocr (Ubuntu/Debian: sudo apt-get install -y ffmpeg tesseract-ocr)."
  if [[ "${CODESPACES:-false}" == "true" ]]; then
    sudo apt-get update && sudo apt-get install -y ffmpeg tesseract-ocr
  fi
fi
python3 -m venv .venv
.venv/bin/python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.12.0
.venv/bin/python -m pip install -r backend/requirements.txt
# Pre-cache optional NLP resources. A network failure will not block the demo;
# the application has reference-keyword and local grammar fallbacks.
timeout 90 .venv/bin/python -m nltk.downloader stopwords || echo "Stopwords download unavailable; using fallback."
HF_HUB_DISABLE_XET=1 timeout 180 .venv/bin/python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')" || echo "MiniLM download unavailable; semantic scoring may be skipped."
(
  cd frontend
  npm ci --no-audit --no-fund
  VITE_API_BASE_URL="" VITE_RECRUITER_DEMO=true npm run build
)
echo "Setup complete. Run: bash scripts/start-demo.sh"
