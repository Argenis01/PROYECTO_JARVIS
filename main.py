from config import (
    ASSISTANT_NAME,
    MODEL_NAME,
    OLLAMA_URL,
    SYSTEM_PROMPT
)
from models.ollama_client import OllamaClient


def main():
    client = OllamaClient(
        base_url=OLLAMA_URL,
        model=MODEL_NAME
    )

    history = []

    print("=" * 55)
    print(f"  {ASSISTANT_NAME} - SISTEMA DE INTELIGENCIA ARTIFICIAL")
    print("  Version: 0.0.1")
    print(f"  Modelo: {MODEL_NAME}")
    print("  Estado: Inicializado")
    print("=" * 55)

    print(f"\n{ASSISTANT_NAME}: Sistema iniciado, señor.")
    print("Escriba /salir para finalizar.")
    print("Escriba /limpiar para reiniciar la conversación.\n")

    while True:
        try:
            user_input = input("Tu: ").strip()

            if not user_input:
                continue

            if user_input.lower() == "/salir":
                print(f"\n{ASSISTANT_NAME}: Hasta pronto, señor.")
                break

            if user_input.lower() == "/limpiar":
                history.clear()
                print(f"{ASSISTANT_NAME}: Conversación reiniciada.")
                continue

            user_message = {
                "role": "user",
                "content": user_input
            }

            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                *history[-8:],
                user_message
            ]

            answer = client.chat(messages, think=False)

            history.append(user_message)
            history.append({
                "role": "assistant",
                "content": answer
            })

            history = history[-8:]

            print(f"\n{ASSISTANT_NAME}: {answer}\n")

        except RuntimeError as error:
            print(f"\nError: {error}\n")

        except (KeyboardInterrupt, EOFError):
            print("\nSistema finalizado.")
            break


if __name__ == "__main__":
    main()
