import os
import sys
import io
import json
import time
import textwrap
import winsound
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import torch
import soundfile as sf
import librosa

from qwen_tts import Qwen3TTSModel
from profiles import PROFILES


ROOT = Path(__file__).resolve().parent.parent

MODEL = (
    ROOT / "data" / "models" /
    "Qwen3-TTS-12Hz-0.6B-Base"
)

REFERENCES = (
    ROOT / "data" / "voices" / "profiles"
)


def main():

    request = json.load(sys.stdin)

    profile = PROFILES[request["profile"]]

    text = request["text"].strip()

    if not text:
        return

    reference = REFERENCES / profile["reference"]

    if not reference.is_file():
        raise FileNotFoundError(reference)

    if not MODEL.is_dir():
        raise FileNotFoundError(MODEL)

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA no disponible")

    torch.cuda.reset_peak_memory_stats()

    start = time.perf_counter()

    print("[VOZ] Cargando motor neuronal...", flush=True)

    model = Qwen3TTSModel.from_pretrained(
        str(MODEL),
        device_map="cuda:0",
        dtype=torch.bfloat16,
        attn_implementation="sdpa",
        local_files_only=True
    )

    with torch.inference_mode():

        prompt = model.create_voice_clone_prompt(
            ref_audio=str(reference),
            ref_text=profile["reference_text"],
            x_vector_only_mode=False
        )

        chunks = textwrap.wrap(
            text,
            width=220,
            break_long_words=False,
            break_on_hyphens=False
        )

        for chunk in chunks:

            wavs, sr = model.generate_voice_clone(
                text=chunk,
                language="Spanish",
                voice_clone_prompt=prompt,
                max_new_tokens=1024
            )

            samples = wavs[0]

            _, bounds = librosa.effects.trim(
                samples,
                top_db=35
            )

            padding = int(sr * 0.12)

            begin = max(0, int(bounds[0]) - padding)
            end = min(len(samples), int(bounds[1]) + padding)

            if end > begin:
                samples = samples[begin:end]

            buffer = io.BytesIO()

            sf.write(
                buffer,
                samples,
                sr,
                format="WAV",
                subtype="PCM_16"
            )

            winsound.PlaySound(
                buffer.getvalue(),
                winsound.SND_MEMORY
            )

    print(
        "[VOZ] Tiempo total:",
        round(time.perf_counter() - start, 2),
        "s"
    )

    print(
        "[VOZ] VRAM maxima asignada por PyTorch:",
        round(
            torch.cuda.max_memory_allocated() / 1024**3,
            2
        ),
        "GiB"
    )


if __name__ == "__main__":
    main()
