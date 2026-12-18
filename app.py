from pathlib import Path
from tempfile import TemporaryDirectory

import streamlit as st

from main import run_pipeline
from core.rag_engine import ask_question


LANGUAGES = {
    "Auto-detect": None,
    "English": "en",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Hindi": "hi",
    "Bengali": "bn",
    "Portuguese": "pt",
    "Arabic": "ar",
    "Russian": "ru",
    "Japanese": "ja",
    "Chinese": "zh",
    "Korean": "ko",
}
UPLOAD_TYPES = ["aac", "flac", "m4a", "mkv", "mov", "mp3", "mp4", "ogg", "wav", "webm"]

st.set_page_config(
    page_title="Meetwise | Meeting Notes",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .stApp {
            background: #f5f7fb;
        }
        .block-container {
            max-width: 1180px;
            padding-top: 2rem;
            padding-bottom: 4rem;
        }
        [data-testid="stSidebar"] {
            background: #edf1f8;
        }
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] label p,
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] * {
            color: #24324a !important;
        }
        .hero {
            padding: 2.2rem 2.5rem;
            border: 1px solid rgba(255, 255, 255, 0.18);
            border-radius: 24px;
            background: linear-gradient(120deg, #101827 0%, #1d3768 62%, #3157a4 100%);
            color: #f8fafc;
            box-shadow: 0 18px 45px rgba(27, 48, 86, 0.16);
            margin-bottom: 1.5rem;
        }
        .hero-kicker {
            color: #b7c8f2;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.16em;
            text-transform: uppercase;
        }
        .hero h1 {
            color: #ffffff;
            font-size: clamp(2rem, 4vw, 3.2rem);
            line-height: 1.1;
            margin: 0.55rem 0;
        }
        .hero p {
            color: #d7e1f3;
            font-size: 1.05rem;
            max-width: 680px;
            margin-bottom: 0;
        }
        .hero-tags {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-top: 1.2rem;
        }
        .hero-tag {
            border: 1px solid rgba(219, 231, 255, 0.25);
            border-radius: 999px;
            color: #e7efff;
            font-size: 0.8rem;
            padding: 0.35rem 0.75rem;
        }
        div.stButton > button,
        div.stFormSubmitButton > button,
        div.stDownloadButton > button {
            border-radius: 12px;
            font-weight: 650;
            min-height: 2.8rem;
        }
        [data-testid="stFormSubmitButton"] button {
            background: #3157a4 !important;
            border-color: #3157a4 !important;
            color: #ffffff !important;
        }
        [data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button {
            color: #ffffff !important;
        }
        [data-testid="stChatMessage"] {
            border-radius: 16px;
        }
        .quiet-note {
            color: #65728a;
            font-size: 0.88rem;
        }
    </style>
    <section class="hero">
        <div class="hero-kicker">Meetwise · Meeting intelligence</div>
        <h1>From recording to clear next steps.</h1>
        <p>Get a searchable transcript, useful meeting notes, and answers grounded in what was said.</p>
        <div class="hero-tags">
            <span class="hero-tag">Whisper transcription</span>
            <span class="hero-tag">OpenRouter notes</span>
            <span class="hero-tag">Transcript Q&amp;A</span>
        </div>
    </section>
    """,
    unsafe_allow_html=True,
)

if "meeting_analysis" not in st.session_state:
    st.session_state.meeting_analysis = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

with st.sidebar:
    st.markdown("## New analysis")
    st.caption("Start with a video link or upload a recording.")

    source_type = st.radio(
        "Recording source",
        ("YouTube URL", "Upload a file"),
        horizontal=True,
    )

    with st.form("analysis_form"):
        video_url = ""
        uploaded_file = None
        if source_type == "YouTube URL":
            video_url = st.text_input(
                "Video URL",
                placeholder="https://www.youtube.com/watch?v=...",
            )
        else:
            uploaded_file = st.file_uploader(
                "Audio or video file",
                type=UPLOAD_TYPES,
                help="Common audio and video formats are supported when FFmpeg can read them.",
            )

        language_name = st.selectbox("Transcription language", tuple(LANGUAGES))
        submitted = st.form_submit_button(
            "Analyze recording",
            type="primary",
            use_container_width=True,
        )

    st.caption("Whisper runs locally. Transcript text is sent to OpenRouter to generate notes and answers.")
    st.markdown("---")
    st.markdown("**Language support**")
    st.caption("Choose a language for better recognition, or use Auto-detect for other Whisper-supported languages.")

    if submitted:
        if source_type == "YouTube URL" and not video_url.strip():
            st.error("Enter a video URL to continue.")
        elif source_type == "Upload a file" and uploaded_file is None:
            st.error("Choose an audio or video file to continue.")
        else:
            st.session_state.meeting_analysis = None
            st.session_state.chat_history = []
            language_code = LANGUAGES[language_name]

            try:
                with st.spinner("Transcribing and preparing your meeting notes..."):
                    if source_type == "YouTube URL":
                        analysis = run_pipeline(video_url.strip(), language_code)
                    else:
                        with TemporaryDirectory(prefix="meetwise-upload-") as temp_dir:
                            upload_path = Path(temp_dir) / Path(uploaded_file.name).name
                            upload_path.write_bytes(uploaded_file.getvalue())
                            analysis = run_pipeline(str(upload_path), language_code)
            except (ValueError, FileNotFoundError) as error:
                st.error(str(error))
            else:
                st.session_state.meeting_analysis = analysis
                st.success("Your meeting notes are ready.")

analysis = st.session_state.meeting_analysis
if analysis is None:
    st.info("Your meeting notes will appear here. Add a recording from the sidebar to get started.")
else:
    st.markdown(f"## {analysis['title']}")
    st.caption("Analysis complete · Ask follow-up questions in the last tab.")

    tabs = st.tabs(
        ["Summary", "Action items", "Decisions", "Open questions", "Transcript", "Ask a question"]
    )

    with tabs[0]:
        st.markdown(analysis["summary"])
        report = (
            f"# {analysis['title']}\n\n"
            f"## Summary\n{analysis['summary']}\n\n"
            f"## Action items\n{analysis['action_items']}\n\n"
            f"## Key decisions\n{analysis['key_decisions']}\n\n"
            f"## Open questions\n{analysis['open_questions']}\n"
        )
        st.download_button(
            "Download meeting notes",
            data=report,
            file_name="meeting_notes.md",
            mime="text/markdown",
        )

    with tabs[1]:
        st.markdown(analysis["action_items"])

    with tabs[2]:
        st.markdown(analysis["key_decisions"])

    with tabs[3]:
        st.markdown(analysis["open_questions"])

    with tabs[4]:
        st.download_button(
            "Download transcript",
            data=analysis["transcript"],
            file_name="meeting_transcript.txt",
            mime="text/plain",
        )
        st.text_area(
            "Transcript",
            value=analysis["transcript"],
            height=440,
            label_visibility="collapsed",
        )

    with tabs[5]:
        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        question = st.chat_input("Ask something about the meeting...")
        if question:
            st.session_state.chat_history.append(
                {"role": "user", "content": question}
            )
            with st.spinner("Searching the transcript..."):
                answer = ask_question(analysis["rag_chain"], question)
            st.session_state.chat_history.append(
                {"role": "assistant", "content": answer}
            )
            st.rerun()
