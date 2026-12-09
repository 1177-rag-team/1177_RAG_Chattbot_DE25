"""What happens when the user asks something. The conversation only lives in
st.session_state (the browser session), nothing is saved."""

import streamlit as st

from frontend import api_client as api
from frontend.constants import HISTORY_TURNS


def init_session_states():
    if "messages" not in st.session_state:
        st.session_state.messages = []


def add_message(role: str, content: str, **extra):
    st.session_state.messages.append({"role": role, "content": content, **extra})


def recent_history() -> list[dict]:
    return [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages[-HISTORY_TURNS:]
        if not m.get("error")
    ]


def letter_to_markdown(letter: dict) -> str:
    return (
        f"**Typ av brev:** {letter['document_type']}\n\n"
        f"**Vad handlar det om?** {letter['what']}\n\n"
        f"**När?** {letter['when']}\n\n"
        f"**Vad ska jag göra?** {letter['what_to_do']}"
    )


def handle_letter(image: bytes):
    add_message("user", ":material/mail: *Brev uppladdat för förklaring*")
    letter = api.explain_letter(image)
    add_message("assistant", letter_to_markdown(letter), sources=letter["sources"])


def handle_question(question: str):
    add_message("user", question)
    answer = api.ask_chat(recent_history())
    add_message(
        "assistant",
        answer["answer"],
        sources=answer["sources"],
        urgent=answer["urgency_flag"],
    )


def handle_submission(submission):
    """submission is a suggestion (str) or what came from st.chat_input (text, file or audio)."""
    try:
        with st.spinner("Tänker..."):
            if isinstance(submission, str):  # suggestion pill
                handle_question(submission)
            elif submission.files:
                handle_letter(submission.files[0].getvalue())
            elif submission.audio:
                question = api.transcribe(submission.audio.getvalue())
                if not question.strip():
                    st.toast("Jag hörde inget. Prova igen.", icon=":material/mic_off:")
                    return
                handle_question(question)
            elif submission.text.strip():
                handle_question(submission.text)
    except api.BackendError as error:
        add_message("assistant", f"Något gick fel: {error}", error=True)
    st.rerun()
