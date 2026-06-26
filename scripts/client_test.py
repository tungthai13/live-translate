import json, time, sys
import numpy as np
from websockets.sync.client import connect

uri = "ws://localhost:9090"
opts = {
    "uid": "selftest",
    "language": "zh",
    "task": "translate",
    "model": "tiny",
    "use_vad": True,
    "audio_format": "float32",
}
print("connecting...", flush=True)
with connect(uri, open_timeout=20, max_size=None) as ws:
    ws.send(json.dumps(opts))
    print("sent options, waiting for SERVER_READY...", flush=True)
    # read until SERVER_READY (model compiles on GPU here)
    t0 = time.time()
    while True:
        msg = ws.recv(timeout=180)
        d = json.loads(msg)
        print("MSG:", d.get("message") or d, flush=True)
        if d.get("message") == "SERVER_READY":
            print(f"READY after {time.time()-t0:.1f}s, backend={d.get('backend')}", flush=True)
            break
    # stream 4s of silence as float32 frames
    audio = np.zeros(16000 * 4, dtype=np.float32)
    ws.send(audio.tobytes())
    print("sent 4s audio; reading any transcription for 8s...", flush=True)
    end = time.time() + 8
    while time.time() < end:
        try:
            msg = ws.recv(timeout=2)
            print("RECV:", json.loads(msg), flush=True)
        except Exception:
            pass
print("done", flush=True)
