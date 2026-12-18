# Meetwise — AI Video Meeting Assistant

Meetwise turns a meeting recording into a searchable transcript and practical notes. Provide a YouTube URL or upload an audio/video file to generate a title, summary, action items, key decisions, and open questions, then ask follow-up questions grounded in the transcript.

## Features

- Streamlit interface for YouTube URLs and uploaded media.
- Local transcription with OpenAI Whisper, including automatic language detection and explicit language selection.
- Meeting title, summary, action items, decisions, and open questions generated with OpenRouter.
- Transcript Q&A using local Chroma storage and semantic search.
- Downloadable meeting notes and transcript.

## Architecture

```mermaid
flowchart TD
    A["Streamlit app"] --> B{"Recording source"}
    B -->|YouTube URL| C["yt-dlp downloads audio"]
    B -->|Uploaded file| D["Temporary upload"]
    C --> E["Convert to mono 16 kHz WAV"]
    D --> E
    E --> F["Split into 10-minute chunks"]
    F --> G{"Selected Whisper language"}
    G -->|Auto-detect| H["Whisper detects language"]
    G -->|Selected language| I["Whisper transcribes in selected language"]
    H --> J["Combine transcript"]
    I --> J
    J --> K["OpenRouter creates title and meeting notes"]
    J --> L["Hugging Face embeddings"]
    L --> M["Persistent Chroma vector store"]
    K --> N["Streamlit results and downloads"]
    M --> O["Retrieve relevant passages for Q&A"]
    O --> P["OpenRouter answers using transcript context"]
    P --> N
```

## Requirements

- Python 3.10 or newer.
- FFmpeg installed and available on `PATH`. The `ffmpeg-python` package does not install the FFmpeg executable.
- Node.js installed and available on `PATH` for yt-dlp's YouTube JavaScript challenge support.
- An OpenRouter API key.

Whisper and the `all-MiniLM-L6-v2` sentence-transformer embedding model are downloaded the first time they are used.

## Installation

From the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Windows, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

Install FFmpeg and Node.js using your operating system's package manager or installer, then verify both commands work in the terminal you will use to run the app:

```bash
ffmpeg -version
node --version
```

## Configuration

Create a `.env` file in the project directory:

```dotenv
OPENROUTER_API_KEY=your_openrouter_api_key
WHISPER_MODEL=small
```

`OPENROUTER_API_KEY` is required for generating notes and answering questions. `WHISPER_MODEL` is optional and defaults to `small`. Do not commit `.env` or share API keys.

The configured OpenRouter model is `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`. Whisper transcribes the audio locally; transcript text is sent to OpenRouter for notes and Q&A.

## Run the Streamlit app

From the project directory, with the virtual environment activated:

```bash
streamlit run app.py
```

Streamlit opens the app in your browser. In the sidebar:

1. Select **YouTube URL** or **Upload a file**.
2. Provide the link or choose a media file.
3. Choose a language, or leave **Auto-detect** selected.
4. Select **Analyze recording** and wait for transcription and notes.

The results page has tabs for the summary, action items, decisions, open questions, transcript, and meeting Q&A. Use the download buttons to save meeting notes as Markdown or the transcript as text.

To use the original terminal workflow instead:

```bash
python main.py
```

## Language support

The app uses Whisper for transcription. It can automatically detect many supported languages. The selector also provides explicit choices for English, Spanish, French, German, Hindi, Bengali, Portuguese, Arabic, Russian, Japanese, Chinese, and Korean. Choose **Auto-detect** for other Whisper-supported languages.

Transcription is in the spoken language; the app does not translate the transcript. The generated title, notes, and Q&A responses may be in the language selected by the OpenRouter model.

## Processing and storage

- YouTube audio is downloaded into `downloads/`. Uploaded files and their temporary processing chunks are removed after analysis; YouTube downloads and their derived WAV/chunk files remain in `downloads/`.
- Media is converted to mono, 16 kHz WAV and divided into 10-minute transcription chunks.
- Whisper model files are stored in the library-managed cache.
- Transcript passages are embedded with `all-MiniLM-L6-v2` and saved in `vector_db/`. This database persists between runs.
- The app does not automatically delete YouTube downloads or the Chroma database. Remove generated files when no longer needed.

## Troubleshooting

- **YouTube returns HTTP 403:** Confirm the video is available to you, and that Node.js is installed and on `PATH`. The `yt-dlp[default]` requirement includes yt-dlp's JavaScript challenge support. Some videos may remain unavailable because of source access restrictions; use a local file you are authorized to process if so.
- **FFmpeg errors:** Install the FFmpeg executable and verify `ffmpeg -version` works in the same terminal used to start Streamlit.
- **OpenRouter key error:** Check that `.env` is in the project directory and that `OPENROUTER_API_KEY` is set and active.
- **Slow first run:** Whisper and the embedding model may need to download model files before processing can continue.
