import uuid
import chromadb

DB_DIR = "./chroma_db"

# Initialize persistent ChromaDB client using its built-in ONNX embedding model
# Runs all-MiniLM-L6-v2 via onnxruntime without requiring PyTorch or sentence-transformers
client = chromadb.PersistentClient(path=DB_DIR)
collection = client.get_or_create_collection(name="workout_history")


def save_workout_to_db(user_query: str, workout_plan: str):
    """Embeds and persists a generated workout session to local vector storage."""
    collection.add(
        documents=[workout_plan],
        metadatas=[{"query": user_query}],
        ids=[str(uuid.uuid4())]
    )
    print(f"✅ Workout saved to memory: {user_query}")


def get_past_workouts(user_query: str, k: int = 2) -> str:
    """Retrieves the top-k most semantically relevant past workouts for RAG context."""
    count = collection.count()
    if count == 0:
        return "No past workouts found."

    results = collection.query(
        query_texts=[user_query],
        n_results=min(k, count)
    )
    docs = results.get("documents", [[]])[0]

    if not docs:
        return "No past workouts found."

    return "\n\n".join([f"--- Past Workout ---\n{doc}" for doc in docs])