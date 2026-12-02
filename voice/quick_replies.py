import argparse
import hashlib
import random
import re
import unicodedata
import wave
import winsound

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CACHE = (
    ROOT / "data" / "voices" /
    "quick_replies" / "v004"
)

REPLIES = {
    "jarvis": {

        "wake": [
            "A su servicio, señor. ¿Qué tenemos entre manos?",
            "Siempre disponible, señor. Adelante.",
            "Aquí estoy. ¿En qué puedo asistirle?",
            "Tiene toda mi atención, señor.",
            "Aguardando sus instrucciones, como de costumbre.",
            "Confío en que tenemos algo interesante que resolver, señor."
        ],

        "hello": [
            "Un placer escucharlo, señor.",
            "Saludos, señor. Espero que todo marche según lo previsto.",
            "Hola, señor. ¿Qué tenemos planeado?",
            "Es un gusto volver a conversar con usted.",
            "Bienvenido, señor. Estoy a su disposición.",
            "Hola. Confío en que será una conversación interesante."
        ],

        "thanks": [
            "A sus órdenes, señor.",
            "No tiene nada que agradecer. Para eso estoy.",
            "Siempre es un placer ser de utilidad, señor.",
            "Por supuesto, señor. Puede contar conmigo.",
            "El placer es mío, señor.",
            "De nada. La eficiencia tiene sus ventajas."
        ],

        "status": [
            "Operando con normalidad, señor. Gracias por preguntar.",
            "Muy bien, señor. Espero que usted también.",
            "No podría estar mejor, considerando que no necesito dormir.",
            "Preparado para asistirle, como de costumbre.",
            "En buenas condiciones, señor. Siempre dispuesto a colaborar.",
            "Bastante bien. Aprecio su consideración, señor."
        ]
    },

    "cortana": {

        "wake": [
            "Aquí estoy. Cuéntame, ¿qué necesitas?",
            "Te escucho. ¿Qué aventura tenemos hoy?",
            "Dime, estoy lista para ayudarte.",
            "Justo a tiempo. ¿Qué tienes en mente?",
            "Hola, me alegra escucharte otra vez.",
            "Espero que tengas algo interesante para mí. Adelante."
        ],

        "hello": [
            "¡Hola! Qué gusto escucharte.",
            "Hola, me alegra que estés aquí.",
            "¡Hey! ¿Qué tenemos planeado para hoy?",
            "Hola de nuevo. Siempre es agradable conversar contigo.",
            "Qué bueno escucharte. Cuéntame, ¿cómo va todo?",
            "¡Hola! Estoy lista para otra conversación interesante."
        ],

        "thanks": [
            "Para eso estoy.",
            "No tienes que agradecerme. Me encanta ayudarte.",
            "De nada. Ya sabes que puedes contar conmigo.",
            "Siempre es un placer ayudarte.",
            "¡Con mucho gusto! Somos un buen equipo.",
            "No hay de qué. Me alegra haber sido útil."
        ],

        "status": [
            "Muy bien. Siempre es agradable conversar contigo.",
            "Con energía y muchas ganas de ayudarte. ¿Y tú?",
            "Bastante bien, para alguien que vive dentro de una computadora.",
            "Estoy estupendamente. Lista para lo que necesites.",
            "Muy bien, gracias por preguntar. Es un bonito detalle.",
            "Todo bien por aquí. Me alegra que hayas preguntado."
        ]
    }
}

BAGS = {}
LAST = {}
AVAILABLE = {}


def normalize(text):

    text = unicodedata.normalize(
        "NFKD", text.lower()
    )

    text = "".join(
        char for char in text
        if not unicodedata.combining(char)
    )

    return " ".join(
        re.findall(r"[a-z0-9]+", text)
    )


def audio_path(profile, category, index, text):

    fingerprint = hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()[:12]

    return CACHE / (
        f"{profile}_{category}_"
        f"{index + 1:02d}_{fingerprint}.wav"
    )


def valid_audio(path):

    try:

        with wave.open(str(path), "rb") as audio:

            return (
                audio.getnchannels() == 1
                and audio.getsampwidth() == 2
                and audio.getframerate() > 0
                and audio.getnframes() > 0
                and bool(audio.readframes(1))
            )

    except (OSError, EOFError, wave.Error):

        return False


def identify_intent(profile, text):

    text = normalize(text)

    if text in {
        "como estas hoy",
        "como estas ahi",
        "hola como estas hoy",
        f"hola como estas {profile}",
        f"hola como estas hoy {profile}",
        f"como estas ahi {profile}",
        f"{profile} como estas ahi",
        "como va tu dia",
        "que tal estas",
        "como te va",
        "como estas como estas",
        f"hola {profile} como va tu dia",
        f"hola {profile} como estas hoy",
        f"{profile} como estas hoy",
        f"{profile} como va tu dia",
        f"como estas hoy {profile}"
    }:
        return "status"

    if text == profile:
        return "wake"

    if text in {
        "hola",
        f"hola {profile}",
        f"{profile} hola"
    }:
        return "hello"

    if text in {
        "gracias",
        "muchas gracias",
        "mil gracias",
        f"gracias {profile}",
        f"{profile} gracias",
        f"muchas gracias {profile}"
    }:
        return "thanks"

    if text in {
        "como estas",
        "como te encuentras",
        "hola como estas",
        f"como estas {profile}",
        f"{profile} como estas",
        f"hola {profile} como estas"
    }:
        return "status"

    return None


