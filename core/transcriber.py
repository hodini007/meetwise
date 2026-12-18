import whisper
import os

WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")

_model = None


def load_model():
    global _model
    if _model is None:
        print(f"Loading Whisper model: {WHISPER_MODEL} ...")
        _model = whisper.load_model(WHISPER_MODEL)
        print("Whisper model loaded.")
    return _model


def transcribe_chunk_whisper(chunk_path: str, language: str | None = None) -> str:
    model = load_model()

    options = {"task": "transcribe"}
    if language:
        options["language"] = language

    result = model.transcribe(chunk_path, **options)
    return result["text"]


def _normalize_language(language: str | None) -> str | None:
    if language is None or language.strip().lower() in {"", "auto", "auto-detect"}:
        return None
    if language.strip().lower() in {"bangla", "bengali"}:
        return "bn"
    return language.strip()


def transcribe_chunk(chunk_path: str, language: str | None = None) -> str:
    return transcribe_chunk_whisper(
        chunk_path,
        language=_normalize_language(language),
    )


def transcribe_all(chunks: list[str], language: str | None = None) -> str:
    selected_language = _normalize_language(language)
    mode = f"Whisper ({selected_language})" if selected_language else "Whisper (auto-detect)"
    print(f"Using {mode} for transcription.")

    full_transcript = ""
    for i, chunk in enumerate(chunks):
        print(f"Transcribing chunk {i + 1}/{len(chunks)}...")
        full_transcript += transcribe_chunk(chunk, language=selected_language) + " "
    print("Transcription complete.")
    return full_transcript.strip()