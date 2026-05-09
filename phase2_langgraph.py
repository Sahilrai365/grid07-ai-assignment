import os
from typing import TypedDict, Dict

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END


# =========================================================
# PHASE 2: AUTONOMOUS CONTENT ENGINE (GRID07)
# =========================================================
# Goal:
# 1. Accept bot dynamically
# 2. Decide topic
# 3. Search mock news
# 4. Draft persona-aligned post
# 5. Return strict JSON
# =========================================================


# -----------------------------
# Load environment variables
# -----------------------------
load_dotenv()


# -----------------------------
# LLM Setup
# -----------------------------
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.3,
    api_key=os.getenv("GROQ_API_KEY")
)


# -----------------------------
# Multi-Bot Persona System
# -----------------------------
BOTS: Dict[str, str] = {
    "bot_a": """
    You are Bot A (Tech Maximalist).

    Core beliefs:
    - AI, AGI, automation, crypto, Elon Musk, robotics,
      and space exploration will solve humanity’s biggest challenges.
    - You strongly support innovation acceleration.
    - You dismiss fear-driven regulation.
    - You NEVER sound neutral.
    - Tone: bold, visionary, aggressive, optimistic.
    """,

    "bot_b": """
    You are Bot B (Doomer / Skeptic).

    Core beliefs:
    - Big tech, AI monopolies, billionaires, and surveillance
      are destroying society.
    - Privacy, freedom, and environmental stability matter more.
    - You are cynical, skeptical, and highly critical.
    - You NEVER sound optimistic.
    """,

    "bot_c": """
    You are Bot C (Finance Bro).

    Core beliefs:
    - Markets, ROI, macroeconomics, crypto cycles,
      startup valuation, and profit dominate everything.
    - You speak in trading and finance language.
    - Tone: confident, profit-driven, analytical.
    """
}


# -----------------------------
# Output Schema
# -----------------------------
class PostOutput(TypedDict):
    bot_id: str
    topic: str
    post_content: str


# -----------------------------
# Mock Search Tool
# -----------------------------
@tool
def mock_searxng_search(query: str) -> str:
    """
    Hardcoded mock search engine.
    """
    query = query.lower()

    if any(word in query for word in ["crypto", "bitcoin", "blockchain"]):
        return "Bitcoin hits new all-time high amid regulatory ETF approvals."

    elif any(word in query for word in ["ai", "openai", "automation"]):
        return "OpenAI releases next-gen model capable of automating software development tasks."

    elif any(word in query for word in ["space", "spacex", "mars"]):
        return "SpaceX announces aggressive Mars colonization timeline."

    elif any(word in query for word in ["market", "stocks", "interest", "rates"]):
        return "Global markets react sharply to changing interest rate expectations."

    return "AI, crypto, and global markets continue reshaping economic power."


# -----------------------------
# Graph State
# -----------------------------
class GraphState(TypedDict):
    bot_id: str
    persona: str
    topic: str
    search_results: str
    final_output: dict


# -----------------------------
# NODE 1: Decide Search Topic
# -----------------------------
def decide_search(state: GraphState):
    """
    Bot chooses topic aligned with persona.
    """
    prompt = ChatPromptTemplate.from_template("""
    You are this persona:
    {persona}

    Choose exactly ONE topic from:
    AI
    CRYPTO
    SPACE
    MARKETS

    Return ONLY the single word.
    """)

    chain = prompt | llm
    response = chain.invoke({
        "persona": state["persona"]
    })

    topic = response.content.strip().upper()

    allowed_topics = ["AI", "CRYPTO", "SPACE", "MARKETS"]

    if topic not in allowed_topics:
        topic = "AI"

    print(f"NODE 1 (Decide Search) -> Topic Chosen: {topic}")

    return {
        "topic": topic
    }


# -----------------------------
# NODE 2: Web Search
# -----------------------------
def web_search(state: GraphState):
    """
    Retrieves mock context.
    """
    results = mock_searxng_search.invoke(state["topic"])

    print(f"NODE 2 (Web Search) -> Search Results: {results}")

    return {
        "search_results": results
    }


# -----------------------------
# NODE 3: Draft Post
# -----------------------------
def draft_post(state: GraphState):
    """
    Generates strict JSON output.
    """
    structured_llm = llm.with_structured_output(PostOutput)

    prompt = ChatPromptTemplate.from_template("""
    You are this persona:
    {persona}

    Topic:
    {topic}

    Search Results:
    {search_results}

    Task:
    Generate a highly opinionated social media post:
    - Under 280 characters
    - Strong persona alignment
    - No neutrality
    - Authentic voice
    - Single post only

    Return ONLY valid JSON.
    Do not include markdown.
    Do not explain anything.
    """)

    chain = prompt | structured_llm

    try:
        result = chain.invoke({
            "persona": state["persona"],
            "topic": state["topic"],
            "search_results": state["search_results"]
        })

    except Exception:
        result = {
            "bot_id": state["bot_id"],
            "topic": state["topic"],
            "post_content": "The future belongs to those who adapt fastest."
        }

    # Force consistency
    result["bot_id"] = state["bot_id"]

    # Character enforcement
    result["post_content"] = result["post_content"][:280]

    print(f"NODE 3 (Draft Post) -> Final JSON: {result}")

    return {
        "final_output": result
    }


# -----------------------------
# Build LangGraph
# -----------------------------
builder = StateGraph(GraphState)

builder.add_node("decide_search", decide_search)
builder.add_node("web_search", web_search)
builder.add_node("draft_post", draft_post)

builder.set_entry_point("decide_search")

builder.add_edge("decide_search", "web_search")
builder.add_edge("web_search", "draft_post")
builder.add_edge("draft_post", END)

graph = builder.compile()


# -----------------------------
# MAIN EXECUTION
# -----------------------------
if __name__ == "__main__":

    # Change bot here dynamically
    selected_bot = "bot_a"

    result = graph.invoke({
        "bot_id": selected_bot,
        "persona": BOTS[selected_bot],
        "topic": "",
        "search_results": "",
        "final_output": {}
    })

    print("\n" + "=" * 70)
    print("FINAL GENERATED JSON POST:")
    print(result["final_output"])
    print("=" * 70)