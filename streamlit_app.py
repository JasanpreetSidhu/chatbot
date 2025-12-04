import streamlit as st
from openai import OpenAI
import requests
from bs4 import BeautifulSoup
import re


def init_session():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "show_chat" not in st.session_state:
        st.session_state.show_chat = False
    if "profile" not in st.session_state:
        st.session_state.profile = {
            "name": "Jasanpreet Singh Sidhu",
            "headline": "Software Engineer",
            "about": "Add a short bio or import from LinkedIn.",
            "experience": [],
            "education": [],
            "projects": [],
            "contact": {"email": "", "website": "", "linkedin": "https://www.linkedin.com/in/jasanpreet-singh-sidhu/"},
        }


def render_portfolio(profile: dict):
    st.header(profile.get("name", ""))
    st.subheader(profile.get("headline", ""))
    st.write(profile.get("about", ""))

    st.markdown("---")
    st.subheader("Experience")
    if profile.get("experience"):
        for exp in profile["experience"]:
            st.markdown(f"**{exp.get('title','')} — {exp.get('company','')}**")
            if exp.get("dates"):
                st.write(exp.get("dates"))
            if exp.get("description"):
                st.write(exp.get("description"))
    else:
        st.info(
            "No experience items found. You can add them manually or import from LinkedIn.")

    st.markdown("---")
    st.subheader("Education")
    if profile.get("education"):
        for edu in profile["education"]:
            st.markdown(f"**{edu.get('degree','')} — {edu.get('school','')}**")
            if edu.get("dates"):
                st.write(edu.get("dates"))
    else:
        st.info("No education items found.")

    st.markdown("---")
    st.subheader("Projects")
    if profile.get("projects"):
        for p in profile["projects"]:
            st.markdown(f"**{p.get('name','')}**")
            if p.get("description"):
                st.write(p.get("description"))
    else:
        st.info("No projects listed.")

    st.markdown("---")
    st.subheader("Contact")
    contact = profile.get("contact", {})
    if contact.get("email"):
        st.write(f"Email: {contact['email']}")
    if contact.get("website"):
        st.write(f"Website: {contact['website']}")
    if contact.get("linkedin"):
        st.write(f"LinkedIn: {contact['linkedin']}")


def chatbot_sidebar():
    st.sidebar.title("💬 Chatbot")
    st.sidebar.markdown(
        "Use this chatbot to ask questions about the portfolio or anything else.")
    openai_api_key = st.sidebar.text_input("OpenAI API Key", type="password")
    if not openai_api_key:
        st.sidebar.info("Add your OpenAI API key to chat.")
        return

    client = OpenAI(api_key=openai_api_key)

    if "messages" not in st.session_state:
        st.session_state.messages = []

    st.sidebar.markdown("---")
    st.sidebar.markdown("#### Chat History")
    for message in st.session_state.messages:
        role = "**You:**" if message["role"] == "user" else "**Bot:**"
        st.sidebar.markdown(f"{role} {message['content']}")

    st.sidebar.markdown("---")
    prompt = st.sidebar.text_input("Ask the bot...")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        try:
            response = ""
            stream = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": m["role"], "content": m["content"]}
                          for m in st.session_state.messages],
                stream=True,
            )
            # Collect streamed response
            for chunk in stream:
                if hasattr(chunk, "choices") and chunk.choices:
                    delta = chunk.choices[0].delta.get("content", "")
                    response += delta
            st.session_state.messages.append(
                {"role": "assistant", "content": response})
            st.sidebar.success("Bot replied!")
        except Exception as e:
            st.sidebar.error(f"Chat error: {e}")


def main():
    st.set_page_config(
        page_title="Portfolio — Jasanpreet Sidhu", layout="wide")
    init_session()

    # Left column: portfolio
    left, right = st.columns([3, 1])
    with left:
        # Render the portfolio (title and edit form removed per request)
        render_portfolio(st.session_state.profile)

    with right:
        st.markdown("### Quick Actions")
        if not st.session_state.show_chat:
            if st.button("Open Chat"):
                st.session_state.show_chat = True
        else:
            if st.button("Hide Chat"):
                st.session_state.show_chat = False

        st.markdown("---")
        st.markdown("**Contact details**")
        st.text_input("Email", value=st.session_state.profile.get(
            "contact", {}).get("email", ""))
        st.text("jasan@gmail.com")
        st.text_input("Website", value=st.session_state.profile.get(
            "contact", {}).get("website", ""))

    # Show chatbot sidebar if toggled
    if st.session_state.show_chat:
        chatbot_sidebar()


if __name__ == "__main__":
    main()
