import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.config import TRAIN_PATH, TEST_PATH, FAQ_PATH, ARTIFACTS_DIR
from src.metrics import rank_metrics

train = pd.read_csv(TRAIN_PATH)
test = pd.read_csv(TEST_PATH)
faq = pd.read_csv(FAQ_PATH)

intents = faq.intent.tolist()
intent_to_idx = {name: i for i, name in enumerate(intents)}
y_test = test.category.map(intent_to_idx).values

# One shared vocabulary, learned from all the text we have
vectorizer = TfidfVectorizer(lowercase=True, ngram_range=(1, 2), sublinear_tf=True)
vectorizer.fit(pd.concat([train.text, faq.question]))

test_vecs = vectorizer.transform(test.text)

# ---- Variant A: match against the FAQ question only ----
faq_vecs_a = vectorizer.transform(faq.question)
sim_a = cosine_similarity(test_vecs, faq_vecs_a)
res_a = rank_metrics(sim_a, y_test)

# ---- Variant B: each FAQ = its question + all training queries of that intent ----
docs_b = []
for intent, question in zip(faq.intent, faq.question):
    examples = train.loc[train.category == intent, "text"].tolist()
    docs_b.append(question + " " + " ".join(examples))
faq_vecs_b = vectorizer.transform(docs_b)
sim_b = cosine_similarity(test_vecs, faq_vecs_b)
res_b = rank_metrics(sim_b, y_test)

results = pd.DataFrame(
    {
        "TF-IDF (FAQ question only)": res_a,
        "TF-IDF (question + train queries)": res_b,
    }
).T.round(4)

print(results)

out_path = ARTIFACTS_DIR / "results_tfidf.csv"
results.to_csv(out_path)
print(f"\nSaved to {out_path}")