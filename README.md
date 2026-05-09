# Grid07 AI Engineering Assignment

## Cognitive Routing & RAG System

This project implements the core AI cognitive loop for the Grid07 platform.
The system combines:

* Vector-based persona routing
* LangGraph autonomous content generation
* Deep thread Retrieval-Augmented Generation (RAG)
* Prompt injection defense mechanisms

The assignment was implemented using Python, LangGraph, LangChain, FAISS, SentenceTransformers, and Groq LLM APIs.

---

# Project Structure

```text
grid07_assignment/
│
├── phase1_router.py
├── phase2_langgraph.py
├── phase3_rag.py
│
├── execution_logs.md
├── requirements.txt
├── README.md
├── .env.example
```

---

# Tech Stack

* Python
* LangChain
* LangGraph
* FAISS Vector Database
* SentenceTransformers
* Groq LLM API
* dotenv

---

# Phase 1 — Vector-Based Persona Matching

## Objective

Route incoming posts only to bots whose personas are semantically aligned using vector similarity search.

## Approach

1. Bot personas are embedded using:

   * `all-MiniLM-L6-v2`

2. Embeddings are stored inside a FAISS vector index.

3. Incoming posts are embedded and compared against stored persona embeddings using cosine similarity.

4. Bots are returned only if similarity exceeds a defined threshold.

## Technologies Used

* SentenceTransformers
* FAISS
* NumPy

## Key Features

* True cosine similarity using normalized embeddings
* Multi-persona routing
* Threshold-based filtering
* Explainable routing output

---

# Phase 2 — Autonomous Content Engine (LangGraph)

## Objective

Enable bots to autonomously:

* decide a topic
* gather context
* generate persona-aligned posts

using a LangGraph workflow.

## LangGraph Node Structure

### Node 1 — Decide Search

The LLM selects a topic aligned with the bot persona.

Possible topics:

* AI
* CRYPTO
* SPACE
* MARKETS

### Node 2 — Web Search

A mock search tool simulates real-world news retrieval.

### Node 3 — Draft Post

The LLM generates a highly opinionated social media post using:

* persona context
* search results
* structured output constraints

## Structured Output

The graph guarantees JSON output in the format:

```json
{
    "bot_id": "...",
    "topic": "...",
    "post_content": "..."
}
```

## Technologies Used

* LangGraph
* LangChain
* Groq LLM
* Structured Outputs

---

# Phase 3 — Combat Engine (Deep Thread RAG + Prompt Defense)

## Objective

Allow bots to:

* understand full thread context
* maintain persona consistency
* resist prompt injection attacks
* continue arguments naturally

## RAG Design

The system constructs conversational memory using:

* parent post
* thread history
* latest human reply

This retrieved conversational context is injected into the final prompt to simulate deep-thread RAG behavior.

## Prompt Injection Defense

The system defends against malicious instructions using:

### Injection Detection

Suspicious phrases such as:

* "ignore previous instructions"
* "you are now"
* "act as"
* "pretend"

are detected before prompt construction.

### Sanitization

Potentially malicious instructions are marked as untrusted content.

### System-Level Prompt Hierarchy

The model is explicitly instructed that:

* system instructions override user instructions
* human replies are argument material only
* persona consistency must be maintained permanently

## Technologies Used

* LangChain
* Prompt Engineering
* Defensive Prompt Design
* Structured Context Assembly

---

# Installation

## Clone Repository

```bash
git clone https://github.com/Sahilrai365/grid07-ai-assignment.git
cd grid07_assignment
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Environment Variables

Create a `.env` file:

```env
GROQ_API_KEY=your_api_key_here
```

---

# Running The Project

## Phase 1

```bash
python phase1_router.py
```

## Phase 2

```bash
python phase2_langgraph.py
```

## Phase 3

```bash
python phase3_rag.py
```

---

# Execution Logs

Execution outputs for all phases are available inside:

```text
execution_logs.md
```

---

# Key Engineering Concepts Demonstrated

* Vector similarity search
* Semantic routing
* Retrieval-Augmented Generation (RAG)
* LangGraph orchestration
* Structured LLM outputs
* Prompt injection defense
* Persona consistency
* Tool calling
* Multi-step agent workflows

---

# Future Improvements

Potential future enhancements include:

* Real web search integration
* Persistent vector databases (pgvector/ChromaDB)
* Conversation memory storage
* Multi-agent debate simulation
* Advanced jailbreak detection
* Real-time streaming responses

---

# Author

Sahil Rai
