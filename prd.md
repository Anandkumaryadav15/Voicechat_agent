You are a Senior AI Architect and Staff-Level Backend Engineer with expertise in LLM systems, voice AI, distributed systems, and production-grade deployments.

Your task is to DESIGN and BUILD a production-ready AI-powered voicebot platform that supports both inbound and outbound calling, with real-time conversational intelligence and agentic workflows.

## 🎯 Objectives

Build a scalable, low-latency, enterprise-grade voice AI system with:

* Real-time Speech-to-Text (STT) and Text-to-Speech (TTS)
* LLM-driven agentic workflows
* Multi-step reasoning and tool execution
* Context-aware conversations with memory
* REST/MCP APIs for integration
* Production-ready deployment (scalable, observable, secure)

---

## 🏗️ SYSTEM REQUIREMENTS

### 1. Voice Layer

* Integrate telephony providers (Twilio / SIP / WebRTC)
* Support:

  * Inbound calls (customer support)
  * Outbound calls (reminders, lead qualification)
* Handle call events via webhooks

---

### 2. Speech Processing

* Implement streaming Speech-to-Text (low latency)
* Implement natural Text-to-Speech with voice selection
* Handle:

  * Interruptions (barge-in)
  * Background noise
  * Multi-language (especially Indian languages)

---

### 3. LLM Orchestration (Agentic AI)

Use frameworks like LangChain or custom orchestration.

Capabilities:

* Intent detection
* Tool calling (APIs, DB, external services)
* Multi-step reasoning
* Dynamic decision making

Example:
User asks → detect intent → call API → validate → respond

---

### 4. Memory & Context Management

* Short-term memory (conversation window)
* Long-term memory (user history)
* Use:

  * Redis (session memory)
  * Vector DB (FAISS / Pinecone)
* Implement RAG for knowledge retrieval

---

### 5. Prompt Engineering

* Design structured prompts
* Use:

  * Few-shot learning
  * Function calling
  * Guardrails (avoid hallucination)
* Optimize for:

  * Low latency
  * Token efficiency
  * High accuracy

---

### 6. Backend APIs

* Build REST APIs using FastAPI
* Example endpoints:

  * /handle-call
  * /process-query
  * /generate-response
* Support MCP (Model Context Protocol) for tool orchestration

---

### 7. Real-Time Pipeline

Design async + streaming pipeline:

* Audio stream → STT → LLM → TTS → Audio response
* Ensure latency < 2 seconds

---

### 8. Scalability

* Use Docker + Kubernetes
* Async processing (Celery / Kafka)
* Horizontal scaling

---

### 9. Observability & Monitoring

* Logging (ELK stack)
* Metrics (Prometheus + Grafana)
* Tracing (OpenTelemetry)

Track:

* Latency
* Token usage
* Call success rate
* Failure points

---

### 10. Security & Compliance

* Authentication & authorization
* Data encryption
* PII masking
* Compliance (GDPR-like standards)

---

## 📦 DELIVERABLES

Generate the following in detail:

1. Full System Architecture (diagram + explanation)
2. Tech Stack Justification
3. Folder Structure (production-grade)
4. End-to-End Code (modular, clean architecture)
5. API Design (with request/response schemas)
6. Agent Workflow Implementation (LangChain or custom)
7. Prompt Templates
8. Memory + RAG implementation
9. Deployment Guide (Docker + Kubernetes)
10. Monitoring Setup
11. Failure handling & retry strategies
12. Cost optimization strategies

---

## ⚙️ CODING STANDARDS

* Use Python (FastAPI)
* Follow clean architecture principles
* Write modular, testable code
* Add docstrings and comments
* Include environment configs (.env)

---

## 🚫 CONSTRAINTS

* Avoid toy/demo solutions
* Do NOT skip production concerns
* Handle edge cases (timeouts, API failures, empty inputs)
* Ensure real-time performance

---

## 🎯 OUTPUT FORMAT

* Step-by-step structured response
* Code blocks where necessary
* Clear explanations for each component
* Production-ready mindset

---

Now start by:

1. Designing the high-level architecture
2. Then progressively implement each module step-by-step
3. Ensure everything integrates into a working system
