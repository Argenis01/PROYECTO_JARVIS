import atexit
import json
import os
import queue
import re
import subprocess
import threading
import time

from pathlib import Path


class SpeechOutput:

    def __init__(self):

        self.root = Path(__file__).resolve().parent.parent

        self.python = (
            self.root / "data" / "venv_tts" /
            "Scripts" / "python.exe"
        )

        self.worker = self.root / "voice" / "qwen_worker.py"

        self.enabled = True
        self.process = None
        self.messages = None

        atexit.register(self.close)

    @staticmethod
    def read_output(process, messages):

        try:

            for line in process.stdout:
                messages.put(line.rstrip())

        finally:

            messages.put(None)

    def wait_for(self, expected, timeout=600):

        deadline = time.monotonic() + timeout

        while True:

            remaining = deadline - time.monotonic()

            if remaining <= 0:
                raise TimeoutError(
                    "Tiempo de espera del motor vocal agotado"
                )

            try:

                message = self.messages.get(
                    timeout=remaining
                )

            except queue.Empty as error:

                raise TimeoutError(
                    "El motor vocal no respondio"
                ) from error

            if message is None:
                raise RuntimeError(
                    "El motor vocal termino inesperadamente"
                )

            if message == expected:
                return

            if message == "@@VOICE@@ERROR":
                raise RuntimeError(
                    "Error durante la generacion vocal"
                )

            print(message, flush=True)

    def start(self):

        if self.process is not None:

            if self.process.poll() is None:
                return

            self.close()

        env = os.environ.copy()

        env["PYTHONIOENCODING"] = "utf-8"
        env["PYTHONUNBUFFERED"] = "1"
        env["HF_HUB_OFFLINE"] = "1"
        env["TRANSFORMERS_OFFLINE"] = "1"

        start = time.perf_counter()

        self.messages = queue.Queue()

        self.process = subprocess.Popen(
            [
                str(self.python),
                "-u",
                str(self.worker)
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            errors="replace",
            cwd=str(self.root),
            env=env,
            bufsize=1
        )

        reader = threading.Thread(
            target=self.read_output,
            args=(self.process, self.messages),
            daemon=True
        )

        reader.start()

        try:

            self.wait_for("@@VOICE@@READY", timeout=120)

        except BaseException:

            self.close()
            raise

        print(
            "[METRICA] Inicio del proceso persistente:",
            round(time.perf_counter() - start, 2),
            "s"
        )

        print("[VOZ] Motor vocal disponible")

    def speak(self, text, profile):

        if not self.enabled:
            return

        text = re.sub(
            r"```[\s\S]*?```",
            "El bloque de codigo esta en pantalla.",
            text
        )

        text = re.sub(r"[*#`_]", "", text).strip()

        if not text:
            return

        start = time.perf_counter()

        try:

            self.start()

            payload = json.dumps({
                "text": text,
                "profile": profile
            })

            self.process.stdin.write(payload + "\n")
            self.process.stdin.flush()

            self.wait_for("@@VOICE@@DONE")

        except BaseException:

            self.close()
            raise

        print(
            "[METRICA] Tiempo completo de solicitud:",
            round(time.perf_counter() - start, 2),
            "s"
        )

    def close(self):

        process = self.process

        self.process = None

        if process is None:
            return

        try:

            if process.stdin is not None:

                try:
                    process.stdin.close()
                except OSError:
                    pass

            try:

                process.wait(timeout=3)

            except subprocess.TimeoutExpired:

                process.kill()
                process.wait(timeout=5)

        finally:

            if process.stdout is not None:
                process.stdout.close()
