"""How the chat messages are drawn."""

import streamlit as st

from frontend import api_client as api
from frontend.constants import ASSISTANT_AVATAR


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
            st.error(
                message["content"],
                title="Ring 112 vid fara för liv",
                icon=":material/emergency:",
            )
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
                "Lyssna",
                icon=":material/volume_up:",
                key=f"listen_{index}",
                on_click=read_aloud,
                args=(index,),
                type="tertiary",
            )
        if "audio_error" in message:
            st.caption(message.pop("audio_error"))


def display_chat_messages():
    for index, message in enumerate(st.session_state.messages):
        display_message(index, message)
