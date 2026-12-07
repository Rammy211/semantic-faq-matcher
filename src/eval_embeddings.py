import numpy as np
import pandas as pd

from src.config import TRAIN_PATH, TEST_PATH, FAQ_PATH, ARTIFACTS_DIR
from src.embedder import encode
from src.metrics import rank_metrics

train = pd.read_csv(TRAIN_PATH)
test = pd.read_csv(TEST_PATH)
faq = pd.read_csv(FAQ_PATH)

intent_to_idx = {name: i for i, name in enumerate(faq.intent)}
y_train = train.category.map(intent_to_idx).values
y_test = test.category.map(intent_to_idx).values

print("Encoding (first run downloads the model, about 90 MB)...")
train_emb = encode(train.text, show_progress=True)
test_emb = encode(test.text, show_progress=True)
faq_emb = encode(faq.question)

# ---- A: FAQ question only ----
sim_a = test_emb @ faq_emb.T

# ---- B: FAQ question + average of that intent's training queries ----
centroids = np.stack([train_emb[y_train == i].mean(axis=0) for i in range(len(faq))])
blend = faq_emb + centroids
blend /= np.linalg.norm(blend, axis=1, keepdims=True)
sim_b = test_emb @ blend.T

# ---- C: closest training query per intent ----
sim_all = test_emb @ train_emb.T
sim_c = np.stack([sim_all[:, y_train == i].max(axis=1) for i in range(len(faq))], axis=1)

results = pd.DataFrame(
    {
        "Embeddings (FAQ question only)": rank_metrics(sim_a, y_test),
        "Embeddings (question + centroid)": rank_metrics(sim_b, y_test),
        "Embeddings (nearest train query)": rank_metrics(sim_c, y_test),
    }
).T.round(4)

print("\n", results)
results.to_csv(ARTIFACTS_DIR / "results_embeddings.csv")

# ---- Side-by-side with TF-IDF ----
tfidf_path = ARTIFACTS_DIR / "results_tfidf.csv"
if tfidf_path.exists():
    tfidf = pd.read_csv(tfidf_path, index_col=0)
    all_results = pd.concat([tfidf, results])
    print("\n===== All methods =====")
    print(all_results)
    all_results.to_csv(ARTIFACTS_DIR / "results_all.csv")

print(f"\nSaved to {ARTIFACTS_DIR}")