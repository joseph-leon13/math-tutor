# Model Serving Request — Notebook Tutor

## Status — LIVE (2026-12-18)

Serving is owned by the math-tutor session. Ops scripts: `ops/serving/` (symlinked from
`~/tutor-serving-ops`): `tutor_{spark,desktop}_up.sh`, `*_fetch.sh`, `tutor_smoke.py spark|desktop`.
Keys live only in `~/.config/tutor-serving/api.key` on each host (0600) and in `backend/.env`.

| Host | Role | Container | Served id | Measured |
|---|---|---|---|---|
| Spark (vLLM nvcr 26.11) | tutor | `tutor-qwen` :8000 | `qwen3.6-35b-a3b` | 42 tok/s, healthy ~70 s after start |
| Spark | ocr | `tutor-paddleocr` :8001 (`--trust-remote-code`) | `paddleocr-vl-1.8` | 0.15–0.3 s per formula |
| Desktop (llama.cpp, digest-pinned) | tutor | `tutor-gemma` :8080, GPU, `-c 16384` | `gemma-4-12b-it` | 71–76 tok/s |
| Desktop | ocr | `tutor-paddleocr` :8081, **CPU** (`-ngl 0`, no `--gpus`) | `paddleocr-vl-1.8` | 0.4–1.0 s warm (GPU was 0.06–0.1 s) |

Desktop VRAM with both loaded: **9.8 / 12.2 GB** (owner decision 2026-12-18: OCR on CPU; both on GPU
was 11.8 GB and OOMed). The tutor context went back to 16384 because VRAM stays under 10.5 GB.
Not chosen: desktop tutor-only, a smaller desktop tutor, desktop started only when the Spark is down.
Spark memory: 76 / 121 GB used.

**Findings that the app must handle (Phase 3/4):**
- Both tutor models **reason by default** and can spend the whole `max_tokens` budget thinking
  (empty `content`). Tutor calls must send `"chat_template_kwargs": {"enable_thinking": false}`.
- OCR output is wrapped in `\[ … \]` and adds redundant `{…}` groups → an OCR-output normalizer is
  needed before the strict reader.
- OCR **drops or mangles primes** (`f'(x)` → `f(x)` at temperature 0, `\dot{f}` / `\acute{f}` at
  default sampling). Run OCR at temperature 0; the "Ink read as" confirm step is load-bearing,
  because the verifier treats a label as a claim (`f(x) = 2x…` for a derivative is `incorrect`).
- The desktop OCR container needed an explicit `--health-cmd` (the image's built-in check is
  hardwired to :8080) — fixed in `tutor_desktop_up.sh`.

---

For: the laptop coordinator (Claude on chimera), who is setting up both inference hosts.
From: the math-tutor session. Date: 2026-12-18.

**Goal:** two OpenAI-compatible inference hosts on the tailnet, each serving a **tutor** model (text +
vision, Socratic messages) and an **OCR** model (handwritten math image → LaTeX), so the Notebook
Tutor backend can fail over Spark → Desktop per role.

**In plain terms:** four model servers — two on the Spark, two on the desktop — each a separate
process on its own port, reachable directly over Tailscale with an API key. The repo ids below were
checked against the Hugging Face API on 2026-12-18 (all public, Apache-2.0, not gated).

## 1. What the backend expects

- **Protocol:** OpenAI-compatible HTTP. Base URL **includes `/v1`**. Health probe is
  `GET {base_url}/models`; the role is "up" only if the expected **served model id** appears in
  `data[].id`. Requests use `POST {base_url}/chat/completions` with image parts as
  `{"type":"image_url","image_url":{"url":"data:image/png;base64,..."}}`.
- **One process per model**, so one base URL per role per host (the backend is being updated to
  take per-role URLs — env vars in §4).
- **Auth:** `Authorization: Bearer <key>`; one key per host, shared by both endpoints on that host.
- **Served model ids must match exactly** (set with `--served-model-name` / `--alias`).

## 2. Spark (NVIDIA GB10, 128 GB unified) — vLLM

| Role | HF repo | Quantization | Served id | Port | Context (`--max-model-len`) | Notes |
|---|---|---|---|---|---|---|
| tutor | `RedHatAI/Qwen3.6-35B-A3B-NVFP4` | NVFP4 (compressed-tensors) | `qwen3.6-35b-a3b` | **8000** | 65536 | MoE, ~3B active; keeps the vision tower (arch `Qwen3_5MoeForConditionalGeneration`). Native max is 262144; 64k is enough (long paper excerpts later) and saves memory. |
| ocr | `PaddlePaddle/PaddleOCR-VL-1.8` | BF16 (full, ~0.9B) | `paddleocr-vl-1.8` | **8001** | 8192 | Formula/handwriting OCR. Native max 131072. |

Do **not** use `nvidia/Qwen3.6-35B-A3B-NVFP4`: Hugging Face tags it text-generation (no vision).

Suggested launch (adjust `--gpu-memory-utilization` to what is free; both processes share the 128 GB
unified pool, and something already listens on 127.0.0.1:11000 — check its usage first):

```bash
vllm serve RedHatAI/Qwen3.6-35B-A3B-NVFP4 \
  --served-model-name qwen3.6-35b-a3b \
  --host <spark-tailscale-ip> --port 8000 --api-key "$TUTOR_SPARK_KEY" \
  --max-model-len 65536 --gpu-memory-utilization 0.45 \
  --limit-mm-per-prompt '{"image": 2}' --reasoning-parser qwen3

vllm serve PaddlePaddle/PaddleOCR-VL-1.8 \
  --served-model-name paddleocr-vl-1.8 \
  --host <spark-tailscale-ip> --port 8001 --api-key "$TUTOR_SPARK_KEY" \
  --max-model-len 8192 --gpu-memory-utilization 0.10
```

