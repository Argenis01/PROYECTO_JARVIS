import queue

import av
import numpy as np
import sounddevice as sd

from faster_whisper.vad import (
    VadOptions,
    get_speech_timestamps
)


def to_16khz(audio, sr):

    frame = av.AudioFrame.from_ndarray(
        np.ascontiguousarray(
            audio.reshape(1, -1)
        ),
        format="s16",
        layout="mono"
    )

    frame.sample_rate = sr

    resampler = av.AudioResampler(
        format="s16",
        layout="mono",
        rate=16000
    )

    frames = resampler.resample(frame)
    frames += resampler.resample(None)

    return np.concatenate([
        frame.to_ndarray().reshape(-1)
        for frame in frames
    ]).astype(np.float32) / 32768.0


def record_until_silence(
    device_id,
    sr,
    wait_seconds=8,
    silence_seconds=1.3,
    max_seconds=25
):

    messages = queue.Queue()
    blocks = []

    total = 0
    next_check = int(sr * 0.5)

    options = VadOptions(
        threshold=0.5,
        min_speech_duration_ms=200,
        min_silence_duration_ms=500,
        speech_pad_ms=0
    )

    def callback(indata, frames, timing, status):

        messages.put((
            indata.copy(),
            bool(status)
        ))

    with sd.InputStream(
        device=device_id,
        samplerate=sr,
        channels=1,
        dtype="int16",
        callback=callback
    ):

        print(
            "[ESCUCHA AUTO] Habla naturalmente...",
            flush=True
        )

        while total < int(max_seconds * sr):

            try:

                block, error = messages.get(
                    timeout=3
                )

            except queue.Empty as exc:

                raise RuntimeError(
                    "El microfono no entrego audio"
                ) from exc

            if error:
                raise RuntimeError(
                    "Captura con perdida de muestras"
                )

            blocks.append(block)
            total += len(block)

            if total < next_check:
                continue

            next_check = total + int(sr * 0.5)

            audio = np.concatenate(blocks)
            samples = to_16khz(audio, sr)

            chunks = get_speech_timestamps(
                samples,
                options
            )

            duration = len(samples) / 16000

            if not chunks:

                if duration >= wait_seconds:
                    print("[ESCUCHA AUTO] Sin voz.")
                    break

                continue

            last_end = chunks[-1]["end"] / 16000

            silence = duration - last_end

            if silence >= silence_seconds:

                print(
                    "[ESCUCHA AUTO] Fin de frase detectado",
                    flush=True
                )

                break

    if total >= int(max_seconds * sr):
        print("[ESCUCHA AUTO] Limite de grabacion alcanzado")

    if not blocks:
        raise RuntimeError("Grabacion vacia")

    print(
        "[ESCUCHA AUTO] Duracion:",
        round(total / sr, 2),
        "s"
    )

    return np.concatenate(blocks)
