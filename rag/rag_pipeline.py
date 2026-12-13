from pathlib import Path
import faiss
from sentence_transformers import SentenceTransformer


# -----------------------------
# Paths
# -----------------------------

DOCUMENTS_DIR = Path(__file__).parent / "documents"


# -----------------------------
# Load documents
# -----------------------------

def load_documents():

    documents = []

    for file_path in DOCUMENTS_DIR.glob("*.txt"):

        text = file_path.read_text(
            encoding="utf-8"
        )

        documents.append({
            "source": file_path.name,
            "text": text
        })

    return documents


# -----------------------------
# Split text into chunks
# -----------------------------

def split_into_chunks(text):

    sections = text.split("\n\n")

    chunks = []
    current_chunk = ""

    for section in sections:

        section = section.strip()

        if not section:
            continue

        # Start a new chunk when a numbered section begins
        if section[0].isdigit() and "." in section[:3]:

            if current_chunk:
                chunks.append(current_chunk)

            current_chunk = section

        else:

            current_chunk += "\n" + section

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


# -----------------------------
# Create embeddings
# -----------------------------

def create_embeddings(chunks):

    print("Loading embedding model...")

    model = SentenceTransformer(
        "all-MiniLM-L6-v2"
    )

    print("Creating embeddings...")

    embeddings = model.encode(
        chunks,
        show_progress_bar=True
    )

    return embeddings, model

def load_faiss_index():
    index_path = Path(__file__).parent / "embeddings" / "security_index.faiss"

    if not index_path.exists():
        print("FAISS index not found.")
        return None

    index = faiss.read_index(str(index_path))

    print("FAISS index loaded.")
    print("Vectors stored:", index.ntotal)

    return index

def search_knowledge_base(
    query,
    model,
    index,
    chunks,
    top_k=2
):

    # Convert query into an embedding
    query_embedding = model.encode([query])
    faiss.normalize_L2(query_embedding)

    # Search FAISS
    distances, indices = index.search(
        query_embedding,
        top_k
    )

    results = []

    for i in indices[0]:

        if i < len(chunks):
            results.append(
                chunks[i]
            )

    return results


def build_or_load_index(chunks, model):

    index_path = (
        Path(__file__).parent
        / "embeddings"
        / "security_index.faiss"
    )

    # If index already exists, load it
    if index_path.exists():

        print("Loading existing FAISS index...")

        index = faiss.read_index(
            str(index_path)
        )

        print(
            "Vectors stored:",
            index.ntotal
        )

        return index

    # Otherwise create a new index
    print("Creating new FAISS index...")

    embeddings = model.encode(
        chunks,
        show_progress_bar=True
    )

    faiss.normalize_L2(embeddings)

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(
        dimension
    )

    index.add(embeddings)

    faiss.write_index(
        index,
        str(index_path)
    )

    print(
        "FAISS index created and saved."
    )

    print(
        "Vectors stored:",
        index.ntotal
    )

    return index


# -----------------------------
# Main
# -----------------------------

if __name__ == "__main__":

    documents = load_documents()

    print(
        f"Documents loaded: {len(documents)}"
    )

    all_chunks = []

    for document in documents:

        chunks = split_into_chunks(
            document["text"]
        )

        print(
            f"{document['source']}: "
            f"{len(chunks)} chunks"
        )

        all_chunks.extend(chunks)

    print(
        f"Total chunks: {len(all_chunks)}"
    )

    # -----------------------------
    # Load embedding model
    # -----------------------------

    model = SentenceTransformer(
    "all-MiniLM-L6-v2"
    )

    index = build_or_load_index(
        all_chunks,
        model
    )

    # -----------------------------
    # Test semantic search
    # -----------------------------

    query = "How can hardcoded passwords and API keys be prevented?"

    results = search_knowledge_base(
        query,
        model,
        index,
        all_chunks,
        top_k=2
    )

    print("\nQuery:")
    print(query)

    print("\nRelevant knowledge:")

    for result in results:
        print("\n---")
        print(result)