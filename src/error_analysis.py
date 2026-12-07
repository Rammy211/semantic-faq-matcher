from collections import Counter

import faiss
import numpy as np
import pandas as pd

from src.config import TRAIN_PATH, TEST_PATH, FAQ_PATH, ARTIFACTS_DIR
from src.embedder import encode

train = pd.read_csv(TRAIN_PATH)
test = pd.read_csv(TEST_PATH)
faq = pd.read_csv(FAQ_PATH)

intent_names = faq.intent.tolist()
intent_to_idx = {n: i for i, n in enumerate(intent_names)}
y_test = test.category.map(intent_to_idx).values
n_train = len(train)

# Load saved embeddings from the index (the first n_train are training queries)
index = faiss.read_index(str(ARTIFACTS_DIR / "faq.index"))
all_emb = index.reconstruct_n(0, index.ntotal)
train_emb = all_emb[:n_train]
y_train = np.load(ARTIFACTS_DIR / "index_labels.npy")[:n_train]

test_emb = encode(test.text, show_progress=True)
sim = test_emb @ train_emb.T
pred = y_train[sim.argmax(axis=1)]
top_score = sim.max(axis=1)
correct = pred == y_test

print(f"\nTop-1 accuracy: {correct.mean():.4f}  ({(~correct).sum()} errors out of {len(test)})")

# ---- Weakest intents ----
per_intent = pd.Series(correct).groupby(y_test).mean()
per_intent.index = [intent_names[i] for i in per_intent.index]
print("\n10 weakest intents (accuracy):")
print(per_intent.sort_values().head(10).round(3))

# ---- Most common confusions ----
pairs = Counter(
    (intent_names[t], intent_names[p]) for t, p in zip(y_test[~correct], pred[~correct])
)
print("\nTop 10 confusions (true -> predicted):")
for (t, p), n in pairs.most_common(10):
    print(f"  {n:3d}  {t}  ->  {p}")

# ---- Save every error for the report ----
errors = pd.DataFrame(
    {
        "text": test.text[~correct].values,
        "true_intent": [intent_names[i] for i in y_test[~correct]],
        "predicted_intent": [intent_names[i] for i in pred[~correct]],
        "score": top_score[~correct].round(3),
    }
)
errors.to_csv(ARTIFACTS_DIR / "errors.csv", index=False)
print(f"\nSaved {len(errors)} errors to artifacts/errors.csv")

# ---- Confidence scores ----
print(f"\nMean top score, correct predictions: {top_score[correct].mean():.3f}")
print(f"Mean top score, wrong predictions:   {top_score[~correct].mean():.3f}")
print("Lowest 1% / 5% of scores on real test queries:",
      np.percentile(top_score, 1).round(3), "/", np.percentile(top_score, 5).round(3))

# ---- Off-topic questions: what do they score? ----
off_topic = [
    "what's the weather in Paris",
    "who won the football match yesterday",
    "how do I bake chocolate chip cookies",
    "tell me a joke",
    "what is the capital of Japan",
    "recommend a good movie",
    "how do I fix my laptop screen",
    "what time is it in London",
]
off_emb = encode(off_topic)
off_scores = (off_emb @ train_emb.T).max(axis=1)
print("\nOff-topic questions:")
for q, s in zip(off_topic, off_scores):
    print(f"  [{s:.3f}] {q}")