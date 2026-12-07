"""The left side panel."""

import streamlit as st

from frontend.constants import HOW_IT_WORKS, PRIVACY_TEXT, WARNING_TEXT
from frontend.theme import colors


def notice(text: str, icon: str, background: str, border: str, text_color: str):
    """A bold colored box in the side panel."""
    st.html(f"""
    <div style="background-color: {background}; border-left: 6px solid {border};
                color: {text_color}; padding: 0.9rem 1rem; border-radius: 0.5rem;
                font-weight: 700; line-height: 1.5;">
        {icon} {text}
    </div>
    """)


def sidebar():
    with st.sidebar:
        notice(
            WARNING_TEXT,
            icon="⚠️",
            background=colors.WARNING_BACKGROUND,
            border=colors.WARNING_BORDER,
            text_color=colors.WARNING_TEXT,
        )

        st.space("medium")
        with st.container(key="help_card"):
            st.markdown(
                "<h3 style='text-align: center;'> Så fungerar det</h3>",
                unsafe_allow_html=True,
            )
            st.markdown("### Så fungerar det")
            st.markdown(HOW_IT_WORKS)

        st.space("medium")
        notice(
            PRIVACY_TEXT,
            icon="🔒",
            background=colors.PRIVACY_BACKGROUND,
            border=colors.PRIVACY_BORDER,
            text_color=colors.PRIVACY_TEXT,
        )

        st.space("medium")
        if st.button(
            "Ny konversation",
            icon=":material/refresh:",
            key="new_chat",
            width="stretch",
        ):
            st.session_state.messages = []
            st.rerun()
