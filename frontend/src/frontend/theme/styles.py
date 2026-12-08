"""The CSS that puts the colors from colors.py on the page."""

import streamlit as st

from frontend.theme import colors


def apply_colors():
    """Background, side panel, chat input, texts, help card and button."""
    st.html(f"""
    <style>
    .stApp, [data-testid="stHeader"], [data-testid="stBottom"],
    [data-testid="stBottom"] > div {{ background-color: {colors.BACKGROUND}; }}

    [data-testid="stChatInput"], [data-testid="stChatInput"] > div {{
        background-color: {colors.CHAT_INPUT_BACKGROUND};
        border: 2px solid {colors.CHAT_INPUT_BORDER};
        border-radius: 1.25rem;
    }}
    [data-testid="stChatInputTextArea"]::placeholder {{
        color: {colors.CHAT_INPUT_HINT};
        opacity: 1;
        font-weight: 600;
    }}

    section[data-testid="stSidebar"] {{ background-color: {colors.SIDEBAR_BACKGROUND}; }}
    .stApp h1, .stApp h2, .stApp h3, section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] li {{ color: {colors.TEXT}; }}
    .stApp [data-testid="stCaptionContainer"] {{ opacity: 1; }}  /* caption is faded by default */
    .stApp [data-testid="stCaptionContainer"] p {{ color: {colors.TEXT}; }}

    .st-key-help_card {{
        background-color: {colors.CARD_BACKGROUND};
        border: 2px solid {colors.CARD_BORDER};
        border-radius: 0.75rem;
        padding: 1rem;
    }}

    .st-key-new_chat button {{
        background-color: {colors.BUTTON_BACKGROUND};
        border: none;
    }}
    .st-key-new_chat button, .st-key-new_chat button p {{
        color: {colors.BUTTON_TEXT};
        font-weight: 700;
    }}
    </style>
    """)
