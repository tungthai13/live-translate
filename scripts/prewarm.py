import json, sys, time
from websockets.sync.client import connect

model = sys.argv[1] if len(sys.argv) > 1 else "small"
opts = {"uid": "prewarm", "language": "zh", "task": "translate",
        "model": model, "use_vad": True, "audio_format": "float32"}
t0 = time.time()
with connect("ws://localhost:9090", open_timeout=20, max_size=None) as ws:
    ws.send(json.dumps(opts))
    while True:
        d = json.loads(ws.recv(timeout=300))
        if d.get("message") == "SERVER_READY":
            print(f"{model}: compiled+cached in {time.time()-t0:.1f}s")
            break
