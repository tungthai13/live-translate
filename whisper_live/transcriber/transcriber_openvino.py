import librosa
import os

import openvino_genai as ov_genai
import huggingface_hub as hf_hub


# Map short model names (as sent by the browser extension, e.g. "small") to
# pre-converted OpenVINO Whisper repos. Without this, the extension's "small"
# would be treated as a HF repo id, fail to download, and silently fall back
# to the CPU backend. ".en" variants are coerced to multilingual so the
# translate task keeps working. Unknown names default to small.
_OV_WHISPER_MODELS = {
    "tiny": "OpenVINO/whisper-tiny-fp16-ov",
    "base": "OpenVINO/whisper-base-fp16-ov",
    "small": "OpenVINO/whisper-small-fp16-ov",
    "medium": "OpenVINO/whisper-medium-fp16-ov",
    "large": "OpenVINO/whisper-large-v3-fp16-ov",
    "large-v2": "OpenVINO/whisper-large-v2-fp16-ov",
    "large-v3": "OpenVINO/whisper-large-v3-fp16-ov",
}


def _normalize_model_id(model_id):
    if not model_id:
        return "OpenVINO/whisper-small-fp16-ov"
    if "/" in model_id:
        return model_id
    key = model_id.lower().replace(".en", "").strip()
    return _OV_WHISPER_MODELS.get(key, "OpenVINO/whisper-small-fp16-ov")


class WhisperOpenVINO(object):
    def __init__(self, model_id="OpenVINO/whisper-tiny-fp16-ov", device="CPU", language="en", task="transcribe"):
        model_id = _normalize_model_id(model_id)
        model_path = model_id.split('/')[-1]
        cache_dir = os.path.join(os.path.expanduser("~"), ".cache", "openvino_whisper_models")
        os.makedirs(cache_dir, exist_ok=True)
        model_path = os.path.join(cache_dir, model_path)
        if not os.path.exists(model_path):
            hf_hub.snapshot_download(model_id, local_dir=model_path)
        # Cache the compiled GPU blob so reconnecting (clicking Start again) does
        # not pay the full model-compile cost every time. First compile is slow
        # (~45-90s); subsequent ones load the cached blob in a couple seconds.
        ov_cache_dir = os.path.join(cache_dir, "ov_compiled_cache")
        os.makedirs(ov_cache_dir, exist_ok=True)
        self.model = ov_genai.WhisperPipeline(str(model_path), device=device, CACHE_DIR=ov_cache_dir)
        self.language = language
        self.task = task

    def transcribe(self, input_audio):
        outputs = self.model.generate(input_audio, return_timestamps=True, language=self.language, task=self.task)
        outputs = [seg for seg in outputs.chunks]
        return outputs
