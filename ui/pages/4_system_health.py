import streamlit as st
import os

st.set_page_config(page_title="System Health", layout="centered", page_icon="⚙️")

st.title("⚙️ Telemetry & System Health")
st.write("Diagnosing environment validation points prior to production deployment.")

st.markdown("### API Keys Audit Check")

def check_env(key_name):
    val = os.environ.get(key_name)
    if val and val != "" and "your_" not in val:
        return "🟢 **Active**"
    return "🔴 **Missing or Default Placeholder**"

col1, col2 = st.columns(2)

with col1:
    st.markdown(f"- **Twilio Core (SID):** {check_env('TWILIO_ACCOUNT_SID')}")
    st.markdown(f"- **Groq Engine (LLM):** {check_env('GROQ_API_KEY')}")
    st.markdown(f"- **Pinecone (VDB):** {check_env('PINECONE_API_KEY')}")

with col2:
    st.markdown(f"- **Deepgram (STT):** {check_env('DEEPGRAM_API_KEY')}")
    st.markdown(f"- **ElevenLabs (TTS):** {check_env('ELEVENLABS_API_KEY')}")

st.markdown("---")
st.markdown("### Internal Subsystem Connectivity")

try:
    import requests
    response = requests.get("http://localhost:8000/health", timeout=2)
    if response.status_code == 200:
        st.success("🟢 Subsystem Connectivity: FastApi Root Operating Normally.")
    else:
        st.warning("🟡 Subsystem Connectivity: Unknown API response.")
except Exception:
    st.error("🔴 Subsystem Connectivity: FASTAPI backend port 8000 is unreachable! Ensure `uvicorn` is running.")
