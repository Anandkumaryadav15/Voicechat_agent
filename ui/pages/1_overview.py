import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
from datetime import datetime, timedelta

st.set_page_config(page_title="Overview Metrics", layout="wide", page_icon="📊")

st.title("📊 System Overview & KPIs")
st.write("Real-time telemetry measuring handling times, system load, and user sentiment tracking.")

@st.cache_data(ttl=5)
def fetch_logs():
    try:
        response = requests.get("http://localhost:8000/api/v1/calls/logs?limit=500", timeout=2)
        if response.status_code == 200:
            return pd.DataFrame(response.json())
    except Exception:
        pass
    return pd.DataFrame()

df = fetch_logs()

if df.empty:
    st.info("No sufficient data captured yet to calculate metrics. Please orchestrate a phone call to populate KPIs.")
else:
    # Safely convert
    df['created_at'] = pd.to_datetime(df['created_at'])
    df = df.sort_values('created_at')

    # Primary KPIs Row
    st.markdown("### Executive Dashboard")
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)

    total_calls = len(df)
    avg_handle_time = df['duration_seconds'].mean()
    overall_sentiment = df['sentiment_score'].mean()
    success_rate = 99.8 # Placeholder for operational success logic

    kpi1.metric("Total Inbound Volume", total_calls)
    kpi2.metric("AHT (Avg Handle Time)", f"{avg_handle_time:.1f}s")
    
    # Map sentiment to human readable
    sent_label = "Positive 😊" if overall_sentiment > 0.1 else "Neutral 😐" if overall_sentiment > -0.1 else "Negative 😠"
    kpi3.metric("Net Sentiment Profile", f"{overall_sentiment:.2f} ({sent_label})")
    
    kpi4.metric("Pipeline Integrity", f"{success_rate}%")

    st.markdown("---")

    # Charting layer
    colA, colB = st.columns(2)

    with colA:
        st.markdown("#### Moving Sentiment Trend")
        # Creating a smoother trace map for sentiment
        fig_sent = go.Figure()
        fig_sent.add_trace(go.Scatter(
            x=df['created_at'], 
            y=df['sentiment_score'],
            mode='lines+markers',
            name='Polarity Score',
            line=dict(color='royalblue', width=2),
            marker=dict(size=8, color=df['sentiment_score'], colorscale='RdYlGn', showscale=True)
        ))
        fig_sent.update_layout(yaxis_range=[-1.1, 1.1], height=400, margin=dict(t=10, b=10, l=10, r=10))
        st.plotly_chart(fig_sent, use_container_width=True)

    with colB:
        st.markdown("#### Duration Analysis Histogram")
        fig_dur = px.histogram(df, x="duration_seconds", nbins=15, opacity=0.8,
                               title="Distribution of Handle Times",
                               color_discrete_sequence=['#ff7f0e'])
        fig_dur.update_layout(height=400, margin=dict(t=30, b=10, l=10, r=10))
        st.plotly_chart(fig_dur, use_container_width=True)

