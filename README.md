# 🎙️ Next-Gen AI Voicebot Platform

Welcome to the comprehensive repository for the **Enterprise AI Voicebot Platform**. This system is an end-to-end framework built in Python enabling users to run ultra low-latency conversational AI agents directly over telephone networks (via Twilio/WebRTC). 

It accomplishes **sub-2-second conversational latency** while persisting extensive data, evaluating customer sentiment natively via NLP (TextBlob), and visualizing performance on a polished Streamlit command center.

---

## 🏗️ The Architecture (Codebase Deep Dive)

The code is strictly separated into Core, Services, and REST endpoints. If you are a developer looking through this code, here is the exact data footprint:

```mermaid
graph TD
    User([User Phone]) <-->|SIP/WebRTC| Twilio
    Twilio <-->|Webhooks / Audio Stream| APIGateway[FastAPI Gateway]
    
    APIGateway -->|Audio Bytes| STT[Deepgram STT]
    STT -->|Text Transcript| Agent[LangGraph Agent]
    Agent -->|Response Text| TTS[ElevenLabs TTS]
    TTS -->|Audio Bytes| APIGateway
    
    Agent <--> Memory[Redis Session Context]
    Agent <--> VDB[(Pinecone Vector DB - RAG)]
    
    subgraph Observability
    Logger[Structured Logs]
    SQLite[(Voicebot SQLite DB)]
    Streamlit[Streamlit Admin UI]
    end
    
    APIGateway -.-> Logger
    APIGateway -.->|Calculates Sentiment & Saves| SQLite
    Streamlit <-->|Reads Logs| SQLite
```

### 1. `app/api/endpoints/calls.py` (The Heartbeat)
This file answers Twilio's webhook on port `/handle-call`. When answered, it generates `TwiML` verbs telling Twilio to connect a raw audio `WebSocket` backwards into our platform over the `/stream` endpoint natively built into FastAPI.

When the WebSocket disconnects, this file is responsible for calling our `TextBlob` analyzers against the aggregated user text length to determine the numeric Sentiment Score (-1.0 to 1.0) and committing it into the **SQLite** DB.

### 2. `app/services/agent.py` (The LangGraph Engine)
Instead of hard-coded prompt chains, we use the industry-standard `langgraph.prebuilt.create_react_agent`. The agent manages its state and seamlessly utilizes tools.
- It dynamically links to `app/services/memory.py` which interfaces with **Redis**, so the agent naturally remembers what was spoken exactly 5 seconds ago in standard dictionary windows.
- Automatically leverages `app/services/rag.py` to similarity match against **Pinecone**, reducing LLM hallucination and ensuring knowledge accuracy.

### 3. Audio Handlers: `stt.py` and `tts.py`
These are the wrappers for our deep providers:
- `stt.py` instantly streams bytes chunks into **Deepgram** returning sub-millisecond transcript accuracy.
- `tts.py` securely pushes generated text into the **ElevenLabs** Turbo pipeline to stream ultra-natural conversational playback bytes down the WebSocket straight back into Twilio.

### 4. The Analytics Dashboard (`ui/`)
A pure **Streamlit** architecture representing "Day 2 Operations."
It communicates with `GET /api/v1/calls/logs` via typical REST.
It gives managers real-time graphs via **Plotly**, detailed sentiment analysis transcripts, and dynamic environment health-checks.

---

## 🚀 How to Run & Use the System (End-User Guide)

Follow this step-by-step sequence to fully experience the conversational bot and visual dashboard.

### Step 1: Pre-requisites & Keys
Ensure you have `python 3.11+` running on your machine.
1. Run `python3 -m venv .venv` and source it via `source .venv/bin/activate`.
2. Run `pip install -r requirements.txt`.
3. Locate `.env.example`, rename it to `.env` using your local IDE.
4. Supply your active credential tokens to Twilio, OpenAI (`gpt-4o-mini`), Eleven Labs, Deepgram, and Pinecone!

### Step 2: Boot Backend
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
This prepares the backend server at port `8000`. You will see `Database initialized`, indicating `voicebot.db` mapping is ready.

### Step 3: Boot Dashboard (UI)
Leave the backend running. Open a *new terminal window*, activate your venv, and run:
```bash
streamlit run ui/app.py
```
This command deploys the Admin Center locally at `http://localhost:8501`.

**What do you do here?**
* Browse to **System Health** first. Ensure your `.env` reads green (Active).
* Go to the **Overview Dashboard**. It will likely be empty.

### Step 4: Connecting the Phone Call (Twilio)
You must expose your local `8000` port to the public internet so Twilio can ping the webhook:
1. Run `ngrok http 8000` in a terminal.
2. Log into your Twilio Console -> Active Numbers -> Webhook Configuration.
3. Set the Primary Voice Webhook to `https://<YOUR_NGROK_ID>.ngrok-free.app/api/v1/calls/handle-call`.

Call the Twilio number! Speak to your new AI assistant.

### Step 5: Post-Call Intelligence
Once you hang up the phone call, check the `uvicorn` console logs. You should see `Saved call log successfully.`. 

Now navigate back to the Streamlit UI -> **Overview Dashboard** to instantly see charts regarding your success rate and average handling time automatically update. Navigate to **Call Intelligence** to view the transcript of you and the Agent, color-coded by the sentiment!

---
> 💡 *Note: You can tweak the `Agent Settings` via the dashboard to completely redesign the personality instructions sent dynamically to the LangChain orchestration model.*
# Voicechat_agent
