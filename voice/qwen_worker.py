import gc
import traceback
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
import numpy as np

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


def speak(request):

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

    torch.cuda.synchronize()
    print("[METRICA] Carga modelo:",
          round(time.perf_counter() - start, 2), "s")

    prompt_start = time.perf_counter()

    with torch.inference_mode():

        prompt = model.create_voice_clone_prompt(
            ref_audio=str(reference),
            ref_text=profile["reference_text"],
            x_vector_only_mode=False
        )

        torch.cuda.synchronize()
        print("[METRICA] Preparacion de voz:",
              round(time.perf_counter() - prompt_start, 2), "s")

        chunks = textwrap.wrap(
            text,
            width=220,
            break_long_words=False,
            break_on_hyphens=False
        )

        # Priorizar el inicio de la respuesta hablada.
        if len(text) > 120:

            import re

            first_end = next(
                (
                    match.end()
                    for match in re.finditer(
                        r"[.!?](?=\s|$)", text
                    )
                    if 20 <= match.end() <= 100
                ),
                None
            )

            if first_end is None:
                first_end = text.rfind(" ", 0, 91)

            if first_end > 0:

                first = text[:first_end].strip()
                remaining = text[first_end:].strip()

                if remaining:

                    chunks = [first] + textwrap.wrap(
                        remaining,
                        width=220,
                        break_long_words=False,
                        break_on_hyphens=False
                    )

        print("[METRICA] Fragmentos:", len(chunks))

        for index, chunk in enumerate(chunks, start=1):

            generation_start = time.perf_counter()

            wavs, sr = model.generate_voice_clone(
                text=chunk,
                language="Spanish",
                voice_clone_prompt=prompt,
                max_new_tokens=1024
            )

            torch.cuda.synchronize()

            print("[METRICA] Generacion fragmento", index,
                  round(time.perf_counter() - generation_start, 2), "s")

            samples = np.pad(
                wavs[0],
                (
                    int(sr * 0.20),
                    int(sr * 0.35)
                )
            )

            buffer = io.BytesIO()

            sf.write(
                buffer,
                samples,
                sr,
                format="WAV",
                subtype="PCM_16"
            )

            print("[METRICA] Duracion audio:",
                  round(len(samples) / sr, 2), "s")

            if index == 1:
                print("[METRICA] Inicio de primera reproduccion:",
                      round(time.perf_counter() - start, 2), "s")

            playback_start = time.perf_counter()

            winsound.PlaySound(
                buffer.getvalue(),
                winsound.SND_MEMORY
            )

            print("[METRICA] Reproduccion:",
                  round(time.perf_counter() - playback_start, 2), "s")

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


def release_resources():

    gc.collect()

    if torch.cuda.is_initialized():

        torch.cuda.synchronize()
        torch.cuda.empty_cache()

        print(
            "[METRICA] VRAM reservada tras liberar:",
            round(
                torch.cuda.memory_reserved() / 1024**3,
                2
            ),
            "GiB",
            flush=True
        )


def main():

    print("@@VOICE@@READY", flush=True)

    for line in sys.stdin:

        success = True

        try:

            request = json.loads(line)

            if request.get("command") == "exit":
                break

            speak(request)

        except Exception:

            success = False
            traceback.print_exc()

        finally:

            try:
                release_resources()
            except Exception:
                success = False
                traceback.print_exc()

        print(
            "@@VOICE@@DONE" if success
            else "@@VOICE@@ERROR",
            flush=True
        )


if __name__ == "__main__":
    main()