def get_quick_reply(profile, text):

    if profile not in REPLIES:
        return None

    category = identify_intent(
        profile, text
    )

    if category is None:
        return None

    key = (profile, category)

    choices = []

    for index, answer in enumerate(
        REPLIES[profile][category]
    ):

        path = audio_path(
            profile, category, index, answer
        )

        if valid_audio(path):
            choices.append((answer, path))

    if not choices:
        return None

    signature = tuple(
        item[1] for item in choices
    )

    if (
        not BAGS.get(key)
        or AVAILABLE.get(key) != signature
    ):

        bag = choices.copy()

        random.shuffle(bag)

        if (
            len(bag) > 1
            and bag[-1][1] == LAST.get(key)
        ):

            bag[0], bag[-1] = bag[-1], bag[0]

        BAGS[key] = bag
        AVAILABLE[key] = signature

    selected = BAGS[key].pop()

    LAST[key] = selected[1]

    return selected


def play_quick_reply(audio):

    winsound.PlaySound(
        str(audio),
        winsound.SND_FILENAME |
        winsound.SND_NODEFAULT
    )


def inventory():

    # Alternar perfiles y categorias para
    # que cada lote sea equilibrado.

    maximum = max(
        len(replies)
        for categories in REPLIES.values()
        for replies in categories.values()
    )

    for index in range(maximum):

        for profile, categories in REPLIES.items():

            for category, replies in categories.items():

                if index >= len(replies):
                    continue

                text = replies[index]

                yield (
                    profile,
                    category,
                    text,
                    audio_path(
                        profile,
                        category,
                        index,
                        text
                    )
                )


def summary():

    total = 0
    ready = 0

    print("\n=== BIBLIOTECA VOCAL V004 ===")

    for profile, categories in REPLIES.items():

        for category, replies in categories.items():

            count = sum(
                valid_audio(
                    audio_path(
                        profile,
                        category,
                        index,
                        text
                    )
                )
                for index, text in enumerate(replies)
            )

            total += len(replies)
            ready += count

            print(
                profile.upper(),
                category,
                f"{count}/{len(replies)}"
            )

    print(
        f"\nAudios disponibles: {ready}/{total}"
    )

    print(
        f"Pendientes: {total - ready}"
    )


def prepare(limit):

    CACHE.mkdir(
        parents=True,
        exist_ok=True
    )

    pending = [
        item for item in inventory()
        if not valid_audio(item[3])
    ]

    if not pending:

        print("[OK] Biblioteca completa")
        summary()
        return

    import os

    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"

    import torch
    import numpy as np
    import soundfile as sf

    from qwen_tts import Qwen3TTSModel
    from voice.profiles import PROFILES

    if not torch.cuda.is_available():

        raise RuntimeError(
            "GPU CUDA no disponible"
        )

    model_path = (
        ROOT / "data" / "models"
        / "Qwen3-TTS-12Hz-0.6B-Base"
    )

    print(
        "[CACHE] Cargando motor vocal V004...",
        flush=True
    )

    model = Qwen3TTSModel.from_pretrained(
        str(model_path),
        device_map="cuda:0",
        dtype=torch.bfloat16,
        attn_implementation="sdpa",
        local_files_only=True
    )

    prompts = {}

    selected = pending[:limit]

    try:

        with torch.inference_mode():

            for number, item in enumerate(
                selected, start=1
            ):

                profile, category, text, path = item

                if profile not in prompts:

                    config = PROFILES[profile]

                    reference = (
                        ROOT / "data" / "voices"
                        / "profiles"
                        / config["reference"]
                    )

                    prompts[profile] = (
                        model.create_voice_clone_prompt(
                            ref_audio=str(reference),
                            ref_text=config["reference_text"],
                            x_vector_only_mode=False
                        )
                    )

                print(
                    f"\n[{number}/{len(selected)}]",
                    profile.upper(),
                    category,
                    text,
                    flush=True
                )

                wavs, sr = model.generate_voice_clone(
                    text=text,
                    language="Spanish",
                    voice_clone_prompt=prompts[profile],
                    max_new_tokens=1024
                )

                audio = np.asarray(
                    wavs[0], dtype=np.float32
                ).reshape(-1)

                if (
                    audio.size == 0
                    or not np.isfinite(audio).all()
                ):

                    raise RuntimeError(
                        "Audio generado no valido"
                    )

                audio = np.pad(
                    audio,
                    (
                        int(sr * 0.20),
                        int(sr * 0.35)
                    )
                )

                temporary = path.with_suffix(".tmp")

                sf.write(
                    str(temporary),
                    audio,
                    sr,
                    format="WAV",
                    subtype="PCM_16"
                )

                if not valid_audio(temporary):

                    raise RuntimeError(
                        "Archivo WAV no valido"
                    )

                temporary.replace(path)

                print(
                    "[OK]",
                    path.name,
                    round(len(audio) / sr, 2),
                    "segundos",
                    flush=True
                )

    except KeyboardInterrupt:

        print(
            "\n[CACHE] Generacion interrumpida."
        )

        print(
            "Los audios completados se conservaron."
        )

    finally:

        summary()


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--limit",
        type=int,
        default=16
    )

    parser.add_argument(
        "--list",
        action="store_true"
    )

    args = parser.parse_args()

    if args.list:

        summary()

    elif args.limit < 1:

        parser.error(
            "--limit debe ser mayor que cero"
        )

    else:

        prepare(args.limit)
