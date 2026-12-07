import faiss
import numpy as np
import pandas as pd

from src.config import TRAIN_PATH, FAQ_PATH, ARTIFACTS_DIR
from src.embedder import encode

train = pd.read_csv(TRAIN_PATH)
faq = pd.read_csv(FAQ_PATH)

intent_to_idx = {name: i for i, name in enumerate(faq.intent)}

# Index = every training query + every FAQ question, each tagged with its intent
texts = train.text.tolist() + faq.question.tolist()
labels = np.array(
    train.category.map(intent_to_idx).tolist() + list(range(len(faq)))
)

print(f"Encoding {len(texts)} texts...")
emb = encode(texts, show_progress=True).astype("float32")

# Embeddings are normalised, so inner product = cosine similarity
index = faiss.IndexFlatIP(emb.shape[1])
index.add(emb)

faiss.write_index(index, str(ARTIFACTS_DIR / "faq.index"))
np.save(ARTIFACTS_DIR / "index_labels.npy", labels)

print(f"Saved index with {index.ntotal} vectors to {ARTIFACTS_DIR}")