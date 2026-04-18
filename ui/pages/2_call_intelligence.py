import streamlit as st
import pandas as pd
import requests
import json

st.set_page_config(page_title="Call Intelligence", layout="wide", page_icon="📄")

st.title("📄 Call Intelligence & Transcripts")
st.write("Inspect individual session forensics natively extracted from LangGraph evaluation models.")

def fetch_logs():
    try:
        response = requests.get("http://localhost:8000/api/v1/calls/logs?limit=100")
        if response.status_code == 200:
            return response.json()
    except Exception:
        pass
    return []

logs = fetch_logs()

if not logs:
    st.info("System memory empty. Awaiting inbound call stream payload...")
else:
    df = pd.DataFrame(logs)
    df['created_at'] = pd.to_datetime(df['created_at'])
    
    # Quick filter and sort mechanism
    col1, col2 = st.columns([1, 3])
    sort_order = col1.selectbox("Chronological Order:", ["Newest First", "Oldest First"])
    
    if sort_order == "Newest First":
        df = df.sort_values(by="created_at", ascending=False)
    else:
        df = df.sort_values(by="created_at", ascending=True)

    st.markdown("### Forensic Database")
    
    # Creating an expandable framework for granular layout
    for index, record in df.iterrows():
        # Label formatting based on sentiment
        sent_color = "🟢" if float(record['sentiment_score']) > 0.1 else "🟡" if float(record['sentiment_score']) > -0.1 else "🔴"
        
        timestamp_str = record['created_at'].strftime("%Y-%m-%d %H:%M:%S")
        expander_title = f"{sent_color} | Timestamp: {timestamp_str} | Session: {record['session_id'][:15]}... | Dur: {round(record['duration_seconds'],1)}s"
        
        with st.expander(expander_title):
            c1, c2 = st.columns([1, 2])
            with c1:
                st.write("**Session Details**")
                st.code(json.dumps({
                    "id": record['id'],
                    "session": record['session_id'],
                    "duration_seconds": record['duration_seconds'],
                    "textblob_polarity": round(record['sentiment_score'], 3),
                }, indent=2), language="json")
                
                st.metric("Detected Sentiment Polarity", round(record['sentiment_score'], 3))
                
            with c2:
                st.write("**Full Dialogue Transcript**")
                # Using text area to easily scroll through long dialogues
                st.text_area(
                    label="transcript", 
                    value=record['transcript'] if record['transcript'] else "No conversational data captured.", 
                    height=200, 
                    label_visibility="collapsed",
                    disabled=True
                )
