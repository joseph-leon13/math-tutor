#!/usr/bin/env bash
# Start the two llama.cpp servers on the desktop RTX 5070, bound to the tailnet IP only, key-protected.
# Owner decision 2026-12-18: the OCR server runs on CPU (both on GPU used 11.8/12.2 GB and the OCR
# server OOMed once). The tutor keeps the GPU. TUTOR_CTX is kept only while VRAM stays < ~10.5 GB.
ssh desktop "TUTOR_CTX=${TUTOR_CTX:-16384} bash -s" <<'EOF'
set -u
IP=100.102.253.17
IMG=ghcr.io/ggml-org/llama.cpp@sha256:f332d5c5c4e4372fdd5c9fa44e8de2f8fc26a238e0ac6129c4d1080a8cfeccc4
M=$HOME/models/tutor; K=$HOME/.config/tutor-serving/api.key
TUTOR_CTX=${TUTOR_CTX:-16384}   # set from the laptop: TUTOR_CTX=8192 ./tutor_desktop_up.sh
run() { name=$1; port=$2; gpu=$3; shift 3   # gpu: "gpu" or "cpu"
  docker rm -f "$name" >/dev/null 2>&1
  # The image's built-in HEALTHCHECK is hardwired to :8080; point it at this container's port.
  gpuflag=(); [ "$gpu" = gpu ] && gpuflag=(--gpus all)
  docker run -d --name "$name" --restart unless-stopped "${gpuflag[@]}" \
    --health-cmd "curl -fsS http://localhost:$port/health" --health-interval 30s --health-retries 3 \
    -p "$IP:$port:$port" -v "$M:/models:ro" -v "$K:/run/api.key:ro" \
    "$IMG" --host 0.0.0.0 --port "$port" --api-key-file /run/api.key "$@" >/dev/null && echo "started $name"; }
# Stop both first: starting the tutor while an old OCR container still holds VRAM OOMs it
# (seen 2026-12-18: Gemma restart-looped with exit 139).
docker rm -f tutor-gemma tutor-paddleocr >/dev/null 2>&1
run tutor-gemma 8080 gpu -m /models/gemma-4-12b-it-qat-q4_0.gguf --mmproj /models/mmproj-gemma-4-12b-it-qat-q4_0.gguf \
  --alias gemma-4-12b-it -c "$TUTOR_CTX" -ngl 99 --jinja
for i in $(seq 1 60); do curl -s -m2 -o /dev/null -w "%{http_code}" "http://$IP:8080/health" | grep -q 200 && break; sleep 3; done
echo "gemma health: $(curl -s -m3 http://$IP:8080/health)"
run tutor-paddleocr 8081 cpu -m /models/PaddleOCR-VL-1.8-GGUF.gguf --mmproj /models/PaddleOCR-VL-1.8-GGUF-mmproj.gguf \
  --alias paddleocr-vl-1.8 -c 8192 -ngl 0 --no-mmproj-offload
for i in $(seq 1 100); do curl -s -m2 -o /dev/null -w "%{http_code}" "http://$IP:8081/health" | grep -q 200 && break; sleep 3; done
echo "ocr health: $(curl -s -m3 http://$IP:8081/health)"
nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader
docker ps --format '{{.Names}} {{.Status}} {{.Ports}}' | grep tutor
for n in tutor-gemma tutor-paddleocr; do echo "== $n"; docker logs "$n" 2>&1 | grep -iE "error|fail|out of memory|offloaded|model loaded" | tail -4; done
EOF
