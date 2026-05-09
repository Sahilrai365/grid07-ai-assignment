from sentence_transformers import SentenceTransformer
import faiss
import numpy as np


# =========================================================
# PHASE 1: VECTOR-BASED PERSONA MATCHING (GRID07)
# =========================================================
# Goal:
# Route an incoming post only to bots whose personas are
# semantically aligned using TRUE cosine similarity.
#
# Assignment Compliance:
# Returns only bots with cosine similarity >= threshold
#
# Important:
# Threshold should be tuned based on embedding model.
# For all-MiniLM-L6-v2, 0.25 to 0.55 is often realistic.
# =========================================================


# -----------------------------
# STEP 1: Load embedding model
# -----------------------------
def load_embedding_model():
    """
    Loads lightweight semantic embedding model.
    """
    return SentenceTransformer("all-MiniLM-L6-v2")


# -----------------------------
# STEP 2: Define bot personas
# -----------------------------
def load_bot_personas():
    """
    Personas aligned with assignment requirements.
    """
    return {
        "bot_a": {
            "name": "Bot A (Tech Maximalist)",
            "persona": """
            I believe AI and crypto will solve all human problems.
            I am highly optimistic about technology, Elon Musk,
            automation, robotics, and space exploration.
            I dismiss regulatory concerns.
            """,
            "focus": "technology optimism, AI, crypto, innovation"
        },

        "bot_b": {
            "name": "Bot B (Doomer / Skeptic)",
            "persona": """
            I believe late-stage capitalism and tech monopolies
            are destroying society. I am highly critical of AI,
            billionaires, surveillance, and social media.
            I value privacy, nature, and skepticism.
            """,
            "focus": "skepticism, privacy, anti-big-tech"
        },

        "bot_c": {
            "name": "Bot C (Finance Bro)",
            "persona": """
            I strictly care about markets, interest rates,
            trading algorithms, ROI, macroeconomics,
            startup valuation, and making money.
            """,
            "focus": "finance, markets, ROI"
        }
    }


# -----------------------------
# STEP 3: Build FAISS index
# -----------------------------
def build_vector_index(model, bot_personas):
    """
    Converts personas into embeddings and stores them in FAISS.

    Why IndexFlatIP?
    - Normalize vectors first
    - Inner Product ≈ Cosine Similarity
    """
    bot_ids = list(bot_personas.keys())
    persona_texts = [bot_personas[bot_id]["persona"] for bot_id in bot_ids]

    embeddings = model.encode(
        persona_texts,
        convert_to_numpy=True
    ).astype("float32")

    # Normalize vectors for cosine similarity
    faiss.normalize_L2(embeddings)

    dimension = embeddings.shape[1]

    # Inner Product index
    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings)

    return index, bot_ids


# -----------------------------
# STEP 4: Routing function
# -----------------------------
def route_post_to_bots(
    post_content: str,
    model,
    index,
    bot_ids,
    bot_personas,
    threshold: float = 0.25
):
    """
    Routes incoming content using TRUE cosine similarity.

    Assignment Rule:
    Return bots whose cosine similarity >= threshold
    """

    if not post_content.strip():
        return []

    # Embed incoming post
    post_embedding = model.encode(
        [post_content],
        convert_to_numpy=True
    ).astype("float32")

    # Normalize
    faiss.normalize_L2(post_embedding)

    # Search all bots
    similarities, indices = index.search(
        post_embedding,
        len(bot_ids)
    )

    matched_bots = []

    print("\n" + "=" * 70)
    print(f"Incoming Post: {post_content}")
    print(f"Threshold Used (Cosine Similarity): {threshold}")
    print("-" * 70)
    print("Similarity Scores:\n")

    for score, idx in zip(similarities[0], indices[0]):

        bot_id = bot_ids[idx]
        bot_data = bot_personas[bot_id]

        print(
            f"{bot_data['name']}: "
            f"Cosine Similarity = {score:.4f}"
        )

        # TRUE assignment threshold logic
        if score >= threshold:
            matched_bots.append({
                "bot_id": bot_id,
                "bot_name": bot_data["name"],
                "similarity_score": round(float(score), 4),
                "match_reason": bot_data["focus"]
            })

    # Sort by strongest match
    matched_bots = sorted(
        matched_bots,
        key=lambda x: x["similarity_score"],
        reverse=True
    )

    return matched_bots


# -----------------------------
# STEP 5: Demo test logs
# -----------------------------
def run_demo_tests():
    """
    Multiple test cases for execution proof.
    """
    print("Loading embedding model...")
    model = load_embedding_model()

    print("Loading bot personas...")
    bot_personas = load_bot_personas()

    print("Building vector index...")
    index, bot_ids = build_vector_index(
        model,
        bot_personas
    )

    # Assignment + edge-case tests
    test_posts = [
        "OpenAI just released a new model that might replace junior developers.",
        "Bitcoin hits new all-time high amid ETF approval.",
        "Big tech surveillance is destroying personal privacy.",
        "Interest rates are affecting startup valuations.",
        "SpaceX is accelerating humanity toward Mars."
    ]

    for post in test_posts:

        matched = route_post_to_bots(
            post_content=post,
            model=model,
            index=index,
            bot_ids=bot_ids,
            bot_personas=bot_personas,
            threshold=0.25
        )

        print("\nMatched Bots:")

        if matched:
            for bot in matched:
                print(
                    f"- {bot['bot_name']} "
                    f"(ID: {bot['bot_id']}, "
                    f"Score: {bot['similarity_score']}, "
                    f"Reason: {bot['match_reason']})"
                )
        else:
            print("No bots exceeded threshold.")

        print("=" * 70)


# -----------------------------
# MAIN
# -----------------------------
if __name__ == "__main__":
    run_demo_tests()