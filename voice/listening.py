import av
import time

from pathlib import Path

import numpy as np
import sounddevice as sd

from faster_whisper import WhisperModel
from faster_whisper.vad import (
    VadOptions,
    get_speech_timestamps
)


ROOT = Path(__file__).resolve().parent.parent

MODEL = ROOT / "data" / "models" / "faster-whisper-small"


class SpeechInput:

    def __init__(self):

        if not (MODEL / "model.bin").is_file():
            raise FileNotFoundError(MODEL)

        print("[ESCUCHA] Cargando modelo...", flush=True)

        start = time.perf_counter()

        self.model = WhisperModel(
            str(MODEL),
            device="cpu",
            compute_type="int8",
            cpu_threads=4,
            local_files_only=True
        )

        print(
            "[ESCUCHA] Modelo preparado:",
            round(time.perf_counter() - start, 2),
            "s"
        )

    def listen(self, seconds=8, automatic=False):

        hostapis = sd.query_hostapis()

        device = next(
            (
                item for item in sd.query_devices()
                if item["max_input_channels"] >= 1
                and "wasapi" in hostapis[
                    item["hostapi"]
                ]["name"].lower()
                and "realtek" in item["name"].lower()
                and "microphone array" in item["name"].lower()
            ),
            None
        )

        if device is None:
            raise RuntimeError(
                "Microfono Realtek WASAPI no encontrado"
            )

        device_id = device["index"]

        print("[AUDIO] Interfaz: Windows WASAPI")
        print("[AUDIO] Dispositivo:", device_id)

        sr = int(device["default_samplerate"])

        print("[MICROFONO]", device["name"])
        if automatic:

            from voice.capture import record_until_silence

            audio = record_until_silence(
                device_id,
                sr
            )

        else:

            print(
                "[ESCUCHA] Habla ahora...",
                flush=True
            )

            audio = sd.rec(
                int(seconds * sr),
                samplerate=sr,
                channels=1,
                dtype="int16",
                device=device_id,
                blocking=True
            )

            status = sd.get_status()

            if status.input_overflow:
                print("[AVISO] Se perdieron muestras.")
                return ""

        amplitudes = np.abs(
            audio.astype(np.int32)
        )

        clipping = 100 * np.mean(
            amplitudes >= 32760
        )

        rms = np.sqrt(
            np.mean(
                (audio.astype(np.float32) / 32768) ** 2
            )
        )

        print("[AUDIO] RMS:", round(float(rms), 4))

        print(
            "[AUDIO] Muestras cerca de saturacion:",
            round(float(clipping), 4), "%"
        )

        print("[ESCUCHA] Grabacion finalizada.")

        peak = int(
            np.max(np.abs(audio.astype(np.int32)))
        )

        print("[MICROFONO] Pico de senal:", peak)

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

        samples = np.concatenate([
            item.to_ndarray().reshape(-1)
            for item in frames
        ])

        samples = (
            samples.astype(np.float32) / 32768.0
        )

        print("[AUDIO] Frecuencia: 16000 Hz")

        print(
            "[AUDIO] Duracion:",
            round(len(samples) / 16000, 2),
            "s"
        )

        start = time.perf_counter()

        speech_chunks = get_speech_timestamps(
            samples,
            VadOptions(
                threshold=0.5,
                min_speech_duration_ms=200
            )
        )

        speech_seconds = sum(
            item["end"] - item["start"]
            for item in speech_chunks
        ) / 16000

        print(
            "[VAD] Voz detectada:",
            round(speech_seconds, 2),
            "s"
        )

        if not speech_chunks:
            print("[ESCUCHA] No se detecto voz.")
            return ""

        segments, info = self.model.transcribe(
            samples,
            language="es",
            beam_size=5,
            temperature=0.0,
            hotwords="JARVIS, Cortana",
            vad_filter=False,
            condition_on_previous_text=False
        )

        text = " ".join(
            segment.text.strip()
            for segment in segments
        ).strip()

        print(
            "[ESCUCHA] Tiempo de reconocimiento:",
            round(time.perf_counter() - start, 2),
            "s"
        )

        return text


def main():

    speech = SpeechInput()

    input("\nPresiona ENTER cuando estes listo para hablar.")

    text = speech.listen(seconds=8)

    print("\n=== TEXTO RECONOCIDO ===")

    print(text if text else "No se detecto voz.")

    print("\nPRUEBA FINALIZADA")


if __name__ == "__main__":
    main()
