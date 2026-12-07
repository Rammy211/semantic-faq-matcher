import pandas as pd
import matplotlib
matplotlib.use("Agg")  # save charts to files, no pop-up windows
import matplotlib.pyplot as plt

from src.config import TRAIN_PATH, TEST_PATH, FAQ_PATH, ARTIFACTS_DIR

OUT_DIR = ARTIFACTS_DIR / "eda"
OUT_DIR.mkdir(parents=True, exist_ok=True)

train = pd.read_csv(TRAIN_PATH)
test = pd.read_csv(TEST_PATH)
faq = pd.read_csv(FAQ_PATH)

# ---------- 1. Basic numbers ----------
print("Train:", train.shape, "| Test:", test.shape, "| FAQ:", faq.shape)
print("Intents:", train.category.nunique())

train["n_words"] = train.text.str.split().str.len()
print("\nQuery length (words) in train:")
print(train.n_words.describe().round(1))

# ---------- 2. Class balance ----------
counts = train.category.value_counts()
print("\nMost frequent intents in train:")
print(counts.head(5))
print("\nLeast frequent intents in train:")
print(counts.tail(5))

plt.figure(figsize=(14, 5))
counts.plot(kind="bar")
plt.title("Number of training queries per intent")
plt.ylabel("Queries")
plt.xticks(fontsize=6)
plt.tight_layout()
plt.savefig(OUT_DIR / "class_balance.png", dpi=150)
plt.close()

# ---------- 3. Query length ----------
plt.figure(figsize=(8, 4))
train.n_words.plot(kind="hist", bins=40)
plt.title("Query length in words (train)")
plt.xlabel("Words")
plt.tight_layout()
plt.savefig(OUT_DIR / "query_length.png", dpi=150)
plt.close()

# ---------- 4. Most common words ----------
words = (
    train.text.str.lower()
    .str.replace(r"[^a-z\s]", "", regex=True)
    .str.split()
    .explode()
)
stop = {"i", "my", "the", "a", "to", "is", "in", "of", "and", "it", "me",
        "for", "do", "how", "can", "what", "why", "you", "on", "that",
        "was", "be", "have", "am", "an", "with", "this", "not", "are",
        "get", "from", "there", "has", "did", "if", "or", "at"}
top = words[~words.isin(stop)].value_counts().head(20)
print("\nTop 20 content words:")
print(top)

plt.figure(figsize=(8, 5))
top.sort_values().plot(kind="barh")
plt.title("Top 20 words in training queries")
plt.tight_layout()
plt.savefig(OUT_DIR / "top_words.png", dpi=150)
plt.close()

# ---------- 5. Example queries ----------
print("\nSample queries:")
print(train.sample(8, random_state=42)[["text", "category"]].to_string(index=False))

print(f"\nCharts saved in: {OUT_DIR}")