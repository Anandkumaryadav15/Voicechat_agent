import streamlit as st
import json
import os

st.set_page_config(page_title="Agent Configuration", layout="wide", page_icon="🗣️")

st.title("🗣️ Agent Behavioral Configurations")
st.write("Administratively manage the core operating prompt and personality constants of the LangChain Voice Agent natively via `.json` mapping.")

CONFIG_FILE = "agent_config.json"

# Mocking default load mapping 
default_config = {
    "system_prompt": "You are a highly capable AI Voice Assistant working for an enterprise company. Be concise. Spoken text takes longer to convey. If you don't know the answer, use RAG.",
    "model_temperature": 0.3,
    "voice_id": "EXAVITQu4vr4xnSDxMaL", # ElevenLabs ID
    "latency_optimization": True
}

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    return default_config

def save_config(cfg):
    with open(CONFIG_FILE, "w") as f:
        json.dump(cfg, f, indent=4)

config = load_config()

st.markdown("### Modifying Core LLM Personality")

with st.form("agent_config_form"):
    st.markdown("**Core System Prompt Override**")
    st.info("Currently referenced in `app/prompts/agent_prompts.py` via LLM invocation context.")
    new_prompt = st.text_area(
        "System Instruction (SYSTEM_MESSAGE)", 
        value=config['system_prompt'], 
        height=150
    )
    
    col1, col2 = st.columns(2)
    with col1:
        new_temp = st.slider("LLM Response Temperature (Creativity vs Determinism)", 0.0, 1.0, config['model_temperature'], 0.1)
    with col2:
        new_voice = st.text_input("Active TTS Voice ID (ElevenLabs Reference)", value=config['voice_id'])
        
    new_latency = st.checkbox("Toggle Strict Latency Optimization (Disables deep RAG chaining if True)", value=config['latency_optimization'])
    
    submitted = st.form_submit_button("Deploy Configuration Overrides to Backend")
    
    if submitted:
        # Save to file
        config['system_prompt'] = new_prompt
        config['model_temperature'] = new_temp
        config['voice_id'] = new_voice
        config['latency_optimization'] = new_latency
        
        save_config(config)
        st.success("Successfully pushed new configuration! The `app/services/agent.py` will pull these parameters on its next websocket instantiation cycle.")
