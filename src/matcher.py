import faiss
import numpy as np
import pandas as pd

from src.config import FAQ_PATH, ARTIFACTS_DIR, TOP_K, CONFIDENCE_THRESHOLD
from src.embedder import encode


class FAQMatcher:
    def __init__(self, n_neighbors=500):
        self.faq = pd.read_csv(FAQ_PATH)
        self.index = faiss.read_index(str(ARTIFACTS_DIR / "faq.index"))
        self.labels = np.load(ARTIFACTS_DIR / "index_labels.npy")
        self.n_neighbors = n_neighbors

    def match(self, query, top_k=TOP_K):
        q = encode([query]).astype("float32")
        scores, ids = self.index.search(q, self.n_neighbors)

        best = {}
        for score, idx in zip(scores[0], ids[0]):
            if idx < 0:
                continue
            intent_idx = int(self.labels[idx])
            if intent_idx not in best:
                best[intent_idx] = float(score)

        results = []
        for intent_idx, score in list(best.items())[:top_k]:
            row = self.faq.iloc[intent_idx]
            results.append({
                "intent": row.intent,
                "question": row.question,
                "answer": row.answer,
                "score": round(score, 4),
            })
        return results

    def is_confident(self, results, threshold=CONFIDENCE_THRESHOLD):
        return bool(results) and results[0]["score"] >= threshold


if __name__ == "__main__":
    matcher = FAQMatcher()
    print("Type a question (or 'quit' to stop).")
    while True:
        query = input("\nYou: ").strip()
        if query.lower() in {"quit", "exit", ""}:
            break
        results = matcher.match(query)
        for result in results:
            print(f"  [{result['score']:.3f}] {result['question']}")
        if matcher.is_confident(results):
            print(f"\nAnswer: {results[0]['answer']}")
        else:
            print("\nSorry, I couldn't find a confident match for that question.")
