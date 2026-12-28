
import os
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Groq AI Assistant",
    page_icon="🤖",
    layout="wide"
)

# ---------- GROQ CONFIGURATION ----------

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("Groq API key missing. Check your .env file.")
    st.stop()

client = Groq(api_key=api_key)

# Curated chat models. Availability is checked against your account.
MODEL_OPTIONS = {
    "GPT OSS 120B - Advanced": "openai/gpt-oss-120b",
    "GPT OSS 20B - Fast": "openai/gpt-oss-20b",
    "Qwen 3.8 27B - Reasoning": "qwen/qwen3.8-27b",
    "MiniMax M2.7": "minimaxai/minimax-m2.7",
    "Muse Spark Open": "meta-models/muse-spark-open"
}

# ---------- CUSTOM CSS ----------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg,#080b18,#101b32,#17132b);
    color: white;
}

.main-title {
    text-align: center;
    font-size: 42px;
    font-weight: 900;
    background: linear-gradient(90deg,#00e5ff,#a855f7);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: glow 3s infinite alternate;
}

@keyframes glow {
    from { filter: drop-shadow(0 0 3px #00e5ff); }
    to { filter: drop-shadow(0 0 15px #a855f7); }
}

[data-testid="stChatMessage"] {
    background: rgba(255,255,255,.06);
    border: 1px solid rgba(255,255,255,.12);
    border-radius: 16px;
    padding: 14px;
}

.stButton button {
    border-radius: 12px;
    background: linear-gradient(90deg,#087fca,#8138d8);
    color: white;
    border: none;
}
</style>
""", unsafe_allow_html=True)

# ---------- SESSION STATE ----------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "available_models" not in st.session_state:
    st.session_state.available_models = None

# ---------- MODEL DISCOVERY ----------

def get_available_models():
    try:
        response = client.models.list()

        active_ids = {
            model.id
            for model in response.data
            if getattr(model, "active", True)
        }

        return {
            name: model_id
            for name, model_id in MODEL_OPTIONS.items()
            if model_id in active_ids
        }

    except Exception as error:
        st.error(f"Could not load Groq models: {error}")
        return {}

# ---------- SIDEBAR ----------

with st.sidebar:
    st.title("⚙️ AI SETTINGS")

    st.success("Groq API configured")

    if st.button("🔄 Refresh Models", use_container_width=True):
        st.session_state.available_models = get_available_models()

    if st.session_state.available_models is None:
        st.session_state.available_models = get_available_models()

    available = st.session_state.available_models

    if available:
        selected_name = st.selectbox(
            "🧠 Select AI Model",
            list(available.keys())
        )
        selected_model = available[selected_name]
    else:
        selected_model = None
        st.warning("No configured models are currently available.")

    st.markdown("---")

    st.write("💬 Chat Controls")

    if st.button("🗑️ Clear Conversation",
                 use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")
    st.caption("Python • Streamlit • Groq")

# ---------- HEADER ----------

st.markdown(
    '<div class="main-title">🤖 GROQ AI ASSISTANT</div>',
    unsafe_allow_html=True
)

st.markdown(
    "<center>Next Generation AI Chatbot | Powered by Groq</center>",
    unsafe_allow_html=True
)

st.write("")

if selected_model:
    st.caption(f"Active model: {selected_model}")

# ---------- CHAT HISTORY ----------

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ---------- CHAT INPUT ----------

prompt = st.chat_input("Ask anything...")

if prompt and selected_model:

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            conversation = [
                {
                    "role": "system",
                    "content": (
                        "You are a helpful AI assistant. "
                        "Give clear, accurate and friendly answers."
                    )
                }
            ] + st.session_state.messages

            stream = client.chat.completions.create(
                model=selected_model,
                messages=conversation,
                temperature=0.7,
                max_completion_tokens=2048,
                stream=True
            )

            answer = st.write_stream(
                chunk.choices[0].delta.content or ""
                for chunk in stream
            )

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

        except Exception as error:
            st.error(f"Groq API Error: {error}")

elif prompt and not selected_model:
    st.warning("Please select an available model first.")
