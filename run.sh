#!/bin/bash
# Starts the language model, then the web page. The first run downloads the model.
# bash run.sh        opens the page
# bash run.sh test   runs the 115 test complaints and prints the score
set -e
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
export PORT="${PORT:-8020}"
MODEL_PORT="${MODEL_PORT:-8081}"
export MODEL_URL="http://127.0.0.1:$MODEL_PORT"
MODEL=model/qwen3.5-4b-q4_K_M.gguf
SHA=00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4

if ! command -v python3 >/dev/null; then
  echo "Python 3 is missing. Install it with: brew install python"; exit 1
fi
if ! command -v llama-server >/dev/null; then
  if ! command -v brew >/dev/null; then
    echo "Homebrew is missing. Install it from https://brew.sh and run this again."; exit 1
  fi
  echo "Installing llama.cpp, the program that runs the language model..."
  brew install llama.cpp
fi

if [ ! -f "$MODEL" ]; then
  echo "Downloading the language model (2.7 GB, first time only)..."
  mkdir -p model
  REPO=https://registry-1.docker.io/v2/ai/qwen3.5
  TOKEN=$(curl -fsS "https://auth.docker.io/token?service=registry.docker.io&scope=repository:ai/qwen3.5:pull" |
    python3 -c 'import json, sys; print(json.load(sys.stdin)["token"])')
  curl -fL -C - --progress-bar -H "Authorization: Bearer $TOKEN" \
    -o "$MODEL.part" "$REPO/blobs/sha256:$SHA"
  echo "Checking the download..."
  if ! echo "$SHA  $MODEL.part" | shasum -a 256 -c - >/dev/null; then
    rm "$MODEL.part"
    echo "The download was damaged. Run this again."; exit 1
  fi
  mv "$MODEL.part" "$MODEL"
fi

echo "Starting the language model..."
llama-server -m "$MODEL" --port "$MODEL_PORT" -c 8192 -np 1 --jinja > model/server.log 2>&1 &
SERVER=$!
trap 'kill $SERVER 2>/dev/null' EXIT
until curl -fs "$MODEL_URL/health" >/dev/null 2>&1; do
  if ! kill -0 $SERVER 2>/dev/null; then
    echo "The model did not start. The last lines of model/server.log:"
    tail -5 model/server.log; exit 1
  fi
  sleep 1
done

if [ "$1" = test ]; then
  python3 evaluate.py test
else
  if command -v open >/dev/null; then (sleep 1; open "http://127.0.0.1:$PORT") & fi
  echo "Open http://127.0.0.1:$PORT  (press Control+C here to stop)"
  python3 app.py
fi
