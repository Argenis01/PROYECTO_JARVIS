import json
import re
import subprocess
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

        payload = json.dumps({
            "text": text,
            "profile": profile
        })

        subprocess.run(
            [str(self.python), str(self.worker)],
            input=payload,
            encoding="utf-8",
            cwd=str(self.root),
            check=True,
            timeout=600
        )
