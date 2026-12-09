# runs the app

import streamlit as st

from frontend.chat_logic import handle_submission, init_session_states
from frontend.constants import (
    APP_NAME,
    CAPTION,
    CHAT_HINT,
    LOGO_PATH,
    LOGO_WIDTH,
    SUGGESTIONS,
)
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
    sidebar()
    display_chat_messages()

    submission = st.chat_input(
        CHAT_HINT,
        accept_file=True,
        file_type=["jpg", "jpeg", "png"],
        accept_audio=True,
        submit_mode="disable",
        key="chat_input",
    )

    if not st.session_state.messages and not submission:
        selected = st.pills(
            "Exempel på frågor",
            list(SUGGESTIONS),
            label_visibility="collapsed",
            key="suggestions",
        )
        if selected:
            submission = SUGGESTIONS[selected]

    if submission:
        handle_submission(submission)


if __name__ == "__main__":
    st.set_page_config(page_title=APP_NAME, page_icon=str(LOGO_PATH))
    init_session_states()
    layout()
