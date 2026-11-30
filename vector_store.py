import json
import os
import faiss
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

FOLDER = os.path.join("vector_store", "saved_index")
INDEX_FILE = os.path.join(FOLDER, "index.faiss")
CHUNKS_FILE = os.path.join(FOLDER, "chunks.json")

def build_index(chunks):
    texts = [c["text"] for c in chunks]
    vectors = model.encode(texts, normalize_embeddings=True)
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    return index

def search(index, chunks, question, k=4):
    k = min(k, len(chunks))
    q = model.encode([question], normalize_embeddings=True)
    scores, ids = index.search(q, k)

    results = []
    for score, i in zip(scores[0], ids[0]):
        r = dict(chunks[i])
        r["score"] = float(score)
        results.append(r)
    return results

def save(index, chunks):
    os.makedirs(FOLDER, exist_ok=True)
    faiss.write_index(index, INDEX_FILE)
    with open(CHUNKS_FILE, "w", encoding="utf-8") as f:
        json.dump(chunks, f)

def load():
    if not os.path.exists(INDEX_FILE) or not os.path.exists(CHUNKS_FILE):
        return None, None
    index = faiss.read_index(INDEX_FILE)
    with open(CHUNKS_FILE, "r", encoding="utf-8") as f:
        chunks = json.load(f)
    return index, chunks

def delete():
    for path in [INDEX_FILE, CHUNKS_FILE]:
        if os.path.exists(path):
            os.remove(path)