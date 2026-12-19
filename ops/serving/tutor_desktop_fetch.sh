#!/usr/bin/env bash
# Math-tutor model serving on the desktop RTX 5070 (owner-authorized 2026-12-18): key, image, GGUFs. Never prints the key.
ssh desktop 'bash -s' <<'EOF'
set -u
install -d -m 700 ~/.config/tutor-serving ~/models/tutor
K=~/.config/tutor-serving/api.key
[ -s "$K" ] || ( umask 077; python3 -c "import secrets;print(secrets.token_urlsafe(32))" > "$K" )
stat -c '%a %n' "$K"
echo "== image"; docker pull -q ghcr.io/ggml-org/llama.cpp:server-cuda && docker image inspect ghcr.io/ggml-org/llama.cpp:server-cuda --format '{{index .RepoDigests 0}} {{.Created}}'
cd ~/models/tutor
get() { [ -s "$2" ] || curl -fL --retry 3 -sS -o "$2.part" "https://huggingface.co/$1/resolve/main/$2" && mv "$2.part" "$2"; ls -la "$2" 2>&1 | awk '{print $5, $NF}'; }
get google/gemma-4-12B-it-qat-q4_0-gguf gemma-4-12b-it-qat-q4_0.gguf
get google/gemma-4-12B-it-qat-q4_0-gguf mmproj-gemma-4-12b-it-qat-q4_0.gguf
get PaddlePaddle/PaddleOCR-VL-1.8-GGUF PaddleOCR-VL-1.8-GGUF.gguf
get PaddlePaddle/PaddleOCR-VL-1.8-GGUF PaddleOCR-VL-1.8-GGUF-mmproj.gguf
echo "FETCH DONE"
EOF
