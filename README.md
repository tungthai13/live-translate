# live-translate

Local, **GPU-accelerated, fully offline** live subtitles for Chinese audio in the
browser. It listens to a browser tab's audio, runs Whisper on an Intel Arc GPU
via OpenVINO, and shows **English** subtitles in real time (~1s) — no API key,
no cloud, no subscription.

Built on [collabora/WhisperLive](https://github.com/collabora/WhisperLive)
(MIT, vendored here under its own LICENSE) with a custom OpenVINO/Intel-GPU
build and a few patches. See **README.upstream.md** for the original project docs.

## How it works

```
Chrome tab audio ──> "Audio Transcription" extension ──ws://localhost:9090──> live-translate server
                                                                              (Whisper on Intel Arc GPU, OpenVINO)
                                                                                       │
                                                          English subtitles  <─────────┘
```

- **Server**: a Docker container (`whisperlive-openvino`) built from Intel's
  `openvino/ubuntu24_runtime` image, running WhisperLive's OpenVINO backend on
  the integrated **Intel Arc GPU** (`--device /dev/dri`). Faster than real time,
  so latency stays steady (~1s) instead of growing like the CPU backend did.
- **Client**: the Chrome extension *"Audio Transcription & Live Interpreter"*
  (Chrome Web Store), pointed at `ws://localhost:9090`.

## Requirements

- Linux with an Intel GPU exposed at `/dev/dri` (developed on an Intel Core
  Ultra 9 285H / Arrow Lake-P iGPU, Ubuntu 24.04).
- Docker.
- No NVIDIA GPU or host Intel compute-runtime needed — the GPU driver ships
  inside the OpenVINO image; the host only provides the kernel `/dev/dri` device.

## Install

```bash
./install.sh          # builds the image, installs the `live-translate` command to ~/bin
```

## Use

```bash
live-translate start          # start the server (does NOT auto-start on reboot)
live-translate status         # check it
live-translate stop           # stop it
live-translate logs           # follow logs
live-translate prewarm small  # pre-compile a model so the first Start is instant
```

Then in Chrome, install **"Audio Transcription & Live Interpreter"** and set:

| Setting              | Value                         |
| -------------------- | ----------------------------- |
| Server / Host : Port | `localhost` : `9090`          |
| Audio Language       | Chinese                       |
| Whisper Task         | Translate (to English)        |
| Model                | `medium` (or `small`/`base`)  |
| Voice Activity Det.  | On                            |
| Text Formatting      | Raw Segments                  |
| AI Translation       | **Off** (keeps it fully local)|

Click **Start** on a tab playing Chinese audio. English subtitles appear in ~1s.

> Auto-start is **disabled** — the container runs with `--restart no`, so it only
> runs when you `live-translate start`.

## Latency / accuracy notes

- Latency floor is ~1s (you must wait for a full clause before translating);
  more GPU does not beat it — it only enables larger, more accurate models.
- Lower latency: uncheck the extension's "Hide Live Text" (shows words as
  spoken), or use a smaller model (`base`).
- Higher accuracy: bigger model (`medium` → an NVIDIA eGPU could run `large-v3`).
- First time you use a given model size it compiles on the GPU (~30–150s once),
  then it's cached in `ovcache/` and every Start is instant. `prewarm` does this
  ahead of time.

## Our changes to WhisperLive

`whisper_live/transcriber/transcriber_openvino.py`:
1. Map short model names (e.g. `small`) to the OpenVINO HF repos
   (`OpenVINO/whisper-small-fp16-ov`) so the extension's model field works
   instead of silently falling back to CPU.
2. Set OpenVINO `CACHE_DIR` so the GPU-compiled model is cached — reconnects
   take <2s instead of recompiling every time.

`Dockerfile.openvino`:
- Builds on `openvino/ubuntu24_runtime`, installs only the deps the OpenVINO
  backend needs (CPU-only torch; skips transformers/optimum), and runs with
  `--max_connection_time 31536000` so the browser isn't disconnected every 5 min.

## Layout

```
Dockerfile.openvino   server image (OpenVINO + Intel GPU)
bin/live-translate    management command
scripts/              prewarm.py, client_test.py (also baked into the image)
whisper_live/ ...      vendored, patched WhisperLive source
ovcache/              model + GPU compile cache (gitignored, ~GB)
```
