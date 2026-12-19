#!/usr/bin/env bash
# Start the two vLLM servers on the Spark, bound to its tailnet IP only, key-protected, offline weights.
ssh -o ConnectTimeout=8 spark 'bash -s' <<'EOF'
set -u
IP=100.76.95.68
IMG=nvcr.io/nvidia/vllm:26.11-py3
K=$HOME/.config/tutor-serving/api.key
run() { name=$1; port=$2; model=$3; shift 3
  docker rm -f "$name" >/dev/null 2>&1
  docker run -d --name "$name" --restart unless-stopped --gpus all --ipc=host \
    --ulimit memlock=-1 --ulimit stack=67108864 -e HF_HUB_OFFLINE=1 \
    -p "$IP:$port:$port" -v "$HOME/models/$model:/models/$model:ro" -v "$K:/run/api.key:ro" \
    "$IMG" bash -lc "exec vllm serve /models/$model --host 0.0.0.0 --port $port --api-key \"\$(cat /run/api.key)\" $*" >/dev/null && echo "started $name"; }
run tutor-qwen 8000 Qwen3.6-35B-A3B-NVFP4 --served-model-name qwen3.6-35b-a3b --max-model-len 65536 \
  --gpu-memory-utilization 0.45 --limit-mm-per-prompt "'{\"image\": 2}'" --reasoning-parser qwen3
for i in $(seq 1 120); do curl -s -m2 -o /dev/null -w "%{http_code}" "http://$IP:8000/health" | grep -q 200 && break; sleep 5; done
echo "qwen health: $(curl -s -m3 -o /dev/null -w '%{http_code}' http://$IP:8000/health)"
docker logs tutor-qwen 2>&1 | grep -iE "error|Traceback|ValueError" | tail -5
run tutor-paddleocr 8001 PaddleOCR-VL-1.8 --served-model-name paddleocr-vl-1.8 --max-model-len 8192 \
  --gpu-memory-utilization 0.10 --trust-remote-code
for i in $(seq 1 120); do curl -s -m2 -o /dev/null -w "%{http_code}" "http://$IP:8001/health" | grep -q 200 && break; sleep 5; done
echo "ocr health: $(curl -s -m3 -o /dev/null -w '%{http_code}' http://$IP:8001/health)"
docker logs tutor-paddleocr 2>&1 | grep -iE "error|Traceback|ValueError" | tail -5
free -g | sed -n 2p
docker ps --format '{{.Names}} {{.Status}} {{.Ports}}' | grep tutor
EOF
