import streamlit as st

st.set_page_config(
    page_title="Voice AI Command Center",
    page_icon="🎙️",
    layout="wide",
)

st.title("🎙️ Voice AI Command Center")

st.markdown("""
### Welcome to the Enterprise Management Dashboard
This dashboard acts as your central command for monitoring and adjusting the AI Voicebot in real-time.

Please navigate using the sidebar to address your specific operational needs:

- **📊 Overview**: Aggregated performance metrics, Average Handle Time (AHT) trends, and Customer Sentiment Analysis.
- **📄 Call Intelligence**: Deep-dive forensics into individual audio interactions, exposing the raw agent vs user transcripts and contextual sentiment scores.
- **🗣️ Agent Settings**: Dynamically configure the behavior, personality, and operational tone of the core LangChain agent.
- **⚙️ System Health**: Monitor application health, API key status, and sub-service connectivity.

---
> **Engineered for production.** All calls are captured via WebSocket interception automatically once the stream terminates. Data is securely persisted into the core SQLite instance before hitting this dashboard.
""")
