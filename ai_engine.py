
import os
import streamlit as st
from openai import OpenAI

def ask_ai(history, mode="assistant"):

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        api_key = st.secrets.get("OPENAI_API_KEY", "")

    if not api_key:
        raise RuntimeError("OPENAI_API_KEY belum diatur.")

    model = os.getenv("OPENAI_MODEL")

    if not model:
        model = st.secrets.get("OPENAI_MODEL", "gpt-4.1-mini")

    client = OpenAI(api_key=api_key)

    instructions = MODES.get(mode, MODES["assistant"])

    transcript = "\n\n".join(
        ("Pengguna: " if m["role"] == "user" else "NEXORA: ")
        + m["content"]
        for m in history
    )

    response = client.responses.create(
        model=model,
        instructions=instructions,
        input=transcript
    )

    return response.output_text