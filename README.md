# JARVIS

A local-first personal AI assistant built with Python, designed
around privacy, natural voice interaction, persistent memory,
and a modular architecture.

**Current version:** v0.0.8  
**Status:** Active development

## Overview

JARVIS is a personal software engineering project focused on
building an intelligent assistant that runs locally rather than
depending on cloud-based AI services for its core capabilities.

The project combines local language models, speech recognition,
speech synthesis, persistent memory, and configurable assistant
personalities within a single modular system.

Its long-term goal is to evolve into a personal assistant
capable of operating across computers, mobile devices, and
dedicated hardware.

## Current capabilities

- Local conversational AI powered by Ollama and Qwen3.5.
- Persistent memory using SQLite.
- Two interchangeable assistant profiles: JARVIS and Cortana.
- Local speech recognition using Faster Whisper.
- Voice activity detection and automatic endpoint detection.
- Local speech synthesis using Qwen TTS.
- Continuous, hands-free conversation mode.
- Voice-based command routing.
- Cached speech responses to reduce response latency.
- Selective conversation context.
- Adaptive reasoning with automatic, fast, and deep modes.
- Reusable speech worker for resource management.
- Configurable language model and assistant settings.

## Architecture

```mermaid
flowchart TD
    A[User] --> B[Text Input]
    A --> C[Speech Recognition]
    C --> D[Voice Activity Detection]
    B --> E[Core Assistant]
    D --> E
    E --> F[Context and Reasoning]
    F <--> G[Local LLM - Ollama]
    F <--> H[Persistent Memory - SQLite]
    E --> I[Assistant Profiles]
    E --> J[Speech Synthesis]
    J --> K[Audio Output]
```

The application separates language model communication,
persistent storage, speech processing, and assistant
configuration into independent modules.

## Technology stack

| Component | Technology |
|---|---|
| Programming language | Python 3.12.10 |
| Local AI runtime | Ollama |
| Language model | Qwen3.5:4B |
| Persistent storage | SQLite |
| Speech recognition | Faster Whisper |
| Speech synthesis | Qwen TTS |
| Audio processing | NumPy, PyAV, SoundDevice |
| Machine learning runtime | PyTorch |
| Hardware acceleration | NVIDIA CUDA |
| Development platform | Windows |
| Version control | Git and GitHub |

## Project structure

```text
PROYECTO_JARVIS/
|-- config.py
|-- main.py
|-- memory/
|   |-- __init__.py
|   `-- store.py
|-- models/
|   |-- __init__.py
|   `-- ollama_client.py
|-- voice/
|   |-- __init__.py
|   |-- capture.py
|   |-- listening.py
|   |-- profiles.py
|   |-- quick_replies.py
|   |-- qwen_worker.py
|   `-- synthesis.py
|-- .gitignore
`-- README.md
```

## Assistant profiles

### JARVIS

A professional assistant profile focused on precision,
efficiency, confidence, and concise communication.

### Cortana

An alternative assistant profile focused on natural,
expressive, and approachable communication.

Both profiles share the same underlying intelligence and
persistent memory system.

## Available commands

The current command interface uses Spanish.

| Command | Description |
|---|---|
| `/jarvis` | Activate the JARVIS profile |
| `/cortana` | Activate the Cortana profile |
| `/voz` | Toggle voice output |
| `/escuchar` | Start automatic speech input |
| `/continuo` | Enable continuous conversation |
| `/escucharfija` | Record a fixed-duration voice input |
| `/razonamiento auto` | Automatic reasoning mode |
| `/razonamiento rapido` | Fast reasoning mode |
| `/razonamiento profundo` | Deep reasoning mode |
| `/recordar <text>` | Store a persistent memory |
| `/memoria` | List stored memories |
| `/olvidar <id>` | Delete a stored memory |
| `/limpiar` | Reset the conversation |
| `/estado` | Display assistant status |
| `/ayuda` | Display available commands |
| `/salir` | Exit the application |

## Getting started

The project is currently developed and tested on Windows
with Python 3.12 and a local Ollama installation.

Clone the repository:

```bash
git clone https://github.com/Argenis01/PROYECTO_JARVIS.git
cd PROYECTO_JARVIS
```

Download the language model:

```bash
ollama pull qwen3.5:4b
```

The full voice-enabled configuration requires additional
Python dependencies, local speech models, voice reference
assets, and a compatible runtime environment.

A reproducible installation guide and dependency
specification are planned for a future release.

## Privacy and local processing

Privacy is a core design objective.

- Language model inference runs through a local Ollama instance.
- Persistent memories are stored in a local SQLite database.
- Speech processing is designed to run locally.
- Personal databases, audio assets, virtual environments,
  logs, and environment files are excluded from version control.

Model downloads and dependency installation may require
an internet connection.

## Development roadmap

### Phase 1 - Desktop assistant

In progress.

- Local conversational intelligence.
- Persistent memory.
- Speech input and output.
- Assistant personalities.
- Context and reasoning optimization.
- Improved reliability and response performance.

### Phase 2 - Mobile integration

Planned.

- Mobile assistant integration.
- Shared memory across devices.
- Distributed processing and device availability management.

### Phase 3 - Physical interface

Planned.

- Dedicated voice and display terminal.
- ESP32-S3 hardware integration.
- Communication with the assistant's main processing device.

### Phase 4 - Sensors and environmental interaction

Planned.

- Camera and visual input.
- Environmental sensors.
- Infrared communication.
- Hardware control and physical interaction.

## Project status

JARVIS is an independent personal research and development
project. The current release focuses on desktop functionality
and local AI interaction.

Mobile integration, autonomous hardware, environmental
sensors, and other advanced capabilities remain part of
the development roadmap.

The repository is intended to document the project's
technical evolution and software engineering approach.

## Author

Andres Argenis Castillo Sanchez

Personal project focused on artificial intelligence,
software engineering, automation, and local-first systems.

This project is independent and is not affiliated with
Microsoft, Marvel, or their respective products.