If the installed vLLM build lacks native PaddleOCR-VL support, it may need `--trust-remote-code` —
verify with the smoke test in §5 rather than assuming.

## 3. Desktop (RTX 5070, 12 GB VRAM) — llama.cpp `llama-server`

| Role | HF repo / files | Quantization | Served id (`--alias`) | Port | Context (`-c`) | Notes |
|---|---|---|---|---|---|---|
| tutor | `google/gemma-4-12B-it-qat-q4_0-gguf`: `gemma-4-12b-it-qat-q4_0.gguf` + `mmproj-gemma-4-12b-it-qat-q4_0.gguf` | Q4_0 **QAT** (Google's quantization-aware build) | `gemma-4-12b-it` | **8080** | 16384 | Vision via the mmproj. Chosen over the handoff's Q4_K_M: same size class, QAT holds quality better at 4-bit. Native max is 262144. |
| ocr | `PaddlePaddle/PaddleOCR-VL-1.8-GGUF`: `PaddleOCR-VL-1.8-GGUF.gguf` + `PaddleOCR-VL-1.8-GGUF-mmproj.gguf` | as published | `paddleocr-vl-1.8` | **8081** | 8192 | Same OCR model as the Spark, so OCR output style is identical across failover. |

```bash
llama-server -m gemma-4-12b-it-qat-q4_0.gguf --mmproj mmproj-gemma-4-12b-it-qat-q4_0.gguf \
  --alias gemma-4-12b-it --host <desktop-tailscale-ip> --port 8080 --api-key "$TUTOR_DESKTOP_KEY" \
  -c 16384 -ngl 99 --jinja

llama-server -m PaddleOCR-VL-1.8-GGUF.gguf --mmproj PaddleOCR-VL-1.8-GGUF-mmproj.gguf \
  --alias paddleocr-vl-1.8 --host <desktop-tailscale-ip> --port 8081 --api-key "$TUTOR_DESKTOP_KEY" \
  -c 8192 -ngl 99
```

**VRAM budget (estimate, verify with `nvidia-smi`):** Gemma ~7 GB weights + ~1 GB mmproj + KV for
16k, plus ~1.5–2 GB for the OCR model — tight on 12 GB. If it does not fit, in this order: drop the
tutor context to 8192, then run the OCR server with `-ngl 0` (CPU; it is small).

## 4. How the laptop reaches them

**Direct over the tailnet, not SSH tunnels.** Tunnels add a fragile hop that dies with the SSH
session and hides which host is actually down from the router's health checks; the app's design
already requires "LAN or Tailscale only, no public ports".

- Bind each server to the host's **Tailscale IP** (not `0.0.0.0`), so nothing listens on other
  interfaces. Require the API key on every server.
- Optionally restrict with a Tailscale ACL to the laptop → ports 8000, 8001 (spark) and 8080, 8081
  (archlinux).
- Run each server as a systemd service so it survives reboots.

Laptop config, in `~/dev/math-tutor/backend/.env` (git-ignored; never commit the keys):

```dotenv
TUTOR_SPARK_TUTOR_BASE_URL=http://spark.taile769f6.ts.net:8000/v1
TUTOR_SPARK_TUTOR_MODEL=qwen3.6-35b-a3b
TUTOR_SPARK_OCR_BASE_URL=http://spark.taile769f6.ts.net:8001/v1
TUTOR_SPARK_OCR_MODEL=paddleocr-vl-1.8
TUTOR_SPARK_API_KEY=<spark key>

TUTOR_DESKTOP_TUTOR_BASE_URL=http://archlinux.taile769f6.ts.net:8080/v1
TUTOR_DESKTOP_TUTOR_MODEL=gemma-4-12b-it
TUTOR_DESKTOP_OCR_BASE_URL=http://archlinux.taile769f6.ts.net:8081/v1
TUTOR_DESKTOP_OCR_MODEL=paddleocr-vl-1.8
TUTOR_DESKTOP_API_KEY=<desktop key>
```

## 5. Smoke tests (please run from the laptop and report the output)

```bash
# each endpoint lists exactly its served id
curl -s -H "Authorization: Bearer $KEY" http://spark.taile769f6.ts.net:8000/v1/models

# tutor answers text
curl -s -H "Authorization: Bearer $KEY" -H 'Content-Type: application/json' \
  http://spark.taile769f6.ts.net:8000/v1/chat/completions \
  -d '{"model":"qwen3.6-35b-a3b","messages":[{"role":"user","content":"Reply with OK."}],"max_tokens":8}'

# OCR reads an image (any PNG of a handwritten or rendered formula, base64-encoded)
curl -s -H "Authorization: Bearer $KEY" -H 'Content-Type: application/json' \
  http://spark.taile769f6.ts.net:8001/v1/chat/completions \
  -d '{"model":"paddleocr-vl-1.8","messages":[{"role":"user","content":[
        {"type":"image_url","image_url":{"url":"data:image/png;base64,'"$(base64 -w0 formula.png)"'"}},
        {"type":"text","text":"Formula Recognition:"}]}],"max_tokens":256}'
```

Repeat for the desktop on ports 8080 and 8081. Also report: tokens/s for the tutor on each host,
first-token latency for one OCR call, and `nvidia-smi` memory on the desktop with both loaded.

## 6. Open items on the app side (not for the coordinator)

- The backend is being changed to per-role URLs (§4 env vars) before Phase 3.
- Phase 3 will build an OCR eval set from real ink crops; if PaddleOCR-VL underperforms on
  handwriting, the fallback is the tutor model's own vision (no serving change needed).
