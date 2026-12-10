import json

import faiss
import numpy as np
import pandas as pd

from src.config import (ARTIFACTS_DIR, CONFIDENCE_THRESHOLD, FAQ_PATH,
                        HIGH_CONFIDENCE, TEST_PATH, TRAIN_PATH)
from src.embedder import encode
from src.metrics import rank_metrics

train = pd.read_csv(TRAIN_PATH)
test = pd.read_csv(TEST_PATH)
faq_table = pd.read_csv(FAQ_PATH)

n_train = len(train)
names = faq_table.intent.tolist()
y_test = test.category.map({name: i for i, name in enumerate(names)}).values

index = faiss.read_index(str(ARTIFACTS_DIR / "faq.index"))
labels = np.load(ARTIFACTS_DIR / "index_labels.npy")
all_emb = index.reconstruct_n(0, index.ntotal)

print("Encoding test queries (about 1 minute)...")
test_emb = encode(test.text, show_progress=True)

sim = test_emb @ all_emb.T
top = sim.max(axis=1)

per_intent = np.stack([sim[:, labels == i].max(axis=1) for i in range(len(names))], axis=1)
metrics = rank_metrics(per_intent, y_test)

# Average each rank's best-intent similarity across the held-out test set.
# These five percentages feed the dashboard's Rank #1..#5 histogram.
ranked_scores = np.sort(per_intent, axis=1)[:, ::-1][:, :5]
rank_score_percentages = (ranked_scores.mean(axis=0) * 100).tolist()

lo, hi, bins = 0.4, 1.0, 24
counts, _ = np.histogram(np.clip(top, lo, hi - 1e-6), bins=bins, range=(lo, hi))

stats = {
    "n_faqs": len(faq_table),
    "n_train": n_train,
    "n_test": len(test),
    "recall1": metrics["Recall@1"],
    "recall3": metrics["Recall@3"],
    "recall5": metrics["Recall@5"],
    "mrr": metrics["MRR"],
    "mean_score": float(top.mean()),
    "test_scores": [float(score) for score in top],
    "rank_score_percentages": [float(score) for score in rank_score_percentages],
    "hist": {"lo": lo, "hi": hi, "counts": counts.tolist()},
    "levels": {
        "high": int((top >= HIGH_CONFIDENCE).sum()),
        "medium": int(((top >= CONFIDENCE_THRESHOLD) & (top < HIGH_CONFIDENCE)).sum()),
        "low": int((top < CONFIDENCE_THRESHOLD).sum()),
    },
}

out = ARTIFACTS_DIR / "dashboard_stats.json"
out.write_text(json.dumps(stats, indent=2), encoding="utf-8")

print({key: round(value, 4) for key, value in metrics.items()})
print("Mean similarity by rank (%):", [round(score, 2) for score in rank_score_percentages])
print("Levels:", stats["levels"])
print(f"\nSaved {out}")
