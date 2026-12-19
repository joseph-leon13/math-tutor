#!/usr/bin/env bash
# Math-tutor model serving on the Spark (owner-authorized 2026-12-18): key + model downloads. Never prints the key.
ssh -o ConnectTimeout=8 spark 'bash -s' <<'EOF'
set -u
install -d -m 700 ~/.config/tutor-serving ~/models
K=~/.config/tutor-serving/api.key
[ -s "$K" ] || ( umask 077; python3 -c "import secrets;print(secrets.token_urlsafe(32))" > "$K" )
stat -c '%a %n' "$K"
IMG=nvcr.io/nvidia/vllm:26.11-py3
for repo in RedHatAI/Qwen3.6-35B-A3B-NVFP4 PaddlePaddle/PaddleOCR-VL-1.8; do
  d=~/models/$(basename "$repo")
  echo "== $repo -> $d"
  docker run --rm -u "$(id -u):$(id -g)" -e HOME=/tmp -v ~/models:/models "$IMG" \
    bash -lc "hf download $repo --local-dir /models/$(basename "$repo") 2>&1 | tail -2 || huggingface-cli download $repo --local-dir /models/$(basename "$repo") 2>&1 | tail -2"
  du -sh "$d"
done
echo "FETCH DONE"
EOF
