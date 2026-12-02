# uv run streamlit run frontend/src/frontend/app.py

import streamlit as st
from frontend import api_client as api

HISTORY_TURNS = 6


def init_session_states():
    if "messages" not in st.session_state:
        st.session_state.messages = []


def add_message(role: str, content: str, **extra):
    st.session_state.messages.append({"role": role, "content": content, **extra})


# --- It turns the structured LetterResponse into a readable message ---
def letter_to_markdown(letter: dict) -> str:
    return (
        f"Typ av brev: {letter['document_type']}\n\n"
        f"Vad handlar det om? {letter['what']}\n\n"
        f"När? {letter['when']}\n\n"
        f"Vad ska jag göra? {letter['what_to_do']}"
    )


def display_message(message: dict):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        for source in message.get("sources", []):
            st.markdown(f":material/link: [{source}]({source})")


def display_chat_messages():
    for message in st.session_state.messages:
        display_message(message)


def recent_history() -> list[dict]:
    return [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages[-HISTORY_TURNS:]
        if not m.get("error")
    ]


# --- The chat shows "Brev uppladdat" instead of the photo.
# --- The image is never saved in session_state
def handle_letter(image: bytes):
    add_message("user", ":material/mail: Brev uppladdat för förklaring")
    letter = api.explain_letter(image)
    add_message("assistant", letter_to_markdown(letter), sources=letter["sources"])


def handle_question(question: str):
    add_message("user", question)
    try:
        with st.spinner("Tänker..."):
            answer = api.ask_chat(recent_history())
        add_message("assistant", answer["answer"], sources=answer["sources"])
    except api.BackendError as error:
        add_message("assistant", f"Något gick fel: {error}", error=True)
    st.rerun()


def handle_submission(submission):
    try:
        with st.spinner("Tänker..."):
            if isinstance(submission, str):  # suggestion pill
                handle_question(submission)
            elif submission.files:
                handle_letter(submission.files[0].getvalue())
            elif submission.text.strip():
                handle_question(submission.text)
    except api.BackendError as error:
        add_message("assistant", f"Något gick fel: {error}", error=True)
    st.rerun()


def layout():
    st.title("VårdTolken")
    st.caption(
        "Hjälp att hitta rätt i vården och förstå brev från vården, baserat på www.1177.se"
    )
    display_chat_messages()

    # --- file_type limits uploads to images, so nobody can send a PDF to the OCR and submit_mode="disable"
    # --- locks the box while the letter is being explained, so a second upload can't start halfway through
    # --- idea is one doc at the time
    submission = st.chat_input(
        "Skriv din fråga eller ladda upp ett brev",
        accept_file=True,
        file_type=["jpg", "jpeg", "png"],
        submit_mode="disable",
        key="chat_input",
    )

    if submission:
        handle_submission(submission)


if __name__ == "__main__":
    init_session_states()
    layout()
