<<<<<<< HEAD
# uv run streamlit run frontend/src/frontend/app.py

"""Streamlit frontend. The conversation only lives in st.session_state (this browser session),
nothing is saved. Photos and recordings are sent to our backend and then forgotten."""

import streamlit as st

from frontend import api_client as api
from pathlib import Path

LOGO_PATH = Path(__file__).resolve().parent.parent / "assets" / "bot_image.jpg"


HISTORY_TURNS = 6  # same as the backend
ASSISTANT_AVATAR = str(LOGO_PATH)
SUGGESTIONS = {
    ":material/swap_horiz: Byta vårdcentral": "Hur byter jag vårdcentral?",
    ":material/description: Vad är en remiss?": "Jag har fått en remiss, vad betyder det?",
    ":material/call: 1177 eller 112?": "Vad är skillnaden mellan att ringa 1177 och 112?",
    ":material/event_busy: Missat besök": "Om jag missar besöket, hur mycket kostar det?",
}


def init_session_states():
    if "messages" not in st.session_state:
        st.session_state.messages = []


def add_message(role: str, content: str, **extra):
    st.session_state.messages.append({"role": role, "content": content, **extra})


def letter_to_markdown(letter: dict) -> str:
    return (
        f"Typ av brev: {letter['document_type']}\n\n"
        f"Vad handlar det om? {letter['what']}\n\n"
        f"När? {letter['when']}\n\n"
        f"Vad ska jag göra? {letter['what_to_do']}"
    )


def read_aloud(index: int):
    """Button callback: fetch audio once and keep it on the message."""
    message = st.session_state.messages[index]
    try:
        message["audio"] = api.synthesize(message["content"].replace("**", ""))
    except api.BackendError as error:
        message["audio_error"] = str(error)

def display_message(index: int, message: dict):
    avatar = ASSISTANT_AVATAR if message["role"] == "assistant" else None

    
    with st.chat_message(message["role"], avatar=avatar):
        if message.get("urgent"):
            st.error(message["content"], title="Ring 112 vid fara för liv", icon=":material/emergency:")
        else:
            st.markdown(message["content"])

        if message["role"] != "assistant" or message.get("error"):
            return
        for source in message.get("sources", []):
            st.markdown(f":material/link: [{source}]({source})")

        if "audio" in message:
            st.audio(message["audio"], format="audio/mpeg")
        else:
            st.button(
                "Lyssna", icon=":material/volume_up:", key=f"listen{index}",
                on_click=read_aloud, args=(index,), type="tertiary",
            )
        if "audio_error" in message:
            st.caption(message.pop("audio_error"))


def display_chat_messages():
    for index, message in enumerate(st.session_state.messages):
        display_message(index, message)


def recent_history() -> list[dict]:
    return [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages[-HISTORY_TURNS:]
        if not m.get("error")
    ]
def handle_letter(image: bytes):
    add_message("user", ":material/mail: Brev uppladdat för förklaring")
    letter = api.explain_letter(image)
    add_message("assistant", letter_to_markdown(letter), sources=letter["sources"])


def handle_question(question: str):
    add_message("user", question)
    answer = api.ask_chat(recent_history())
    add_message(
        "assistant", answer["answer"], sources=answer["sources"], urgent=answer["urgency_flag"]
    )


def handle_submission(submission):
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

def sidebar():
    with st.sidebar:
        st.error(
            "Jag ställer inga diagnoser. Vid fara för liv: ring 112. För sjukvårdsråd: ring 1177.",
            icon=":material/emergency:",
                )
        #st.markdown("### --- Så fungerar det --- ")
        st.write("")
        st.markdown(
            "<h3 style='text-align: center;'>---------- Så fungerar det ----------</h3>",
            unsafe_allow_html=True,
        )
        st.markdown(
            "- Skriv en fråga om vården\n"
            "- Fotografera ett brev (kallelse, remiss) med :material/attach_file:\n"
            "- Prata in din fråga med :material/mic:\n"
            "- Tryck Lyssna för att höra svaret"
        )
    
        st.write("")
        st.write("")
        

        st.info(
                    "Inget sparas. Personuppgifter tas bort innan något skickas till AI:n.",
                    icon=":material/lock:",
        )

        st.write("")
        st.write("")
        
        if st.button(
            "Ny konversation", 
            icon=":material/refresh:",
            type="primary",
            width="stretch",
        ):
            st.session_state.messages = []
            st.rerun()


def layout():
    logo_col, title_col = st.columns([1, 4], vertical_alignment="center")
    with logo_col:
        st.image(LOGO_PATH, width=350)
    with title_col:
        st.title("VårdBotten")
        st.caption(
            "Hjälp att hitta rätt i vården och förstå brev från vården, baserat på www.1177.se"
        )

=======
#runs the app

import streamlit as st

from frontend.chat_logic import handle_submission, init_session_states
from frontend.constants import APP_NAME, CAPTION, CHAT_HINT, LOGO_PATH, LOGO_WIDTH, SUGGESTIONS
from frontend.theme.styles import apply_colors
from frontend.ui.chat import display_chat_messages
from frontend.ui.sidebar import sidebar


def header():
    logo_col, title_col = st.columns([1, 4], vertical_alignment="center")
    with logo_col:
        st.image(LOGO_PATH, width=LOGO_WIDTH)
    with title_col:
        st.title(APP_NAME)
        st.caption(CAPTION)


def layout():
    apply_colors()
    header()
>>>>>>> origin/dev
    sidebar()
    display_chat_messages()

    submission = st.chat_input(
<<<<<<< HEAD
        "Skriv din fråga, ladda upp ett brev eller prata in",
=======
        CHAT_HINT,
>>>>>>> origin/dev
        accept_file=True,
        file_type=["jpg", "jpeg", "png"],
        accept_audio=True,
        submit_mode="disable",
        key="chat_input",
    )

    if not st.session_state.messages and not submission:
        selected = st.pills(
            "Exempel på frågor", list(SUGGESTIONS), label_visibility="collapsed", key="suggestions"
        )
        if selected:
            submission = SUGGESTIONS[selected]

    if submission:
        handle_submission(submission)


if __name__ == "__main__":
<<<<<<< HEAD
    st.set_page_config(page_title="1177-guiden", page_icon=str(LOGO_PATH))
    init_session_states()
    layout()
=======
    st.set_page_config(page_title=APP_NAME, page_icon=str(LOGO_PATH))
    init_session_states()
    layout()
>>>>>>> origin/dev
